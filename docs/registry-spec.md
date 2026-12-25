# SkillSign Registry Specification (Draft)

!!! warning "Nothing in this document is implemented"

    There is no SkillSign registry, and no SkillSign command or library talks to one.
    This is a draft of how one would work. Nothing here changes what `skillsign`
    accepts or rejects today, and any part of it may change before it is built.

## 1. Why a registry

A signature says who signed a set of files under a `skill_id` and `skill_version`.
It cannot say three things:

- **Who may use a `skill_id`.** The signer chooses it. The owner-path check
  ([specification](spec.md), Section 8.3) compares names only, and is skipped for
  email signers.
- **Whether a release is the current one.** An old sidecar beside its old files
  verifies for as long as its signer is trusted (limitation M2).
- **Which versions a consumer should still accept.** Nothing states a floor for the
  release or for the signature format (limitation M1).

A registry answers these with records that it signs itself. It adds to signature
verification and never replaces it: a skill must still pass every check of the
specification against the signer and issuer that apply.

This draft assumes the version 2 sidecar, which covers the whole skill directory.

## 2. Ground rules

1. **The consumer states that a registry applies.** The registry, its root keys and
   the namespaces it is consulted for come from the consumer's own configuration,
   never from the skill, its sidecar or `skillsign.yaml`. Otherwise an attacker
   drops the registry by editing the files the registry is meant to check.
2. **It fails closed.** Where a registry applies and its records cannot be fetched,
   are expired or do not verify, the skill is not verified.
3. **Records only tighten.** A registry record can reject a skill that would
   otherwise verify. It cannot make a skill verify that would otherwise fail, and it
   cannot add a signer the consumer's trust does not allow.

## 3. Namespace ownership

### 3.1 What is claimed

A namespace is the `{host}/{owner}` prefix of a `skill_id`. This draft covers
`github.com` only. Other hosts would each need their own proof of ownership.

The registry compares namespaces and skill names ignoring ASCII case, so that
`github.com/Example-Org/linter` and `github.com/example-org/linter` are one entry.
A record holds the exact `skill_id` that may be signed.

### 3.2 Proof

The proof is a GitHub Actions OIDC token, sent to the registry by a workflow that
runs in a claim repository of the owner: `{owner}/.skillsign-namespace`. This works
for organisations and for personal accounts. The registry accepts a claim only when:

- the token verifies against GitHub's published keys, has not expired, has not been
  used before and names the registry as its audience;
- `repository_owner` equals the owner of the namespace, ignoring case;
- `repository` is the claim repository;
- `ref` is that repository's default branch, and the event is `push` or
  `workflow_dispatch`, not one that code from a fork can start.

Holding an email identity is not proof. An interactive sign-in certificate carries an
email address, not a GitHub user name, so it cannot show who owns a path. Membership
of an organisation is not proof either: only someone who can change the claim
repository can claim the namespace. Owners should protect its default branch.

### 3.3 What the registry records

| Field | Purpose |
|---|---|
| `namespace` | `github.com/{owner}` |
| `owner_id` | The numeric `repository_owner_id` from the token |
| `publishers` | The signers allowed to release under the namespace: each a signer identity and issuer, optionally limited to a source repository and ref, and to named skills |
| `verified_at` | When ownership was last proved |

The publisher list is what the signer of a release is checked against. It is changed
only by a new proof from the claim repository.

For a reusable workflow, the certificate's identity names the workflow's repository,
not the caller's. A publisher entry for one MUST name the source repository, read
from the certificate's Source Repository extension
(`1.3.6.1.4.1.57264.1.12`), or anyone who can call the workflow can release.

### 3.4 Renames, transfers and reuse

A GitHub name can be given up and registered by someone else. The registry therefore
binds a namespace to `owner_id`. A token with the right name and a different ID is
refused, and the namespace is frozen until a registry operator has reviewed it. A
renamed owner claims the new name as a new namespace, and the old one accepts no new
releases.

A proof expires after a period the registry sets. An expired namespace accepts no new
releases until it is proved again. Releases already recorded stay valid.

## 4. Releases and rollback

### 4.1 Publishing

A publisher sends the registry the skill's sidecar and the number of the release it
replaces. The registry records the release only when:

1. the signature, certificate and signed entry timestamp in the sidecar verify over
   the digest that its file list, `skill_id` and `skill_version` produce;
2. the signer and issuer match a publisher of the namespace;
3. the stated previous release number is the current one, so that a delayed or
   replayed upload cannot move the record back;
4. the digest has never been released under this `skill_id`, and the
   `skill_version` has not either.

Releasing earlier content again therefore takes a new `skill_version`, which gives a
new digest and a new release number.

### 4.2 The release record

The registry publishes one record for each skill:

```yaml
record_version: 1
skill_id: github.com/example-org/python-linter
release: 7                        # only ever increases
skill_version: 1.4.0
digest: sha256:<64 hex>           # the signed digest of the current release
sidecar_sha256: sha256:<64 hex>   # the exact bytes of its sidecar
min_sidecar_version: 2
withdrawn: [5]                    # releases that must not be accepted
```

`release` gives releases an order. `skill_version` cannot: the specification makes it
an opaque string. The sidecar's timestamp cannot either, since it is not signed, and
the Rekor time only says when a signature was logged, which anyone allowed to sign
can do again for old files.

`sidecar_sha256` pins one sidecar, so that an earlier signature of the same content
is not accepted in its place.

### 4.3 Record distribution

Records are published as targets of a
[TUF](https://theupdateframework.io/) repository with root keys kept offline. TUF
already provides what is needed: signed metadata, key rotation, version numbers that
a client will not let go backwards, and expiry that limits how long a mirror can
freeze a client on old data. This draft does not invent its own.

### 4.4 What a client does

For a skill in a namespace its configuration assigns to the registry, the client:

1. refreshes the TUF metadata and reads the record for the `skill_id`. No record
   means not verified;
2. requires the sidecar's bytes to hash to `sidecar_sha256` and its digest to equal
   `digest`;
3. requires `release` to be at least the highest it has accepted before for this
   `skill_id`, which it stores locally;
4. then verifies the signature as the specification says.

So an old sidecar served with its old files fails at step 2, and an old record served
with them fails on TUF expiry or, on a machine that has seen the newer one, at
step 3.

A consumer may deliberately stay on an older release by naming its digest in their
own configuration. It is accepted only if the registry has recorded it and has not
withdrawn it. A skill or sidecar cannot ask for this.

Withdrawing a release is how a bad one is refused. It takes a publisher of the
namespace or a registry operator, and it cannot be undone: the content is released
again under a new number.

## 5. Format and version downgrade

Three things can be downgraded, and each is closed separately.

| Downgrade | Defence |
|---|---|
| An older `skill_version` of the skill | The release record names one current release, and `release` only increases (Section 4). |
| An older sidecar format | `min_sidecar_version` is set for each skill. A client rejects a sidecar below it, and the registry refuses a release below it. It is only ever raised. |
| An older record format | A client rejects a `record_version` it does not know, and after accepting one version it rejects a lower one. It never reads part of a record. |

The registry starts at `min_sidecar_version: 2`. A version 2 client already refuses
version 1 sidecars, but a future format change needs the floor: without it, a client
that accepts both the old and the new format can be handed the old one.

The floor protects only clients that consult the registry. A client too old to know
about registries applies its own rules, so a consumer who relies on the floor must
also require a minimum `skillsign` version where it is installed.

## 6. What a registry does not solve

- **A compromised publisher.** Whoever can release as a listed publisher can release
  anything under that namespace. Withdrawal is a remedy after the fact.
- **A compromised registry.** Its online keys can point a skill at any release
  signed by a signer the consumer already trusts, including an old one that a new
  client has not seen. Offline root keys allow recovery. A public log of records,
  which this draft does not design, would make it visible.
- **First use.** A client that has seen nothing relies on TUF expiry alone, so it can
  be held on an old record until that expiry.
- **Changes after the check.** Files can be swapped between verification and load
  ([specification](spec.md), Section 11).
- **Lookalike names** (M11). Ownership proof does not stop `examp1e-org`.
- **Offline use.** A consumer that cannot reach the registry and holds only expired
  metadata gets no verified result for these namespaces.

## 7. Open questions

1. Who runs the registry, and who reviews a frozen namespace?
2. How long are a namespace proof and the TUF timestamp valid?
3. Are private skills supported? Records would make their names, versions and file
   hashes visible to whoever can read the registry.
4. Which result names and exit codes does a client report for a registry failure?
