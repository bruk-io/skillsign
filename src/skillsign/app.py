"""The application: the commands bound to the real providers."""

from skillsign.infra import auth, clock, rekor, signer, tuf
from skillsign.presentation.cli import cli
from skillsign.presentation.edges import Edges


def real_edges() -> Edges:
    """Return the edges that reach Sigstore, the network and the clock."""
    return Edges(
        trust_root=tuf.get_trusted_root,
        rekor_entry=rekor.query_rekor_entry,
        identity_token=auth.get_identity_token,
        ambient_credential=auth.detect_ambient_credential,
        read_token=auth.read_token,
        sign=signer.sign_digest,
        now=clock.now,
    )


cli.edges = real_edges

__all__ = ["cli", "real_edges"]
