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

## Verified remediation outcome — run 49766760894

- [Tested SHA 377bb74f12d90777fc5597673eff381d3822c35a](https://github.com/DXBMARK/claude-switch/commit/377bb74f12d90777fc5597673eff381d3822c35a)
- [CI run 49766760894](https://github.com/DXBMARK/claude-switch/actions/runs/49766760894): completed / success, verified through GitHub API.
- Ubuntu x86_64: 26/26, Python 3.14.4, 0.116 s.
- macOS 15.8.3 Intel x86_64: 26/26, Python 3.14.7, 0.482 s; fixture volume APFS verified by diskutil.
- Both jobs: checkout, fingerprint checks, synthetic tests, Git diff and post-run steps succeeded. Exit 0; 52 successful test executions across 26 distinct tests, zero failures or skips.
- No runtime/test changes from the original characterization suite. No real account or workspace data used. Runner allocation remediation validated for Intel; ARM64/target OS and independent review remain open. No production safety claim.

### Sanitized test output

#### characterize (ubuntu-latest)

[Job 153315053941](https://github.com/DXBMARK/claude-switch/actions/runs/49766760894/job/153315053941)

```text
2026-12-16T09:42:32.7058297Z Python 3.14.4
2026-12-16T09:42:32.8900788Z test_backup_has_no_generated_integrity_manifest (test_backup_baseline.BackupBaselineTests.test_backup_has_no_generated_integrity_manifest) ... ok
2026-12-16T09:42:32.8993651Z test_basic_session_bytes_are_copied (test_backup_baseline.BackupBaselineTests.test_basic_session_bytes_are_copied) ... ok
2026-12-16T09:42:32.9086419Z test_copy_failure_leaves_partial_backup_directory (test_backup_baseline.BackupBaselineTests.test_copy_failure_leaves_partial_backup_directory) ... ok
2026-12-16T09:42:32.9176583Z test_excluded_workspace_directories_not_backed_up (test_backup_baseline.BackupBaselineTests.test_excluded_workspace_directories_not_backed_up) ... ok
2026-12-16T09:42:32.9268478Z test_memory_extensions_and_worktree_metadata_omitted (test_backup_baseline.BackupBaselineTests.test_memory_extensions_and_worktree_metadata_omitted) ... ok
2026-12-16T09:42:32.9362714Z test_retention_does_not_validate_older_backup_before_pruning (test_backup_baseline.BackupBaselineTests.test_retention_does_not_validate_older_backup_before_pruning) ... ok
2026-12-16T09:42:32.9453477Z test_symlink_target_outside_backup_is_not_archived (test_backup_baseline.BackupBaselineTests.test_symlink_target_outside_backup_is_not_archived) ... ok
2026-12-16T09:42:32.9543738Z test_writer_interruption_preserves_destination_but_leaves_temp (test_backup_baseline.BackupBaselineTests.test_writer_interruption_preserves_destination_but_leaves_temp) ... ok
2026-12-16T09:42:32.9640868Z test_conflicting_record_is_silently_discarded (test_baseline.BaselineTests.test_conflicting_record_is_silently_discarded) ... ok
2026-12-16T09:42:32.9738445Z test_directory_symlink_allows_write_outside_destination (test_baseline.BaselineTests.test_directory_symlink_allows_write_outside_destination) ... ok
2026-12-16T09:42:32.9834613Z test_interruption_leaves_destination_missing (test_baseline.BaselineTests.test_interruption_leaves_destination_missing) ... ok
2026-12-16T09:42:32.9928854Z test_malformed_source_becomes_active_destination (test_baseline.BaselineTests.test_malformed_source_becomes_active_destination) ... ok
2026-12-16T09:42:32.9933846Z test_conflict_never_returns_replacement (test_json_plan.JsonPlanTests.test_conflict_never_returns_replacement) ... ok
2026-12-16T09:42:32.9938771Z test_disjoint_records_preserved_in_destination_order (test_json_plan.JsonPlanTests.test_disjoint_records_preserved_in_destination_order) ... ok
2026-12-16T09:42:32.9943212Z test_duplicate_ids_within_one_document (test_json_plan.JsonPlanTests.test_duplicate_ids_within_one_document) ... ok
2026-12-16T09:42:32.9946724Z test_duplicate_nested_keys (test_json_plan.JsonPlanTests.test_duplicate_nested_keys) ... ok
2026-12-16T09:42:32.9950031Z test_identical_record_is_deduplicated (test_json_plan.JsonPlanTests.test_identical_record_is_deduplicated) ... ok
2026-12-16T09:42:32.9953764Z test_invalid_destination_reports_side (test_json_plan.JsonPlanTests.test_invalid_destination_reports_side) ... ok
2026-12-16T09:42:32.9956949Z test_invalid_utf8 (test_json_plan.JsonPlanTests.test_invalid_utf8) ... ok
2026-12-16T09:42:32.9959882Z test_malformed_source_reports_side (test_json_plan.JsonPlanTests.test_malformed_source_reports_side) ... ok
2026-12-16T09:42:32.9963825Z test_missing_or_invalid_identifier (test_json_plan.JsonPlanTests.test_missing_or_invalid_identifier) ... ok
2026-12-16T09:42:32.9967073Z test_nonfinite_numbers (test_json_plan.JsonPlanTests.test_nonfinite_numbers) ... ok
2026-12-16T09:42:32.9970771Z test_numeric_and_boolean_values_not_equivalent (test_json_plan.JsonPlanTests.test_numeric_and_boolean_values_not_equivalent) ... ok
2026-12-16T09:42:32.9974681Z test_precise_numeric_conflict (test_json_plan.JsonPlanTests.test_precise_numeric_conflict) ... ok
2026-12-16T09:42:32.9977829Z test_size_limit (test_json_plan.JsonPlanTests.test_size_limit) ... ok
2026-12-16T09:42:32.9980424Z test_unsupported_schema (test_json_plan.JsonPlanTests.test_unsupported_schema) ... ok
2026-12-16T09:42:32.9984923Z Ran 26 tests in 0.116s
2026-12-16T09:42:32.9986941Z OK
```

#### characterize (macos-15-intel)

[Job 153315054390](https://github.com/DXBMARK/claude-switch/actions/runs/49766760894/job/153315054390)

```text
2026-12-16T09:42:42.9842730Z Python 3.14.7
2026-12-16T09:42:43.0291530Z ProductVersion:		15.8.3
2026-12-16T09:42:43.5463990Z    File System Personality:   APFS
2026-12-16T09:42:43.6315360Z    Type (Bundle):             apfs
2026-12-16T09:42:44.5924610Z test_backup_has_no_generated_integrity_manifest (test_backup_baseline.BackupBaselineTests.test_backup_has_no_generated_integrity_manifest) ... ok
2026-12-16T09:42:44.6596790Z test_basic_session_bytes_are_copied (test_backup_baseline.BackupBaselineTests.test_basic_session_bytes_are_copied) ... ok
2026-12-16T09:42:44.6762060Z test_copy_failure_leaves_partial_backup_directory (test_backup_baseline.BackupBaselineTests.test_copy_failure_leaves_partial_backup_directory) ... ok
2026-12-16T09:42:44.7200560Z test_excluded_workspace_directories_not_backed_up (test_backup_baseline.BackupBaselineTests.test_excluded_workspace_directories_not_backed_up) ... ok
2026-12-16T09:42:44.7713450Z test_memory_extensions_and_worktree_metadata_omitted (test_backup_baseline.BackupBaselineTests.test_memory_extensions_and_worktree_metadata_omitted) ... ok
2026-12-16T09:42:44.8150110Z test_retention_does_not_validate_older_backup_before_pruning (test_backup_baseline.BackupBaselineTests.test_retention_does_not_validate_older_backup_before_pruning) ... ok
2026-12-16T09:42:44.8440280Z test_symlink_target_outside_backup_is_not_archived (test_backup_baseline.BackupBaselineTests.test_symlink_target_outside_backup_is_not_archived) ... ok
2026-12-16T09:42:44.8772300Z test_writer_interruption_preserves_destination_but_leaves_temp (test_backup_baseline.BackupBaselineTests.test_writer_interruption_preserves_destination_but_leaves_temp) ... ok
2026-12-16T09:42:44.9097970Z test_conflicting_record_is_silently_discarded (test_baseline.BaselineTests.test_conflicting_record_is_silently_discarded) ... ok
2026-12-16T09:42:44.9464700Z test_directory_symlink_allows_write_outside_destination (test_baseline.BaselineTests.test_directory_symlink_allows_write_outside_destination) ... ok
2026-12-16T09:42:44.9831770Z test_interruption_leaves_destination_missing (test_baseline.BaselineTests.test_interruption_leaves_destination_missing) ... ok
2026-12-16T09:42:45.0281450Z test_malformed_source_becomes_active_destination (test_baseline.BaselineTests.test_malformed_source_becomes_active_destination) ... ok
2026-12-16T09:42:45.0291070Z test_conflict_never_returns_replacement (test_json_plan.JsonPlanTests.test_conflict_never_returns_replacement) ... ok
2026-12-16T09:42:45.0300870Z test_disjoint_records_preserved_in_destination_order (test_json_plan.JsonPlanTests.test_disjoint_records_preserved_in_destination_order) ... ok
2026-12-16T09:42:45.0310540Z test_duplicate_ids_within_one_document (test_json_plan.JsonPlanTests.test_duplicate_ids_within_one_document) ... ok
2026-12-16T09:42:45.0318890Z test_duplicate_nested_keys (test_json_plan.JsonPlanTests.test_duplicate_nested_keys) ... ok
2026-12-16T09:42:45.0328580Z test_identical_record_is_deduplicated (test_json_plan.JsonPlanTests.test_identical_record_is_deduplicated) ... ok
2026-12-16T09:42:45.0344990Z test_invalid_destination_reports_side (test_json_plan.JsonPlanTests.test_invalid_destination_reports_side) ... ok
2026-12-16T09:42:45.0355270Z test_invalid_utf8 (test_json_plan.JsonPlanTests.test_invalid_utf8) ... ok
2026-12-16T09:42:45.0364090Z test_malformed_source_reports_side (test_json_plan.JsonPlanTests.test_malformed_source_reports_side) ... ok
2026-12-16T09:42:45.0375480Z test_missing_or_invalid_identifier (test_json_plan.JsonPlanTests.test_missing_or_invalid_identifier) ... ok
2026-12-16T09:42:45.0386910Z test_nonfinite_numbers (test_json_plan.JsonPlanTests.test_nonfinite_numbers) ... ok
2026-12-16T09:42:45.0397540Z test_numeric_and_boolean_values_not_equivalent (test_json_plan.JsonPlanTests.test_numeric_and_boolean_values_not_equivalent) ... ok
2026-12-16T09:42:45.0409400Z test_precise_numeric_conflict (test_json_plan.JsonPlanTests.test_precise_numeric_conflict) ... ok
2026-12-16T09:42:45.0417510Z test_size_limit (test_json_plan.JsonPlanTests.test_size_limit) ... ok
2026-12-16T09:42:45.0425280Z test_unsupported_schema (test_json_plan.JsonPlanTests.test_unsupported_schema) ... ok
2026-12-16T09:42:45.0441570Z Ran 26 tests in 0.482s
2026-12-16T09:42:45.0447150Z OK
```

Next: continue synthetic non-auth integrity engineering; independently verify ARM64 and target macOS version before release. No live account operations or installation approved.
