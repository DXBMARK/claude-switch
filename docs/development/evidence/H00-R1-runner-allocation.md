# H00-R1 — macOS hosted runner allocation failure

Date: 2026-12-16
Status: INFRASTRUCTURE BLOCKED (original ARM64 attempts); Intel retry candidate, not yet accepted.
Parent: cca186af2f9fdad24d9192931bda2a09a341200c
Original tested SHA: 140fbba0816458285f0b4ed536382245e59247c4

## Diagnosis
[Run 49757684905](https://github.com/DXBMARK/claude-switch/actions/runs/49757684905) attempt 1 and attempt 2 both cancelled the macos-15 job before verified test execution. Attempt 2 job [153298407637](https://github.com/DXBMARK/claude-switch/actions/runs/49757684905/job/153298407637): API status completed/cancelled, no executed steps. Owner-provided screenshot showed:
- The job was not acquired by Runner of type hosted even after multiple attempts.
- Internal server error.
- Notice of capacity constraints on macOS arm64 runners.

The Ubuntu job succeeded. The observed failure boundary is runner acquisition, not Python, checkout, application code, or a failed assertion. The precise internal scheduling failure is not independently inspectable. Repeating the same ARM64 job without a change did not resolve it.

## Bounded change
Use standard `macos-15-intel` instead of `macos-15` in the existing Linux/macOS matrix. Keep the OS major version, test command, CLI fingerprint check, pinned checkout, disposable HOME/TMPDIR, timeout, permissions, and assertions unchanged. Do not use continue-on-error or skip tests. Record macOS version and identify the fixture filesystem using its device. An unavailable filesystem diagnostic is not APFS proof.

Official runner labels verified:
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- https://github.com/actions/runner-images/blob/main/README.md

Hypothesis: a different standard hosted hardware pool may allocate successfully. Intel execution is not evidence of ARM64 compatibility; the original ARM64 gate remains open. Do not repeatedly schedule the same unavailable pool. No service configuration changes.

## Pre-publication checks
Candidate workflow Git blob: `87d0db2963ddf1f0723a99b8f4df83c138b38ee8`.
Local isolated Linux validation: parsed YAML with PyYAML BaseLoader; asserted dev trigger, exact matrix labels, fail-fast false, read-only contents permission, no persisted checkout credentials, preserved isolated test invocation and Git diff check. Ran bash -n on both run blocks. All assertions and shell syntax checks passed (exit 0). These are static checks, not an Actions execution or a macOS test.

## Acceptance
New push must execute unchanged 26-test characterization suite. Record actual new commit SHA, runner OS/architecture, Python, filesystem, exact test output and conclusions in a follow-up evidence entry. Require full native macOS results; ARM64 and actual target macOS version still need separate coverage. Existing Linux evidence remains valid for its original tested SHA. No runtime or test changes, no live application or account access.

Rollback: revert this bounded workflow change using a reviewed commit. Retain failure evidence and do not mark H00 accepted until its outstanding gates are met.
