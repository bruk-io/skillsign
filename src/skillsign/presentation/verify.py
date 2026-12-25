"""The order of calls that verifies a skill, Section 8.2 of the SkillSign spec.

The trust root comes from the Sigstore TUF repository. Verification fails when
it cannot be refreshed; cached data is read only when offline is requested.

Strict mode also fetches the log entry from Rekor and requires it to be the
entry for this signature.
"""

import logging
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from cryptography import x509

from skillsign.domain.errors import (
    SidecarNotRegularError,
    SidecarTooLargeError,
    SkillSignError,
)
from skillsign.domain.log_entry import FetchedEntry, LogEntry, mismatched_fields
from skillsign.domain.policy import effective_mode
from skillsign.domain.verify import (
    Details,
    Outcome,
    Trust,
    TrustRoot,
    VerificationResult,
    judge,
    judge_owner,
    judge_policy,
    judge_rekor_entry,
    rekor_unavailable,
    sidecar_details,
    warn_offline,
)
from skillsign.infra import files, sigstore_trust
from skillsign.presentation.edges import Edges
from skillsign.presentation.errors import translated
from skillsign.presentation.skills import (
    find_sidecar,
    read_sidecar,
    read_skill_tree,
    shown,
    sidecar_exists,
)

# The name the warnings have always been logged under
_logger = logging.getLogger("skillsign.verify")


def as_trust_root(root: Any) -> TrustRoot | None:
    """Return what verification takes from a trust root, or None without one."""
    if root is None:
        return None

    def fulcio_certs(signed_at: datetime) -> list[x509.Certificate]:
        with translated():
            return sigstore_trust.fulcio_certs(root, signed_at)

    def check_set(
        log_id: str, payload: bytes, signature: bytes, signed_at: datetime
    ) -> None:
        with translated():
            sigstore_trust.verify_set(root, log_id, payload, signature, signed_at)

    def check_sct(cert: x509.Certificate, issuers: list[x509.Certificate]) -> None:
        with translated():
            sigstore_trust.verify_sct(root, cert, issuers)

    return TrustRoot(
        fulcio_certs=fulcio_certs, check_set=check_set, check_sct=check_sct
    )


def _check_rekor(entry: LogEntry, details: Details, edges: Edges) -> Outcome | None:
    """Fetch the entry at the log index and require it to match (step 10)."""
    try:
        with translated():
            record = edges.rekor_entry(entry.log_index)
        fetched = FetchedEntry(
            body=record.body,
            integrated_time=record.integratedTime,
            log_id=record.logID,
            log_index=record.logIndex,
        )
        different = mismatched_fields(entry, fetched)
    except Exception as e:
        return rekor_unavailable(e, details)
    return judge_rekor_entry(different, details)


def verify_skill(
    skill_file: Path,
    *,
    edges: Edges,
    trust: Trust,
    offline: bool = False,
    offline_age_skip: bool = False,
    strict: bool = False,
) -> Outcome:
    """Verify a skill directory against the sidecar of its SKILL.md.

    The details of the outcome hold whatever could be read before a failure,
    and an error if the result is not VERIFIED.

    Steps implemented:
      1. Locate sidecar: <filename>.skillsign, ignoring case
      2. Read and parse the sidecar
      3. Read every file of the skill directory
      4-11. Judge what was read, with one Rekor query in strict mode
      12. Apply the policy, if there is one

    The trust is whom the caller trusts to have signed the skill. A policy with
    an age limit makes the run strict.
    With offline=True nothing is fetched: the cached trust root is used without
    being checked, and the outcome warns of it. offline_age_skip leaves the age
    limits of a policy unchecked. The strict parameter enables live Rekor
    verification (step 10).

    It raises SkillSignError when the flags conflict or a file cannot be read.
    """
    strict, check_age = effective_mode(
        trust.policy,
        strict=strict,
        offline=offline,
        offline_age_skip=offline_age_skip,
    )
    outcome = _verify(
        skill_file,
        edges=edges,
        trust=trust,
        offline=offline,
        strict=strict,
        check_age=check_age,
    )
    return warn_offline(outcome) if offline else outcome


def _verify(
    skill_file: Path,
    *,
    edges: Edges,
    trust: Trust,
    offline: bool,
    strict: bool,
    check_age: bool,
) -> Outcome:
    """Run the steps of ``verify_skill`` in the mode it settled on.

    Raises:
        SkillSignError: A file cannot be read.
    """
    now = edges.now()

    # Step 1: Locate sidecar
    location = find_sidecar(skill_file)
    if not sidecar_exists(location):
        return Outcome(VerificationResult.UNSIGNED)

    # Step 2: Parse sidecar
    try:
        sidecar = read_sidecar(location.path)
    except (SidecarNotRegularError, SidecarTooLargeError) as e:
        return Outcome(VerificationResult.TAMPERED, Details(error=str(e)))
    except SkillSignError as e:
        if e.exit_code == 10:
            raise
        return Outcome(VerificationResult.MALFORMED_SIDECAR, Details(error=str(e)))

    details = sidecar_details(sidecar)
    if skill_file.name.casefold() != "skill.md":
        return Outcome(
            VerificationResult.MALFORMED_SIDECAR,
            replace(details, error="MALFORMED_SIDECAR: only a SKILL.md can be signed"),
        )

    # Step 3: Read every file of the skill
    if not files.exists(skill_file):
        raise SkillSignError(
            f"Cannot read skill file: {shown(skill_file)}", exit_code=10
        )
    tree = read_skill_tree(skill_file)
    if tree.limit is not None:
        # The walk stopped there, so no file can be named
        too_large = f"The skill is too large to verify: {tree.limit}"
        return Outcome(VerificationResult.TAMPERED, replace(details, error=too_large))

    # Steps 4-9
    root = as_trust_root(edges.trust_root(offline=offline))
    judged = judge(tree, sidecar, None, root, trust)
    for message, detail in judged.warnings:
        _logger.warning(message, detail)
    if judged.entry is None:
        return judged.outcome

    # Step 10 (strict mode): Require the live log entry to match.
    if strict:
        failure = _check_rekor(judged.entry, judged.outcome.details, edges)
        if failure is not None:
            return failure

    # Step 11
    outcome = judge_owner(
        sidecar,
        judged.outcome.details,
        require_match=trust.policy is None or trust.policy.require_signer_id_match,
    )
    if trust.policy is None or outcome.result is not VerificationResult.VERIFIED:
        return outcome

    # Step 12
    return judge_policy(
        trust.policy,
        sidecar,
        judged.entry,
        outcome.details,
        source=judged.source,
        now=now,
        check_age=check_age,
    )
