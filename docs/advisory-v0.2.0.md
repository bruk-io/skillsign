# Advisory: SkillSign v0.2.0 reports VERIFIED for replaced skills

**Status:** linked from the notes of the v0.2.0 release. It has not been published as a GitHub security advisory.

**Do not rely on a `VERIFIED` result from v0.2.0.** It does not show that the skill comes from anyone you trust, or that its files are the ones that were signed. The command calls itself version `0.1.0` at this tag.

## What v0.2.0 accepts

Each case below ends in exit code `0`.

1. **A skill replaced and signed by someone else.** `verify` has no option to say whom you trust, so a signature from any identity passes. Fulcio issues a certificate to anyone who can sign in. For a signer that is an email address, the `skill_id` owner is not checked either, so the replacement can keep the original author's `skill_id`. The only sign is the `Signer:` line of the text output.
2. **Changed or added files beside `SKILL.md`.** Only `SKILL.md` is signed. A script that the skill runs can be changed, and files added, after signing.
3. **A signature that was never logged.** The signed entry timestamp (`rekor_set`) is never checked. The log entry and the time in the sidecar can be made up, so a certificate that has expired is accepted when the sidecar states a time at which it was valid.
4. **With `--strict`, a log entry of another signature.** The entry at `rekor_log_index` must have the same digest. Its signature and certificate are not compared.
5. **Skills that were never checked.** A pattern such as `**/SKILL.md` passes over hidden directories, `.claude` among them, so the command succeeds while the skills there were not read. A directory argument checks only the `*.md` files directly in it.

## How this was shown

The code at the tag `v0.2.0` was run with a test certificate authority in place of Fulcio, and for case 4 with a stand-in for the Rekor answer. No real Sigstore service was used.

A wheel built from the tag leaves out the `skillsign.infra` package, so the way to run that release is from a clone, as its README says.

## What to do

No fixed release exists yet. Use a clone of `main`, and state whom you trust:

```bash
uv run skillsign verify \
  --signer you@example.com \
  --signer-issuer https://github.com/login/oauth \
  my-skill/SKILL.md
```

Signatures made by v0.2.0 are not accepted by `main`. The author of a skill has to review all of its files and sign it again with `sign --force`.
