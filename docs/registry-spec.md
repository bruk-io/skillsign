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
2. **The consumer states which skill it expects.** For each skill it verifies, the
   consumer states the expected `skill_id` in a lockfile, an install request or its
   configuration, none of them taken from the skill. The sidecar's `skill_id` alone
   never decides whether a registry applies or which record is read. Otherwise
   another genuine skill, with its own valid sidecar and record, can be put in
   this one's place.
3. **It fails closed.** Where a registry applies and its records cannot be fetched,
   are expired or do not verify, the skill is not verified.
4. **Records only tighten.** A registry record can reject a skill that would
   otherwise verify. It cannot make a skill verify that would otherwise fail, and it
   cannot add a signer the consumer's trust does not allow.

## 3. Namespace ownership

### 3.1 What is claimed

A namespace is the `{host}/{owner}` prefix of a `skill_id`. This draft covers
`github.com` only. Other hosts would each need their own proof of ownership.

The registry and its clients match namespaces and skill names ignoring ASCII case,
so that `github.com/Example-Org/linter` and `github.com/example-org/linter` are one
entry. That match only finds the entry. A record holds the exact `skill_id` that may
be signed, set by the first release and never changed, and a sidecar's `skill_id`
must equal it exactly, case included.

### 3.2 Proof

The proof is a GitHub Actions OIDC token, sent to the registry with the publisher
list of Section 3.3 by a workflow that runs in a claim repository of the owner:
`{owner}/.skillsign-namespace`. This works for organisations and for personal
accounts. The registry accepts a claim only when:

- the token verifies against GitHub's published keys, has not expired, has not been
  used before and has the audience of a claim for exactly that publisher list
  (Section 4.1);
- `repository_owner` equals the owner of the namespace, ignoring case;
- `repository` is the claim repository, and `repository_id` is the one recorded at
  the namespace's first claim, where there has been one;
- `ref` is that repository's default branch, and the event is `push` or
  `workflow_dispatch`, not one that code from a fork can start.

Holding an email identity is not proof. An interactive sign-in certificate carries an
email address, not a GitHub user name, so it cannot show who owns a path.

The proof shows control of the claim repository, not ownership of the organisation,
and no claim in the token says what role a person holds there. An ordinary member may
be able to get that control:

- **Where the claim repository does not exist**, whoever can put a repository of that
  name in the organisation can make the first claim. By default GitHub lets every
  member create a repository, and become its admin, or transfer one in. An admin of
  any repository in the organisation can also rename it to that name, so restricting
  repository creation is not enough on its own.
- **Where it exists**, whoever can run a workflow on its default branch can claim.
  That includes every member if the organisation's base permission is write and the
  branch is not protected.

Owners should therefore create the claim repository and make the first claim
themselves, before anyone else does, even if they do not yet mean to publish. They
should give write access to it only to people who may claim the namespace, protect its
default branch, and have the claim workflow read the publisher list from a committed
file, not from inputs that whoever starts it can set.

The first claim fixes the claim repository by its numeric ID. A later claim from a
repository with another ID, such as one created under the same name after the first
was deleted, renamed or transferred away, is refused and changes nothing until a
registry operator has reviewed it. This holds after the proof has expired.

### 3.3 What the registry records

| Field | Purpose |
|---|---|
| `namespace` | `github.com/{owner}` |
| `owner_id` | The numeric `repository_owner_id` from the claim token |
| `claim_repository_id` | The numeric `repository_id` from the first claim token |
| `publishers` | The workflows allowed to release under the namespace (below) |
| `verified_at` | When ownership was last proved |

The publisher list is what the signer of a release is checked against. It is changed
only by a new proof from the claim repository. Each entry holds:

| Field | Required | Compared with |
|---|---|---|
| Signer identity | Yes | The certificate's SAN, exactly |
| Issuer | Yes | The certificate's OIDC issuer, which is `https://token.actions.githubusercontent.com` |
| Source repository owner ID | Yes | Source Repository Owner Identifier, `1.3.6.1.4.1.57264.1.17` |
| Source repository ID | Yes | Source Repository Identifier, `1.3.6.1.4.1.57264.1.15` |
| Workflow commits | For a reusable workflow of another repository | Build Signer Digest, `1.3.6.1.4.1.57264.1.10` |
| Source ref | This, an environment, or both | Source Repository Ref, `1.3.6.1.4.1.57264.1.14`, and the token's `ref` |
| Environment | This, a source ref, or both | Deployment Environment, `1.3.6.1.4.1.57264.1.23`, and the token's `environment` |
| Skill scope | Yes | The `skill_id`: a list of skill names, or `all_skills: true` |

Skill scope is always stated. An entry that covers every skill of the namespace,
including ones not yet published, says `all_skills: true`. An entry with neither
that nor a non-empty list of names, or with both, is refused.

Every entry restricts which runs of the caller may release. Without that, a
reusable workflow's identity and the two IDs are the same on every branch, so anyone
who can push a branch that calls the workflow could release.

- A **source ref** is one full branch ref, such as `refs/heads/main`, compared
  exactly, with no patterns. It restricts only as far as the branch is protected.
- An **environment** is the name of a GitHub deployment environment of the source
  repository, compared exactly with both the certificate and the release token. The
  job that signs and requests the release token must therefore run in it. For a
  reusable workflow, that job is inside the called workflow. The owner MUST limit
  the environment to protected branches or tags, or require reviewers. GitHub
  creates an environment that a workflow names and that does not exist, with no
  protection rules, and the claim does not say whether any are set.
- **Tag releases** use an environment whose deployment rule allows only the release
  tags, with a tag ruleset that limits who can create or move them. A source ref
  cannot name them: each tag is a different ref, and anyone who can push a tag can
  put it on a commit of their choosing. The signer identity must also stay the same
  from tag to tag, as that of a reusable workflow referenced at a fixed ref does.

The registry cannot see branch protection, tag rulesets or environment rules. The
owner is responsible for them.

The signer identity and the issuer are built from names, which can be given up and
taken by someone else. The two IDs are not. The owner states them in the list; the
registry does not look them up by name. A certificate that lacks an extension an
entry compares, or holds an empty or different value, does not match the entry.

For a reusable workflow, the certificate's identity names the workflow's repository,
while the two IDs identify the caller. The IDs stop a re-registered caller name, and
stop anyone else who calls the workflow. They say nothing about who holds the name
that owns the workflow: whoever takes that name can put other code at the same path,
and it runs in the publisher's own job. Fulcio records no ID for the workflow's
repository, so an entry whose signer identity names a repository other than its
source repository MUST list the workflow commits it accepts. A new version of the
workflow takes a new claim.

An email identity cannot be a publisher in this draft. Its certificate carries
neither ID, and it cannot give the proof of Section 4.1. In a namespace that the
registry covers, a skill signed only with an email identity is therefore not
verified.

### 3.4 Renames, transfers and reuse

A GitHub name can be given up and registered by someone else. The registry therefore
binds a namespace to `owner_id`. A claim token with the right name and a different ID
is refused, and the namespace is frozen until a registry operator has reviewed it.

Someone who takes the name need not submit a claim. Their repository and workflow can
have the same signer identity and issuer as before, so releases are held to the
publisher's IDs (Section 3.3), which they do not have.

Review of a frozen namespace, or of a claim from another claim repository, is
limited. A `skill_id` belongs to the `owner_id` of its first release, and no review,
operator action or new claim moves it to another. The registry never removes a
record. A review may give the namespace to a new `owner_id`, which can then release
only under skill names that have never had a release. The earlier skills get no new
releases; their current releases stay recorded, and only a registry operator can
withdraw them. Clients hold the registry to this (Section 4.4).

The consumer's signer trust does not help against a reused name: the new holder can
produce the same signer identity and issuer.

A renamed owner claims the new name as a new namespace, and the old one accepts no
new releases.

A proof expires after a period the registry sets. An expired namespace accepts no new
releases until it is proved again. Releases already recorded stay valid.

## 4. Releases and rollback

### 4.1 Publishing

Sidecars and release numbers are public, so holding them shows nothing about who is
asking. Every request from an owner or a publisher therefore carries a fresh GitHub
Actions OIDC token whose audience covers the request:

```
{registry}/{action}/{SHA-256 of the request as RFC 8785 canonical JSON}
```

`action` is `claim`, `release` or `withdraw`. A token cannot be used for another
request, and the registry accepts each token once.

To release, a publisher sends the skill's sidecar and a release token. The request
that the token covers holds the `skill_id`, the digest, the SHA-256 of the sidecar
and the number of the release it replaces, which is `0` for a first release. The
registry records the release only when:

1. the signature, certificate and signed entry timestamp in the sidecar verify over
   the digest that its file list, `skill_id` and `skill_version` produce, and its
   format is not below `min_sidecar_version`;
2. the certificate matches a publisher entry of the `skill_id`'s namespace, on every
   field the entry holds, its skill scope included (Section 3.3);
3. the release token verifies against GitHub's published keys, has not expired or
   been used, has the audience of this request, comes from a `push`, `release` or
   `workflow_dispatch` event, and matches the same publisher entry:
   `https://github.com/` followed by its `job_workflow_ref` is the signer identity, and
   its issuer, `repository_owner_id`, `repository_id` and, where the entry holds them,
   `job_workflow_sha`, `ref` and `environment` agree;
4. the stated previous release number is the current one, so that a request made
   before another release cannot overwrite it;
5. the digest has never been released under this `skill_id`, and the
   `skill_version` has not either;
6. where the skill already has a record, the `skill_id` equals the record's exactly,
   and the namespace's `owner_id` equals the record's.

Condition 3 is what stops someone else from submitting a genuine sidecar that was
never recorded, such as a build that was never released, and making it the current
release. Condition 4 alone would not: the current number is public.

Releasing earlier content again takes a new `skill_version`, which gives a new digest
and a new release number.

A claim records no releases, and the registry takes none from a transparency log or
anywhere else. A skill signed before its namespace was registered is not verified
until a publisher releases it under the conditions above. Its existing sidecar can be
used if it meets them; one signed with an email identity, or whose certificate lacks
an extension the entry compares, has to be signed again by a publisher.

### 4.2 The release record

The registry publishes one record for each skill:

```yaml
record_version: 1
skill_id: github.com/example-org/python-linter
owner_id: "1234567"               # set by the first release, never changes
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

A consumer whose configuration assigns any namespace to a registry states the
expected `skill_id` of every skill it verifies (Section 2). A skill with none stated
is not verified.

The client:

1. rejects a sidecar whose `skill_id` is not exactly the expected one, before it
   reads any record;
2. decides from the expected `skill_id`, matching the namespace ignoring ASCII case,
   whether the registry applies. The steps below are for a skill it applies to;
3. refreshes the TUF metadata and reads the record for the expected `skill_id`. No
   record means not verified;
4. requires the record's `skill_id` to equal the expected one exactly;
5. requires the record's `owner_id` to equal the one it pinned for this `skill_id`,
   where it has one;
6. rejects the skill when the record's `release` is listed in `withdrawn`;
7. rejects a sidecar whose format version is below `min_sidecar_version`;
8. requires the sidecar's bytes to hash to `sidecar_sha256` and its digest to equal
   `digest`;
9. requires `release` to be at least the highest it has accepted before for this
   `skill_id`;
10. then verifies the signature as the specification says.

When every step passes, the client stores the `release` and, the first time, the
`owner_id`. It keeps both for each registry and `skill_id`, ignoring ASCII case. A
changed `owner_id` leaves the skill not verified until the consumer removes the pin
by hand; nothing a registry sends removes it.

So an old sidecar served with its old files fails at step 8, and an old record served
with them fails on TUF expiry or, on a machine that has seen the newer one, at
step 9.

A client accepts only the current release. A record holds nothing about earlier ones
beyond the withdrawn numbers, so there is no way to stay on an older release of a
skill in a namespace the registry covers.

### 4.5 Withdrawal

Withdrawing a release is how a bad one is refused (step 6 of Section 4.4). A
publisher of the namespace does it with a withdraw token, whose request holds the
`skill_id` and the release number, and which must match a publisher entry for that
skill as in condition 3 of Section 4.1. The namespace's `owner_id` must also equal
the record's. A registry operator can also withdraw a release on their own
authority. Withdrawal cannot be undone. Until a newer release is recorded, the
skill is not verified at all; fixed content is released under a new
`skill_version`.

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

- **A first claim by someone other than the owner.** Until the first claim, anyone
  who can get control of the claim repository as Section 3.2 describes can register
  the namespace, name their own publishers and release or withdraw under it. The
  consumer's signer trust still limits which releases verify, but real releases can be
  kept out or withdrawn. The claim repository ID does not help, because it is the one
  the first claim set. An organisation owner, who has admin on every repository,
  recovers by removing the others' access to the claim repository and claiming again
  from it, or through a registry operator if it is gone. Withdrawals already made
  stay.
- **A compromised publisher.** Whoever can run a listed publisher workflow, or
  change what it runs, can release anything it is listed for, including an old
  build that was never released. A workflow commit pin does not cover what that
  commit calls by name. A source ref or environment is only as strong as the
  branch, tag and environment protection behind it, which the registry cannot
  check. Withdrawal is a remedy after the fact.
- **A compromised registry.** Its online keys can point a skill at any release
  signed by a signer the consumer already trusts, including an old one that a new
  client has not seen. It cannot move a skill to another `owner_id` for a client
  that has pinned it. Offline root keys allow recovery. A public log of records,
  which this draft does not design, would make it visible.
- **First use.** A client that has seen nothing relies on TUF expiry alone, so it can
  be held on an old record until that expiry, and it has no `owner_id` pinned.
- **A wrong expected `skill_id`.** A consumer who copies it from the sidecar it is
  checking has stated nothing.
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
5. Should an email identity be able to publish? It needs immutable identity and a
   proof for each request that its issuers can give.
6. Should a consumer be able to stay on an older release? Records would need a
   signed history of the number, digest and sidecar hash of each release.
7. Should a first claim need evidence that only an organisation owner can give? One
   candidate is installing a registry GitHub App that asks for an organisation
   permission, which a repository admin cannot install.

### Choices made here that can be overridden

Each takes the stricter option.

- A skill with no expected `skill_id` is not verified once any namespace is assigned
  to a registry. The alternative, checking only the skills that state one, lets a
  sidecar choose a namespace outside the registry.
- Every publisher entry restricts the caller, not only one naming a reusable
  workflow of another repository. A reusable workflow referenced from its own
  repository has the same gap, and the registry need not tell the cases apart.
- An environment may stand in for a source ref, although the registry cannot check
  its protection rules. Allowing a source ref only would be stricter still, and
  would rule out tag releases.
- An environment is compared with the certificate as well as the release token.
  This depends on the Sigstore instance issuing
  `1.3.6.1.4.1.57264.1.23`, which Fulcio documents; confirm it before building.
- A `skill_id` never changes `owner_id`, and clients also pin it. The cost: an
  owner who loses an account or deliberately moves to another one, under the same
  name, must publish under new skill names.
