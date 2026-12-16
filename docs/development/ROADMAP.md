# Workspace integrity contribution roadmap

Baseline: upstream v1.3.0, e2110cfed99683fd0c079604b364b93fd395b0a2. Keep main unchanged. Use dev and bounded reviewable changes. No release, installation, or upstream submission without review.

## Constitution
- Preserve originals and unknown data; never silently discard conflicting values or guess undocumented schemas.
- Work only in disposable offline fixtures. No access to real home directories, repositories, application processes, browser databases, authentication stores, external services, or real user data during tests.
- Keep authorization, organization boundaries, billing, authentication, and usage enforcement unchanged. Cloud/account data is not a local filesystem migration target.
- Public repository: synthetic data and redacted evidence only. Never commit credentials, private paths, logs, transcripts, memory or customer data.
- Treat local Claude Code, Desktop, Cowork and cloud data as distinct compatibility surfaces.
- Follow [Execution evidence and commit documentation](EVIDENCE_POLICY.md) for every commit and test; never conflate a prototype with integration acceptance.

## Stages and dependency gates
| Stage | Deliverable | Exit gate |
|---|---|---|
| H00 | Pinned baseline; source/compatibility inventory; isolated characterization tests | Reproduction on full pinned tree, review of evidence |
| H01 | Strict, pure JSON planning and versioned schema adapters | Conflict preservation; schema evidence; negative tests |
| H02 | Filesystem containment and cooperative exclusive locking | No writes outside fixture root; race, links, permissions and path tests |
| H03 | Verified snapshots, staged commit, durable journal, recovery | Process termination and interruption during rollback; independent restore verification |
| H04 | Bounded integration of approved local, non-auth integrity operations | All regression tests; no behavior change outside approved scope; macOS APFS validation |
| H05 | Arabic localization and RTL | Native macOS UI, English parity, mixed direction and accessibility |
| H06 | Candidate acceptance and upstream review | Independent review, full evidence, owner approval |

The H01 pure planner uses a synthetic records schema only. It is deliberately not imported by the upstream CLI. Do not infer real application schema from it.

## Handoff
After each accepted slice, publish a sanitized checkpoint containing stage ID, scope, parent and tested commit, remote ref, test evidence, outstanding blockers, rollback path and exact next task. Stop the session. Start the next session from the latest accepted checkpoint after checking branch, commit, working tree, current roadmap and evidence. If interrupted, keep a separate INCOMPLETE checkpoint; do not relabel unfinished work as accepted. Preserve uncommitted files and do not reset or clean them. Maintain a single writer per working tree. The full original user conversation is not a prerequisite to resume a documented task.

## Current status
H00: full-tree Linux and macOS 15.8.3 Intel/APFS 26/26 PASS each; ARM64, target OS and independent review pending. See [CI evidence](evidence/H00-R1-runner-allocation.md).
H01: isolated candidate only.
H02-A: independent staging primitives implemented; focused local 24/24 PASS; full repository Linux and macOS Intel/APFS 50/50 PASS each; remaining H02 gates and independent review pending. See [contract](FILESYSTEM_SAFETY.md) and [evidence](evidence/H02-A-filesystem-primitives.md).
H02-B: read-only inventory, explicit permission status and real process lock/termination tests implemented; local 42/42 filesystem tests PASS, three unprivileged permission probes PASS. Full repository CI Linux and macOS Intel/APFS 68/68 PASS each; remaining review/metadata and target platform gates pending. See [evidence](evidence/H02-B-inventory-and-process-locks.md).
H03-H06: not started.
Production use: HOLD.

### H00 runner coverage clarification

Use standard macOS Intel runner for the next native fixture run after two ARM64 allocation failures. This does not remove ARM64 or target-version compatibility from acceptance. See [runner allocation evidence](evidence/H00-R1-runner-allocation.md).

### Native macOS CI verified

Run 49766760894: Ubuntu and macOS 15.8.3 Intel/APFS each passed all 26 characterization/planner tests on `377bb74f12d90777fc5597673eff381d3822c35a`. Intel runner acquisition workaround verified. ARM64/target-version evidence and independent review remain open. See [results](evidence/H00-R1-runner-allocation.md#verified-remediation-outcome--run-49766760894).

## Owner-approved pre-localization merge gate (2026-12-16)

Complete H00-H04 applicable acceptance gates, independent review and regression evidence before opening the integration PR from dev to the fork's main. Merge only after all required checks pass and outstanding safety blockers are closed; verify the merged tree with the full suite, record its SHA and publish a stable handoff before starting H05. If merged-tree checks fail, stop and remediate through a reviewed PR. No upstream submission or production installation is authorized by this gate.

H05 is documentation-first: inventory every officially published README and documentation file at the accepted source revision; produce idiomatic, professional Modern Standard Arabic translations, not literal machine translation. Preserve technical meaning, warnings, code, commands, identifiers, paths, links, images and examples. Keep English originals; provide language navigation, source revision tracking, consistent glossary and bilingual technical review. Check translated coverage, links/anchors, code parity and mixed-direction rendering before UI localization. H05-A documentation inventory/translation; H05-B linguistic and technical review; H05-C UI strings; H05-D RTL/mixed direction; H05-E accessibility and regression tests; H05-F review and contribution preparation. Exact translated file layout is deferred until source inventory. No claim of upstream endorsement before maintainer acceptance.
