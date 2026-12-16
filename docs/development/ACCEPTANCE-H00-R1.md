# H00-R1 — purchase decision and backup characterization

Date: 2026-12-16
Parent: 6ea132955b6a6536f44c1350d9b524e7ac0395b0
Upstream CLI blob: aeaa92ee34b8431333cce0658ec2e83b6c6be1b7
Verdict: HOLD — not safe to rely on for live workspace or purchase acceptance.

## Execution evidence
Linux container, Python 3.13.5, disposable HOME and TMPDIR. Executed only AST-selected helper definitions and synthetic data. No Claude application, sign-in, external service, real workspace, or credentials accessed.
Command: python3 -m unittest discover -s tests -v
Exit: 0; 26 tests in 0.030s.
- 4/4 original defect reproductions.
- 14/14 isolated synthetic JSON planner tests.
- 8/8 new backup and writer characterization tests.

Existing published test/planner blob IDs matched local copies. New test blob: bcb651dd9a3d48be87d5f3027dafebf7c7927166.
Direct GitHub checkout remains blocked by container DNS. The test source is a local assembly of six exact upstream helper excerpts; their SHA256 checks passed. This is not a full-tree or macOS application run.

## Observed backup behavior
1. Basic local session bytes copied without changing source.
2. Desktop Memory, extension state and worktree metadata absent from the backup fixture.
3. skills-plugin and rpm directories intentionally excluded.
4. A copied symlink does not independently preserve its target.
5. No generated integrity manifest.
6. An injected copy failure leaves an incomplete backup directory.
7. Retention pruning does not verify recovery quality before deleting older backups.
8. An injected atomic-replacement failure preserves old destination bytes but leaves a temporary file.

Passing characterization tests reproduce existing behavior; they do not certify safety.
No production code changes.

## Remaining gates
- Exact checkout test on isolated Linux/macOS, with filesystem type recorded.
- Verified local backup completeness and independent restore tests; transaction and filesystem safety invariants.
- Evidence of supported local session continuation and distinct account/cloud ownership. Do not manipulate authentication or service controls.
- A successful filesystem test cannot establish authorization to combine usage allowances, cloud chat portability, or guarantee uninterrupted sessions. Official account switching is distinct from these claims.
- No access to or modification of the owner's actual projects, real invoices, backups or application data.

Next: verify this revision on a disposable macOS runner and design the independent, non-auth backup/recovery tests. Keep application installation and purchase-dependent acceptance on HOLD.

## CI follow-up — 2026-12-16

The full checkout Linux job at `140fbba0816458285f0b4ed536382245e59247c4` passed all 26 tests. The macOS job was cancelled and remains untested. See [the durable CI evidence record](evidence/H00-R1-ci-49757684905.md) for exact output, provenance, limitations and current gate. This supersedes the earlier full-tree execution gap for Linux only. H00 remains HOLD.

## Native macOS CI follow-up

The prior ARM64 jobs were cancelled at runner acquisition. A new Intel macOS runner completed successfully alongside Linux at tested SHA `377bb74f12d90777fc5597673eff381d3822c35a` (26/26 on each, APFS verified on macOS 15.8.3). [Full evidence](evidence/H00-R1-runner-allocation.md). H00 remains HOLD pending remaining gates; no application fix or live account continuity is certified.
