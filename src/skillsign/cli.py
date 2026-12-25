"""SkillSign CLI entry point."""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import click
from cryptography import x509

from skillsign import __version__
from skillsign.digest import FileEntry, escape_path
from skillsign.errors import SkillSignError
from skillsign.exit_codes import EXIT_CLI_ERROR, EXIT_UNSIGNED

# Spec severity order: 1 (hard failure) > 10 (a file that could not be checked)
# > 3 (POLICY_FAIL) > 2 (UNSIGNED) > 0 (VERIFIED)
_EXIT_SEVERITY: dict[int, int] = {0: 0, 2: 1, 3: 2, EXIT_CLI_ERROR: 3, 1: 4}


class _SkillSignGroup(click.Group):
    """Custom group that remaps Click's UsageError exit code (2) to 10.

    Spec Section 9.3 maps all CLI/usage errors to exit code 10.
    Click uses exit code 2 for UsageError (bad arguments, missing files, etc.),
    so we run in non-standalone mode and handle exceptions ourselves, mapping
    UsageError to exit code 10 while preserving legitimate exit code 2 (UNSIGNED).
    """

    def main(
        self,
        args: Sequence[str] | None = None,
        prog_name: str | None = None,
        complete_var: str | None = None,
        standalone_mode: bool = True,
        **extra: Any,
    ) -> Any:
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
) -> str:
    """Return the one value of an option, so a later one cannot replace it.

    Raises:
        click.BadParameter: The option is given more than once.
    """
    if len(values) > 1:
        raise click.BadParameter("give it only once", ctx=ctx, param=param)
    return values[0]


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


def _error_lines(meta: dict[str, Any]) -> list[str]:
    """Return the lines of a result's error, each one escaped.

    Only a message built from lines has more than one, so that no file name or
    signed value can add a line.
    """
    if "error" not in meta:
        return []
    lines = meta.get("error_lines", (meta["error"],))
    return [escape_path(str(line)) for line in lines]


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
@click.pass_context
def cli(ctx: click.Context, output_format: str, quiet: bool) -> None:
    """Cryptographic signing and verification for Claude Code SKILL.md files."""
    ctx.ensure_object(dict)
    ctx.obj["format"] = output_format
    ctx.obj["quiet"] = quiet


@cli.group()
def auth() -> None:
    """Authentication commands."""


@auth.command()
@click.pass_context
def login(ctx: click.Context) -> None:
    """Authenticate with GitHub via OIDC."""
    from skillsign.auth import get_identity_token

    try:
        token = get_identity_token()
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
    from skillsign.auth import _detect_ambient_credential

    raw_token = _detect_ambient_credential()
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

    from sigstore.oidc import IdentityToken

    from skillsign.auth import _SIGSTORE_CLIENT_ID

    try:
        token = IdentityToken(raw_token, client_id=_SIGSTORE_CLIENT_ID)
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
    from skillsign.sidecar import write_sidecar
    from skillsign.signing import sign_skill
    from skillsign.skill_tree import find_sidecar

    def show_files(entries: Sequence[FileEntry]) -> None:
        if not _is_quiet(ctx):
            click.echo(_format_files_to_sign(entries), err=True)

    skill_path = Path(file)
    try:
        sidecar_data = sign_skill(skill_path, force=force, on_files=show_files)
        sidecar_path = find_sidecar(skill_path).path
        write_sidecar(sidecar_data, sidecar_path)
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(e.exit_code)

    sidecar_path_str = str(sidecar_path)
    signer = sidecar_data["signer"]
    _output(
        ctx,
        lambda: _format_sign_output(str(skill_path), sidecar_path_str, signer),
        {
            "file": str(skill_path),
            "sidecar": sidecar_path_str,
            "signer": signer,
            "files": [entry.path for entry in sidecar_data["files"]],
        },
    )


def _format_verification_output(
    file: str, result_value: str, meta: dict[str, Any]
) -> str:
    """Format a single file's verification result for display."""
    file = escape_path(file)
    error_lines = _error_lines(meta)
    meta = {key: escape_path(str(value)) for key, value in meta.items()}
    if result_value == "VERIFIED":
        return (
            f"{file}: VERIFIED\n"
            f"  Signer: {meta['signer']}\n"
            f"  Issuer: {meta['issuer']}\n"
            f"  Skill:  {meta['skill_id']} v{meta['skill_version']}"
        )
    if result_value == "UNSIGNED":
        return f"{file}: UNSIGNED (no sidecar found)"
    return "\n".join(
        [f"{file}: {result_value}", *(f"  {line}" for line in error_lines)]
    )


def _format_files_to_sign(entries: Sequence[FileEntry]) -> str:
    """Format what a signature is about to cover, warning of hidden files."""
    paths = [entry.path for entry in entries]
    lines = [f"Files to sign ({len(paths)}):"]
    lines += [f"  {escape_path(path)}" for path in paths]
    hidden = [p for p in paths if any(s.startswith(".") for s in p.split("/"))]
    if hidden:
        listed = ", ".join(escape_path(path) for path in hidden)
        lines.append(f"Warning: hidden files are included: {listed}")
    return "\n".join(lines)


def _format_sign_output(skill_path: str, sidecar_path: str, signer: str) -> str:
    """Format sign command output for display."""
    return (
        f"Signed: {escape_path(skill_path)}\n"
        f"Sidecar: {escape_path(sidecar_path)}\n"
        f"Signer: {escape_path(signer)}"
    )


def _extract_cert_names(pem: str) -> tuple[str, str]:
    """Extract subject CN and issuer CN from a PEM certificate.

    Returns (subject_cn, issuer_cn). Falls back to "<unknown>" if the
    attribute is absent.
    """
    cert = x509.load_pem_x509_certificate(pem.encode())
    try:
        subject_cn = cert.subject.get_attributes_for_oid(x509.oid.NameOID.COMMON_NAME)[
            0
        ].value
    except IndexError:
        subject_cn = "<unknown>"
    try:
        issuer_cn = cert.issuer.get_attributes_for_oid(x509.oid.NameOID.COMMON_NAME)[
            0
        ].value
    except IndexError:
        issuer_cn = "<unknown>"
    return str(subject_cn), str(issuer_cn)


def _format_inspect_output(
    file: str, data: dict[str, Any], subject_cn: str, issuer_cn: str
) -> str:
    """Format inspect metadata for display."""
    file = escape_path(file)
    paths = [escape_path(entry.path) for entry in data.get("files", ())]
    data = {key: escape_path(str(value)) for key, value in data.items()}
    subject_cn, issuer_cn = escape_path(subject_cn), escape_path(issuer_cn)
    lines = [
        f"{file}: SIGNED",
        f"  Signer:                {data['signer']}",
        f"  Skill ID:              {data['skill_id']}",
        f"  Skill Version:         {data['skill_version']}",
        f"  Timestamp (unsigned):  {data['timestamp']}",
        f"  Digest:                {data['digest']}",
        f"  Rekor Log ID:          {data['rekor_log_id']}",
        f"  Rekor Timestamp:       {data['rekor_timestamp']}",
        f"  Cert Subject CN:       {subject_cn}",
        f"  Cert Issuer CN:        {issuer_cn}",
        f"  Files:                 {len(paths)}",
        *(f"    {path}" for path in paths),
    ]
    return "\n".join(lines)


@cli.command(cls=_FileCommand)
@click.argument("files", nargs=-1, required=True, type=str)
@click.option(
    "--signer",
    required=True,
    multiple=True,
    callback=_only_once,
    help="Identity you expect to have signed: a https://github.com/... URL or "
    "an email address.",
)
@click.option(
    "--signer-issuer",
    required=True,
    multiple=True,
    callback=_only_once,
    help="OIDC issuer you expect for that identity, as a URL.",
)
@click.option("--strict", is_flag=True, help="Live Rekor query to confirm log entry.")
@click.pass_context
def verify(
    ctx: click.Context,
    files: tuple[str, ...],
    *,
    signer: str,
    signer_issuer: str,
    strict: bool = False,
) -> None:
    """Verify one or more SKILL.md files against their sidecars.

    FILES may be paths, glob patterns (e.g. 'skills/**/SKILL.md') or directories.
    A directory checks every SKILL.md in it and below it. A directory with a
    SKILL.md of its own is one skill. One without also checks the other *.md
    files directly in it, which are reported because they cannot be signed.
    """
    from skillsign.files import expand_paths
    from skillsign.verify import ExpectedSigner, exit_code_for, verify_skill

    try:
        expected_signer = ExpectedSigner(identity=signer, issuer=signer_issuer)
        expanded = expand_paths(files)
    except SkillSignError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(e.exit_code)

    worst_exit = 0
    results: list[dict[str, Any]] = []
    text_lines: list[str] = []

    for file in expanded:
        skill_path = Path(file)
        try:
            result, meta = verify_skill(
                skill_path, expected_signer=expected_signer, strict=strict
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
                {
                    "file": file,
                    "result": "ERROR",
                    "exit_code": exit_code,
                    "signer": None,
                    "issuer": None,
                    "skill_id": None,
                    "skill_version": None,
                    "error": escape_path(message),
                }
            )
            continue

        code = exit_code_for(result)
        if _EXIT_SEVERITY.get(code, 0) > _EXIT_SEVERITY.get(worst_exit, 0):
            worst_exit = code
        text_lines.append(_format_verification_output(file, result.value, meta))
        results.append(
            {
                "file": file,
                "result": result.value,
                "exit_code": code,
                "signer": meta.get("signer"),
                "issuer": meta.get("issuer"),
                "skill_id": meta.get("skill_id"),
                "skill_version": meta.get("skill_version"),
                "error": "\n".join(_error_lines(meta)) or None,
            }
        )

    checked = len(text_lines)
    text_lines.append(f"{checked} {'file' if checked == 1 else 'files'} checked")
    _output(ctx, lambda: "\n".join(text_lines), results)
    sys.exit(worst_exit)


@cli.command(cls=_FileCommand)
@click.argument("file", type=click.Path(exists=True))
@click.pass_context
def inspect(ctx: click.Context, file: str) -> None:
    """Show signature metadata without verifying."""
    from skillsign.sidecar import read_sidecar
    from skillsign.skill_tree import find_sidecar, sidecar_exists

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

    subject_cn, issuer_cn = _extract_cert_names(data["certificate"])
    _output(
        ctx,
        lambda: _format_inspect_output(file, data, subject_cn, issuer_cn),
        {
            "file": file,
            "signed": True,
            "signer": data["signer"],
            "skill_id": data["skill_id"],
            "skill_version": data["skill_version"],
            "timestamp": data["timestamp"],
            "digest": data["digest"],
            "rekor_log_id": data["rekor_log_id"],
            "rekor_timestamp": data["rekor_timestamp"],
            "cert_subject_cn": subject_cn,
            "cert_issuer_cn": issuer_cn,
            "files": [entry.path for entry in data.get("files", ())],
        },
    )


@cli.command(cls=_FileCommand)
@click.argument("file", type=click.Path(exists=True))
@click.pass_context
def unsign(ctx: click.Context, file: str) -> None:
    """Delete the sidecar file for a given SKILL.md."""
    from skillsign.skill_tree import find_sidecar, sidecar_exists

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
        sidecar_path.unlink()
    except OSError as e:
        _error(ctx, f"Error: {e}")
        sys.exit(EXIT_CLI_ERROR)

    sidecar_path_str = str(sidecar_path)
    _output(
        ctx,
        lambda: f"Removed: {escape_path(sidecar_path_str)}",
        {"file": file, "removed": True},
    )
