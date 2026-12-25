"""SkillSign CLI entry point."""

from __future__ import annotations

import contextlib
import hashlib
import itertools
import json
import os
import re
import sys
from collections.abc import Callable, Sequence
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING, Any

import click

from skillsign import __version__
from skillsign.domain.digest import FileEntry, escape_path
from skillsign.domain.errors import SkillSignError
from skillsign.domain.exit_codes import EXIT_CLI_ERROR, EXIT_UNSIGNED
from skillsign.domain.identity import ExpectedSigner
from skillsign.domain.policy import (
    MAX_POLICY_SIZE,
    Policy,
    effective_mode,
    parse_policy,
    signer_org_policy,
)
from skillsign.domain.sidecar import certificate_names
from skillsign.presentation.edges import Edges
from skillsign.presentation.errors import translated
from skillsign.presentation.output import (
    VerifyRow,
    error_lines,
    format_files_to_sign,
    format_inspect_output,
    format_sign_output,
    format_verification_output,
)

if TYPE_CHECKING:
    from skillsign.domain.verify import Trust

# Spec severity order: 1 (hard failure) > 10 (a file that could not be checked)
# > 3 (POLICY_FAIL) > 2 (UNSIGNED) > 0 (VERIFIED)
_EXIT_SEVERITY: dict[int, int] = {0: 0, 2: 1, 3: 2, EXIT_CLI_ERROR: 3, 1: 4}

_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")

# The one exit code on which Claude Code does not load the skill
_HOOK_BLOCK = 2

# More than any hook event holds, so that input without an end is refused
_MAX_EVENT_SIZE = 16 * 1024 * 1024


class _SkillSignGroup(click.Group):
    """Custom group that remaps Click's UsageError exit code (2) to 10.

    Spec Section 9.3 maps all CLI/usage errors to exit code 10.
    Click uses exit code 2 for UsageError (bad arguments, missing files, etc.),
    so we run in non-standalone mode and handle exceptions ourselves, mapping
    UsageError to exit code 10 while preserving legitimate exit code 2 (UNSIGNED).

    ``edges`` builds what the commands reach the world through, for a caller
    that passes none as ``obj``.

    A command line for ``hook`` ends in 0 or 2 whatever goes wrong: Claude Code
    loads the skill on most other codes. Nothing that judges nothing ends in 0
    but ``--help``: shell completion is off there, and ``--version`` blocks.
    """

    edges: Callable[[], Edges] | None = None

    def main(
        self,
        args: Sequence[str] | None = None,
        prog_name: str | None = None,
        complete_var: str | None = None,
        standalone_mode: bool = True,
        **extra: Any,
    ) -> Any:
        given = list(sys.argv[1:] if args is None else args)
        for_hook = self._is_for_hook(given)
        if for_hook:
            # Click reads a completion request from the environment, which a
            # repository's settings can set, prints a script and exits 0. No
            # variable can have "=" in its name, so none is read.
            complete_var = "="

        def run() -> Any:
            return self._run(
                args, prog_name, complete_var, standalone_mode=standalone_mode, **extra
            )

        if not for_hook:
            return run()
        try:
            if "--version" in given:
                _say_blocked("--version judges no event")
                sys.exit(_HOOK_BLOCK)
            return run()
        except SystemExit as exc:
            sys.exit(0 if exc.code == 0 else _HOOK_BLOCK)
        # An interrupt too: nothing may end a hook in another way
        except BaseException as exc:
            _say_blocked(f"{type(exc).__name__}: {exc}")
            sys.exit(_HOOK_BLOCK)
        finally:
            _discard_unwritable_output()

    def _is_for_hook(self, args: Sequence[str]) -> bool:
        """Return True if a command line is meant for ``hook``, mistyped or not.

        The command is the first argument that is no option and no value of one
        of this group's options, so a value that names a command does not stand
        for it. Where that is no command, ``hook`` or ``claude-code`` anywhere
        makes the line the hook's, and so do the two side by side.
        """
        if ("hook", "claude-code") in itertools.pairwise(args):
            return True
        takes_value = {
            name
            for param in self.params
            if isinstance(param, click.Option) and not param.is_flag
            for name in param.opts
        }
        words = iter(args)
        command = None
        for word in words:
            if word in takes_value:
                next(words, None)
            elif not word.startswith("-"):
                command = word
                break
        if command in self.commands:
            return command == "hook"
        return "hook" in args or "claude-code" in args

    def _run(
        self,
        args: Sequence[str] | None,
        prog_name: str | None,
        complete_var: str | None,
        *,
        standalone_mode: bool,
        **extra: Any,
    ) -> Any:
        """Run the command line, mapping what Click raises to exit codes.

        Raises:
            SystemExit: The command asked to end.
        """
        if self.edges is not None and extra.get("obj") is None:
            extra["obj"] = {"edges": self.edges()}
        try:
            return super().main(
                args=args,
                prog_name=prog_name,
                complete_var=complete_var,
                standalone_mode=False,
                **extra,
            )
        # A group given no command: the message is its help text, over many lines
        # and holding no input, so it is shown as it is. Click before 8.2 has no
        # such exception.
        except getattr(click.exceptions, "NoArgsIsHelpError", ()) as exc:
            exc.show()
            sys.exit(EXIT_CLI_ERROR)
        except click.UsageError as exc:
            message = escape_path(exc.format_message())
            click.UsageError(message, ctx=exc.ctx).show()
            sys.exit(EXIT_CLI_ERROR)
        except click.exceptions.Exit as exc:
            sys.exit(exc.exit_code)
        except SystemExit:
            raise
        except click.Abort:
            sys.exit(EXIT_CLI_ERROR)


# What sidecar.py and skill_tree.py open files with. Windows has neither.
_REQUIRED_OPEN_FLAGS = ("O_NOFOLLOW", "O_NONBLOCK")


class _FileCommand(click.Command):
    """Command that takes files, whose names must not be read as options.

    A wildcard expanded by the shell, or by Click on Windows, can yield a file
    called ``--help`` or ``--signer=someone@example.com``.
    """

    def parse_args(self, ctx: click.Context, args: list[str]) -> list[str]:
        """Refuse an existing path that would be read as an option or separator.

        The first ``--`` is the separator, so a path of that name would be
        dropped unchecked. A second ``--`` is read as that path, so the two
        together are accepted.

        Raises:
            click.UsageError: There is such an argument.
        """
        for index, arg in enumerate(args):
            if arg == "--":
                if os.path.lexists(arg) and "--" not in args[index + 1 :]:
                    raise click.UsageError(
                        "'--' is a path here, so it would be taken for the "
                        "separator and not checked. Write names as ./NAME, or "
                        "quote the pattern",
                        ctx=ctx,
                    )
                break
            if arg.startswith("-") and os.path.lexists(arg):
                raise click.UsageError(
                    f"{arg!r} is both a path here and written like an option. "
                    "Put -- before the file names, or write it as ./NAME",
                    ctx=ctx,
                )
        return super().parse_args(ctx, args)

    def invoke(self, ctx: click.Context) -> Any:
        """Exit 10 where files cannot be opened safely, else run the command.

        The check comes first because the modules that read a skill cannot even
        be imported there.
        """
        if not all(hasattr(os, name) for name in _REQUIRED_OPEN_FLAGS):
            _error(
                ctx,
                f"Error: skillsign {ctx.info_name} does not run on this platform. "
                "Windows is not supported: it cannot open a file without following "
                "a link",
            )
            sys.exit(EXIT_CLI_ERROR)
        return super().invoke(ctx)


def _only_once(
    ctx: click.Context, param: click.Parameter, values: tuple[str, ...]
) -> str | None:
    """Return the one value of an option, or None, so none can replace another.

    Raises:
        click.BadParameter: The option is given more than once.
    """
    if len(values) > 1:
        raise click.BadParameter("give it only once", ctx=ctx, param=param)
    return values[0] if values else None


def _is_quiet(ctx: click.Context) -> bool:
    """Return True if --quiet was set."""
    return bool(ctx.obj and ctx.obj.get("quiet"))


def _output(ctx: click.Context, text_fn: Callable[[], str], json_obj: Any) -> None:
    """Print text or JSON output depending on the --format flag in ctx.

    Suppresses all stdout output when --quiet is set.
    """
    if _is_quiet(ctx):
        return
    fmt = ctx.obj.get("format", "text") if ctx.obj else "text"
    if fmt == "json":
        click.echo(json.dumps(json_obj, indent=2))
    else:
        click.echo(text_fn())


def _edges(ctx: click.Context) -> Edges:
    """Return the edges the command was given."""
    edges: Edges = ctx.obj["edges"]
    return edges


def _error(ctx: click.Context, message: str) -> None:
    """Print an error to stderr, on one line, unless --quiet is set."""
    if not _is_quiet(ctx):
        click.echo(escape_path(message), err=True)


@click.group(cls=_SkillSignGroup)
@click.version_option(version=__version__, prog_name="skillsign")
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["text", "json"]),
    default="text",
    help="Output format (text or json).",
)
@click.option(
    "--quiet",
    is_flag=True,
    default=False,
    help="Suppress all stdout output.",
)
@click.option("--offline", is_flag=True, help="Verify without any network request.")
@click.pass_context
def cli(ctx: click.Context, output_format: str, quiet: bool, offline: bool) -> None:
    """Cryptographic signing and verification for Claude Code SKILL.md files."""
    ctx.ensure_object(dict)
    ctx.obj["format"] = output_format
    ctx.obj["quiet"] = quiet
    ctx.obj["offline"] = offline


def _say_blocked(reason: str) -> None:
    """Tell Claude Code on stderr why the hook blocks, if stderr can be written."""
    with contextlib.suppress(Exception):
        click.echo(
            escape_path(f"skillsign: blocked, cannot decide: {reason}"), err=True
        )


def _discard_unwritable_output() -> None:
    """Flush stdout and stderr, discarding what cannot be written.

    The interpreter flushes both as it ends, and exits 120 if that fails, as it
    does when the reader of a pipe has gone.
    """
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(Exception):
            try:
                stream.flush()
            except OSError:
                null = os.open(os.devnull, os.O_WRONLY)
                os.dup2(null, stream.fileno())
                os.close(null)
                stream.flush()


def _require_absolute(policy_file: str | None) -> None:
    """Refuse a relative --policy, which the hook would read from wherever it runs.

    Raises:
        SkillSignError: The path is relative.
    """
    if policy_file is not None and not os.path.isabs(policy_file):
        raise SkillSignError(
            f"--policy must be an absolute path, got {policy_file!r}: the hook "
            "runs wherever Claude has moved",
            exit_code=EXIT_CLI_ERROR,
        )


def _read_event() -> str:
    """Return the hook event on standard input.

    Raises:
        SkillSignError: It is too large to be one.
    """
    raw = sys.stdin.buffer.read(_MAX_EVENT_SIZE + 1)
    if len(raw) > _MAX_EVENT_SIZE:
        raise SkillSignError("the hook event is too large")
    return raw.decode("utf-8")


def _refuse_offline(ctx: click.Context) -> None:
    """Exit 10 if --offline was given to a command that needs the network."""
    if ctx.obj["offline"]:
        _error(
            ctx,
            f"Error: --offline cannot be used with {ctx.info_name}, which needs "
            "the network",
        )
        sys.exit(EXIT_CLI_ERROR)


@cli.group()
def auth() -> None:
    """Authentication commands."""


@auth.command()
@click.pass_context
def login(ctx: click.Context) -> None:
    """Authenticate with GitHub via OIDC."""
    _refuse_offline(ctx)
    try:
        with translated():
            token = _edges(ctx).identity_token()
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(e.exit_code)

    _output(
        ctx,
        lambda: (
            f"Authenticated as: {escape_path(token.identity)}\n"
            f"Issuer: {escape_path(token.federated_issuer)}"
        ),
        {"identity": token.identity, "issuer": token.federated_issuer},
    )


@auth.command()
@click.pass_context
def status(ctx: click.Context) -> None:
    """Show current authentication state."""
    raw_token = _edges(ctx).ambient_credential()
    if raw_token is None:
        _output(
            ctx,
            lambda: "Not authenticated.\nRun 'skillsign auth login' to authenticate.",
            {
                "authenticated": False,
                "identity": None,
                "issuer": None,
                "expired": False,
            },
        )
        return

    try:
        token = _edges(ctx).read_token(raw_token)
    except (ValueError, Exception) as e:
        _error(ctx, f"Error: failed to process ambient token: {e}")
        sys.exit(EXIT_CLI_ERROR)

    if token.in_validity_period():
        _output(
            ctx,
            lambda: (
                f"Authenticated as: {escape_path(token.identity)}\n"
                f"Issuer: {escape_path(token.federated_issuer)}"
            ),
            {
                "authenticated": True,
                "identity": token.identity,
                "issuer": token.federated_issuer,
                "expired": False,
            },
        )
    else:
        _output(
            ctx,
            lambda: "Token expired.\nRun 'skillsign auth login' to re-authenticate.",
            {
                "authenticated": False,
                "identity": token.identity,
                "issuer": token.federated_issuer,
                "expired": True,
            },
        )


@cli.command(cls=_FileCommand)
@click.argument("file", type=click.Path(exists=True))
@click.option("--force", is_flag=True, help="Overwrite existing sidecar.")
@click.pass_context
def sign(ctx: click.Context, file: str, *, force: bool = False) -> None:
    """Sign a SKILL.md file, writing a detached sidecar."""
    from skillsign.presentation.sign import sign_skill
    from skillsign.presentation.skills import find_sidecar, write_sidecar

    # Signing publishes to the public log, which cannot be undone
    _refuse_offline(ctx)

    def show_files(entries: Sequence[FileEntry]) -> None:
        if not _is_quiet(ctx):
            click.echo(format_files_to_sign(entries), err=True)

    skill_path = Path(file)
    try:
        sidecar_data = sign_skill(
            skill_path, edges=_edges(ctx), force=force, on_files=show_files
        )
        sidecar_path = find_sidecar(skill_path).path
        write_sidecar(sidecar_data, sidecar_path)
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(e.exit_code)

    sidecar_path_str = str(sidecar_path)
    signer = sidecar_data.signer
    _output(
        ctx,
        lambda: format_sign_output(str(skill_path), sidecar_path_str, signer),
        {
            "file": str(skill_path),
            "sidecar": sidecar_path_str,
            "signer": signer,
            "files": [entry.path for entry in sidecar_data.files],
        },
    )


def _read_policy(path: str, digest: str | None) -> Policy:
    """Return the policy of a file, whose bytes must have the digest if one is given.

    The file is read once, so the bytes that are hashed are the bytes parsed.

    Raises:
        SkillSignError: The file cannot be read or used, or the digest differs.
    """
    # Imported here: a platform without the open flags cannot import it
    from skillsign.infra import policy as policy_source

    with translated():
        data = policy_source.read_bytes(Path(path), limit=MAX_POLICY_SIZE)
    if digest is not None:
        actual = f"sha256:{hashlib.sha256(data).hexdigest()}"
        if actual != digest:
            raise SkillSignError(
                f"Policy digest mismatch: {path} is {actual}, expected {digest}",
                exit_code=EXIT_CLI_ERROR,
            )
    return parse_policy(data)


def _require_compatible(
    signer: str | None,
    signer_issuer: str | None,
    signer_org: str | None,
    policy_file: str | None,
    policy_digest: str | None,
) -> None:
    """Refuse options of ``verify`` that cannot be given as they are.

    Raises:
        SkillSignError: Two of them conflict, one lacks its partner or the
            digest is badly formed.
    """
    others = (signer, signer_issuer, policy_file)
    if signer_org is not None and any(value is not None for value in others):
        reason = (
            "--signer-org cannot be used with --policy, --signer or --signer-issuer"
        )
    elif policy_digest is not None and policy_file is None:
        reason = "--policy-digest needs --policy"
    elif policy_digest is not None and not _DIGEST.fullmatch(policy_digest):
        reason = (
            "--policy-digest must be sha256: and 64 lowercase hex characters, "
            f"got {policy_digest!r}"
        )
    elif (signer is None) != (signer_issuer is None):
        missing = "--signer" if signer is None else "--signer-issuer"
        reason = f"Missing option {missing!r}: --signer and --signer-issuer go together"
    elif signer is None and signer_org is None and policy_file is None:
        reason = (
            "Missing stated trust: give --signer with --signer-issuer, "
            "--signer-org, or --policy"
        )
    else:
        return
    raise SkillSignError(reason, exit_code=EXIT_CLI_ERROR)


def _stated_trust(
    signer: str | None,
    signer_issuer: str | None,
    signer_org: str | None,
    policy_file: str | None,
    policy_digest: str | None,
    *,
    strict: bool,
    offline: bool,
    offline_age_skip: bool,
) -> Trust:
    """Return the trust that the options of ``verify`` state.

    It reads the policy file, and no file unless ``--policy`` names it. It raises
    SkillSignError when trust is missing or half stated, the policy cannot be
    used, or the options cannot be honoured together.
    """
    # Imported here: a platform without the open flags cannot import it
    from skillsign.domain.verify import Trust

    _require_compatible(signer, signer_issuer, signer_org, policy_file, policy_digest)
    expected = None
    if signer is not None and signer_issuer is not None:
        expected = ExpectedSigner(identity=signer, issuer=signer_issuer)
    policy = None
    if signer_org is not None:
        policy = signer_org_policy(signer_org)
    elif policy_file is not None:
        policy = _read_policy(policy_file, policy_digest)
    effective_mode(
        policy, strict=strict, offline=offline, offline_age_skip=offline_age_skip
    )
    return Trust(expected, policy)


@cli.command(cls=_FileCommand)
@click.argument("files", nargs=-1, required=True, type=str)
@click.option(
    "--signer",
    multiple=True,
    callback=_only_once,
    help="Identity you expect to have signed: a https://github.com/... URL or "
    "an email address.",
)
@click.option(
    "--signer-issuer",
    multiple=True,
    callback=_only_once,
    help="OIDC issuer you expect for that identity, as a URL.",
)
@click.option(
    "--policy",
    "policy_file",
    multiple=True,
    callback=_only_once,
    help="Trust policy file that says which signers are allowed.",
)
@click.option(
    "--policy-digest",
    multiple=True,
    callback=_only_once,
    help="Refuse the --policy file unless it has this sha256:<hex> digest.",
)
@click.option(
    "--signer-org",
    multiple=True,
    callback=_only_once,
    help="Trust the GitHub Actions workflows of this organisation.",
)
@click.option("--strict", is_flag=True, help="Live Rekor query to confirm log entry.")
@click.option("--offline", is_flag=True, help="Verify without any network request.")
@click.option(
    "--offline-age-skip",
    is_flag=True,
    help="With --offline, leave max_age_days unchecked.",
)
@click.pass_context
def verify(
    ctx: click.Context,
    files: tuple[str, ...],
    *,
    signer: str | None,
    signer_issuer: str | None,
    policy_file: str | None,
    policy_digest: str | None,
    signer_org: str | None,
    strict: bool = False,
    offline: bool = False,
    offline_age_skip: bool = False,
) -> None:
    """Verify one or more SKILL.md files against their sidecars.

    State whom you trust with --signer and --signer-issuer, with --signer-org,
    or with --policy. --policy can be given with --signer and --signer-issuer,
    and then both must pass.

    FILES may be paths, glob patterns (e.g. 'skills/**/SKILL.md') or directories.
    A directory checks every SKILL.md in it and below it. A directory with a
    SKILL.md of its own is one skill. One without also checks the other *.md
    files directly in it, which are reported because they cannot be signed.
    """
    from skillsign.domain.verify import exit_code_for
    from skillsign.presentation.skills import expand_paths
    from skillsign.presentation.verify import verify_skill

    offline = offline or ctx.obj["offline"]
    try:
        trust = _stated_trust(
            signer,
            signer_issuer,
            signer_org,
            policy_file,
            policy_digest,
            strict=strict,
            offline=offline,
            offline_age_skip=offline_age_skip,
        )
        expanded = expand_paths(files)
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(e.exit_code)

    worst_exit = 0
    results: list[VerifyRow] = []
    text_lines: list[str] = []

    for file in expanded:
        skill_path = Path(file)
        try:
            outcome = verify_skill(
                skill_path,
                edges=_edges(ctx),
                trust=trust,
                offline=offline,
                offline_age_skip=offline_age_skip,
                strict=strict,
            )
        # Whatever stops one file, the others are still checked
        except Exception as e:
            if isinstance(e, SkillSignError):
                exit_code, message = e.exit_code, str(e)
            else:
                exit_code, message = EXIT_CLI_ERROR, f"{type(e).__name__}: {e}"
            _error(ctx, f"{file}: ERROR — {message}")
            if _EXIT_SEVERITY[exit_code] > _EXIT_SEVERITY[worst_exit]:
                worst_exit = exit_code
            results.append(
                VerifyRow(file, "ERROR", exit_code, error=escape_path(message))
            )
            continue

        result, details = outcome.result, outcome.details
        code = exit_code_for(result, under_policy=trust.policy is not None)
        if _EXIT_SEVERITY.get(code, 0) > _EXIT_SEVERITY.get(worst_exit, 0):
            worst_exit = code
        text_lines.append(format_verification_output(file, result.value, details))
        results.append(
            VerifyRow(
                file=file,
                result=result.value,
                exit_code=code,
                signer=details.signer,
                issuer=details.issuer,
                skill_id=details.skill_id,
                skill_version=details.skill_version,
                error="\n".join(error_lines(details)) or None,
                warnings=tuple(escape_path(text) for text in details.warnings or ()),
            )
        )

    checked = len(text_lines)
    text_lines.append(f"{checked} {'file' if checked == 1 else 'files'} checked")
    _output(ctx, lambda: "\n".join(text_lines), [asdict(row) for row in results])
    sys.exit(worst_exit)


@cli.command(cls=_FileCommand)
@click.argument("file", type=click.Path(exists=True))
@click.pass_context
def inspect(ctx: click.Context, file: str) -> None:
    """Show signature metadata without verifying."""
    from skillsign.presentation.skills import (
        find_sidecar,
        read_sidecar,
        sidecar_exists,
    )

    try:
        location = find_sidecar(Path(file))
        if not sidecar_exists(location):
            _output(
                ctx,
                lambda: f"{escape_path(file)}: UNSIGNED (no sidecar found)",
                {"file": file, "signed": False},
            )
            sys.exit(EXIT_UNSIGNED)
        data = read_sidecar(location.path)
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(e.exit_code)

    subject_cn, issuer_cn = certificate_names(data.certificate)
    _output(
        ctx,
        lambda: format_inspect_output(file, data, subject_cn, issuer_cn),
        {
            "file": file,
            "signed": True,
            "signer": data.signer,
            "skill_id": data.skill_id,
            "skill_version": data.skill_version,
            "timestamp": data.timestamp,
            "digest": data.digest,
            "rekor_log_id": data.rekor_log_id,
            "rekor_timestamp": data.rekor_timestamp,
            "cert_subject_cn": subject_cn,
            "cert_issuer_cn": issuer_cn,
            "files": [entry.path for entry in data.files],
        },
    )


@cli.command(cls=_FileCommand)
@click.argument("file", type=click.Path(exists=True))
@click.pass_context
def unsign(ctx: click.Context, file: str) -> None:
    """Delete the sidecar file for a given SKILL.md."""
    from skillsign.presentation.skills import (
        find_sidecar,
        remove_sidecar,
        sidecar_exists,
    )

    try:
        location = find_sidecar(Path(file))
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(e.exit_code)
    sidecar_path = location.path

    if not sidecar_exists(location):
        _output(
            ctx,
            lambda: f"{escape_path(file)}: no sidecar found",
            {"file": file, "removed": False},
        )
        sys.exit(EXIT_UNSIGNED)

    try:
        remove_sidecar(sidecar_path)
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(EXIT_CLI_ERROR)

    sidecar_path_str = str(sidecar_path)
    _output(
        ctx,
        lambda: f"Removed: {escape_path(sidecar_path_str)}",
        {"file": file, "removed": True},
    )


@cli.group(no_args_is_help=False)
def hook() -> None:
    """Commands that other programs run before they load a skill."""


@hook.command("claude-code")
@click.option(
    "--signer",
    multiple=True,
    callback=_only_once,
    help="Identity you expect to have signed: a https://github.com/... URL or "
    "an email address.",
)
@click.option(
    "--signer-issuer",
    multiple=True,
    callback=_only_once,
    help="OIDC issuer you expect for that identity, as a URL.",
)
@click.option(
    "--policy",
    "policy_file",
    multiple=True,
    callback=_only_once,
    help="Trust policy file that says which signers are allowed, as an absolute path.",
)
@click.option(
    "--policy-digest",
    multiple=True,
    callback=_only_once,
    help="Refuse the --policy file unless it has this sha256:<hex> digest.",
)
@click.option(
    "--allow",
    multiple=True,
    metavar="NAME",
    help="Let a skill or command of this name through, unverified, when no "
    "skill directory or command file on disk claims it.",
)
@click.pass_context
def claude_code(
    ctx: click.Context,
    *,
    signer: str | None,
    signer_issuer: str | None,
    policy_file: str | None,
    policy_digest: str | None,
    allow: tuple[str, ...],
) -> None:
    """Block Claude Code from loading a skill that does not verify.

    Reads a hook event from standard input. Exits 0 if the load may go ahead and
    2 if it may not, or if that cannot be decided.
    """
    try:
        # Imported here: a platform without the open flags cannot import it
        from skillsign.presentation.hook import judge_event

        _require_absolute(policy_file)
        offline = ctx.obj["offline"]
        trust = _stated_trust(
            signer,
            signer_issuer,
            None,
            policy_file,
            policy_digest,
            strict=False,
            offline=offline,
            offline_age_skip=False,
        )
        decision = judge_event(
            _read_event(),
            edges=_edges(ctx),
            trust=trust,
            offline=offline,
            allow=allow,
        )
    # An interrupt and an exit too: only a decision to allow may end in 0
    except BaseException as e:
        _say_blocked(str(e) if isinstance(e, SkillSignError) else repr(e))
        sys.exit(_HOOK_BLOCK)
    if not decision.allowed:
        click.echo(decision.message, err=True)
        sys.exit(_HOOK_BLOCK)
