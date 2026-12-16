# H00-R1 checkpoint — 2026-12-16

Status: INCOMPLETE / HOLD. This is the current handoff, not stage acceptance.

## Baseline and verified evidence

- Upstream baseline: `e2110cfed99683fd0c079604b364b93fd395b0a2`; CLI blob `aeaa92ee34b8431333cce0658ec2e83b6c6be1b7`.
- [Original H00 handoff](https://github.com/DXBMARK/claude-switch/blob/6ea132955b6a6536f44c1350d9b524e7ac0395b0/docs/development/HANDOFF.md): 18 synthetic tests; full checkout unavailable locally due to DNS.
- [H00-R1 backup characterization](ACCEPTANCE-H00-R1.md): 26/26 on isolated Linux Python 3.13.5 using pinned helper excerpts; test commit `2a7c1b6feebf86916dc0368775ff549ae50d3e77`.
- [Full checkout CI evidence](evidence/H00-R1-ci-49757684905.md): tested SHA `140fbba0816458285f0b4ed536382245e59247c4`, run 49757684905. Ubuntu 26/26 PASS (Python 3.14.4); macOS CANCELLED / NOT TESTED. Raw macOS log unavailable (404). Billing/runner causality unverified.
- This documentation slice records the evidence policy and verified CI results only. No behavioral change or fresh test run. The remote documentation commit SHA is verified after publication, rather than embedded as a self-reference.

## Current gate

H00 remains open: macOS and independent review pending. H01 synthetic candidate only; H02-H06 not started. No transaction integration, backup restore, live application compatibility, account portability, or release accepted.

## Next authorized work

1. Verify branch, actual HEAD, current working tree and [roadmap](ROADMAP.md).
2. Review [evidence policy](EVIDENCE_POLICY.md) and [compatibility contract](COMPATIBILITY.md).
3. Obtain verified macOS synthetic test execution when a suitable isolated runner is available; record actual filesystem, Python version, full results and tested SHA. Do not use real user data or change billing.
4. Design independent non-auth backup/recovery and filesystem safety tests. Keep characterization tests separate from fix acceptance tests; use test-first safety invariants.
5. Preserve project data and account boundaries. Stop at the review gate; no live app installation, sign-in/switch actions, release or upstream PR.

Rollback: retain all prior evidence in Git history; use a reviewed revert if documentation correction is needed. Never reset or clean a working tree containing unfinished work.

## Attempt 2 update

The cancelled macOS job was retried successfully at the scheduling/API level. Current observed test status: QUEUED / NOT VERIFIED. See [CI evidence](evidence/H00-R1-ci-49757684905.md#attempt-2--2026-12-16) and [job 153298407637](https://github.com/DXBMARK/claude-switch/actions/runs/49757684905/job/153298407637). Same tested SHA; no runtime or test changes. H00 remains HOLD; do not infer acceptance from scheduling.

## Runner allocation remediation

Attempt 2 ended CANCELLED / NOT TESTED; the screenshot and job metadata establish a hosted ARM64 runner acquisition failure before test steps. Changed the macOS fixture job to the official standard Intel pool and improved filesystem diagnostics. See [runner allocation investigation](evidence/H00-R1-runner-allocation.md). Static validation passed; new CI execution is pending verification. ARM64 and actual target macOS version coverage remain separate open gates. No runtime/test changes. H00 remains HOLD.

## Verified native macOS result

CI run [49766760894](https://github.com/DXBMARK/claude-switch/actions/runs/49766760894) completed successfully at tested SHA `377bb74f12d90777fc5597673eff381d3822c35a`. Linux 26/26; macOS 15.8.3 Intel/APFS 26/26. The runner acquisition workaround succeeded. See [complete sanitized results](evidence/H00-R1-runner-allocation.md#verified-remediation-outcome--run-49766760894). H00 remains HOLD for independent review, ARM64/actual target version coverage, and the separate later integrity and live compatibility gates. No runtime/test changes. Do not infer production readiness.
