# H02-A — private staging filesystem primitives

Date: 2026-12-16 UTC. Status: candidate / HOLD pending full CI and independent review.
Parent: `295dae3d2902d65068f8472e581507b666c827aa`.

## Motivation and scope

The H00 tests establish actual upstream directory-symlink traversal and interrupted-write defects. This slice introduces an independent POSIX staging-root API with no imports from or modifications to the application. See [filesystem safety contract](../FILESYSTEM_SAFETY.md). It does not repair the live CLI yet.

Changed code/test files and verified local Git blob identities:
- `integrity/safe_fs.py`: `55e2ad9a607f29cca50421f35caa1bd2007f41bd`.
- `tests/test_safe_fs.py`: `1f6039e224d25b5d68032b7cc1714e5b46128344`.

Direct full Git checkout from the local disposable Linux container failed with exit 128 (Could not resolve host: github.com). The two new files were authored and tested in an empty disposable lab, using Python 3.13.5, Linux 6.18.64 x86_64, overlayfs, synthetic temporary fixtures and isolated HOME/TMPDIR. No application process, account, credential or real data accessed. No network-enforced sandbox claim.

## RED

Command: `python3 -m unittest discover -s tests -p test_safe_fs.py -v`, with env -i, disposable HOME/TMPDIR, PYTHONDONTWRITEBYTECODE=1.
The tests were created first. The initial API skeleton was:

```python
class SafetyError(Exception):
    pass

class SafeRoot:
    def __init__(self, root):
        raise NotImplementedError('H02-A not implemented')
```

Exit 1; all 24 requirements errored at the deliberately unimplemented constructor. This is a new-interface RED, not a claim that 24 distinct defects existed in the upstream CLI. H00 provides separate upstream characterization evidence.
Original raw RED log SHA-256: `8970fb22bf1385b759542c88801373d430240624e9a6950b46b361da0639f1e9`. All test result lines and common traceback cause below; repeated absolute temporary paths and identical tracebacks omitted.

```text
test_bounded_read (test_safe_fs.SafeFilesystemTests.test_bounded_read) ... ERROR
test_case_alias_refused_even_on_case_sensitive_filesystem (test_safe_fs.SafeFilesystemTests.test_case_alias_refused_even_on_case_sensitive_filesystem) ... ERROR
test_closed_root_refuses_operations (test_safe_fs.SafeFilesystemTests.test_closed_root_refuses_operations) ... ERROR
test_create_new_private_file (test_safe_fs.SafeFilesystemTests.test_create_new_private_file) ... ERROR
test_dangling_symlink_rejected_for_read_and_create (test_safe_fs.SafeFilesystemTests.test_dangling_symlink_rejected_for_read_and_create) ... ERROR
test_directory_fsync_failure_is_not_reported_as_rollback (test_safe_fs.SafeFilesystemTests.test_directory_fsync_failure_is_not_reported_as_rollback) ... ERROR
test_directory_symlink_cannot_redirect_reads_or_writes (test_safe_fs.SafeFilesystemTests.test_directory_symlink_cannot_redirect_reads_or_writes) ... ERROR
test_fifo_and_directory_are_not_read_as_files (test_safe_fs.SafeFilesystemTests.test_fifo_and_directory_are_not_read_as_files) ... ERROR
test_file_symlink_swap_before_open_rejected (test_safe_fs.SafeFilesystemTests.test_file_symlink_swap_before_open_rejected) ... ERROR
test_fsync_failure_before_publication_preserves_destination (test_safe_fs.SafeFilesystemTests.test_fsync_failure_before_publication_preserves_destination) ... ERROR
test_hardlink_rejected (test_safe_fs.SafeFilesystemTests.test_hardlink_rejected) ... ERROR
test_missing_paths_fail_without_creating_parents (test_safe_fs.SafeFilesystemTests.test_missing_paths_fail_without_creating_parents) ... ERROR
test_no_overwrite (test_safe_fs.SafeFilesystemTests.test_no_overwrite) ... ERROR
test_publication_race_never_overwrites_existing_file (test_safe_fs.SafeFilesystemTests.test_publication_race_never_overwrites_existing_file) ... ERROR
test_read_nested_regular_file (test_safe_fs.SafeFilesystemTests.test_read_nested_regular_file) ... ERROR
test_read_rejects_file_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_file_symlink) ... ERROR
test_read_rejects_internal_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_internal_symlink) ... ERROR
test_reject_absolute_traversal_and_ambiguous_paths (test_safe_fs.SafeFilesystemTests.test_reject_absolute_traversal_and_ambiguous_paths) ... ERROR
test_root_ancestor_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_ancestor_symlink_rejected) ... ERROR
test_root_must_be_private (test_safe_fs.SafeFilesystemTests.test_root_must_be_private) ... ERROR
test_root_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_symlink_rejected) ... ERROR
test_second_writer_refused_and_lock_released (test_safe_fs.SafeFilesystemTests.test_second_writer_refused_and_lock_released) ... ERROR
test_symlink_swap_before_directory_open_rejected (test_safe_fs.SafeFilesystemTests.test_symlink_swap_before_directory_open_rejected) ... ERROR
test_unicode_alias_refused (test_safe_fs.SafeFilesystemTests.test_unicode_alias_refused) ... ERROR

NotImplementedError: H02-A not implemented
Ran 24 tests in 0.016s

FAILED (errors=24)
```

## GREEN

Same command and unchanged tests after implementing the independent staging primitive. Exit 0; 24 passed, 0 failed, 0 skipped. Original raw GREEN log SHA-256: `0d05da27c867d2335c198e60d016b05f353e3c4aa734425280bd805d64cb28ee`.

```text
test_bounded_read (test_safe_fs.SafeFilesystemTests.test_bounded_read) ... ok
test_case_alias_refused_even_on_case_sensitive_filesystem (test_safe_fs.SafeFilesystemTests.test_case_alias_refused_even_on_case_sensitive_filesystem) ... ok
test_closed_root_refuses_operations (test_safe_fs.SafeFilesystemTests.test_closed_root_refuses_operations) ... ok
test_create_new_private_file (test_safe_fs.SafeFilesystemTests.test_create_new_private_file) ... ok
test_dangling_symlink_rejected_for_read_and_create (test_safe_fs.SafeFilesystemTests.test_dangling_symlink_rejected_for_read_and_create) ... ok
test_directory_fsync_failure_is_not_reported_as_rollback (test_safe_fs.SafeFilesystemTests.test_directory_fsync_failure_is_not_reported_as_rollback) ... ok
test_directory_symlink_cannot_redirect_reads_or_writes (test_safe_fs.SafeFilesystemTests.test_directory_symlink_cannot_redirect_reads_or_writes) ... ok
test_fifo_and_directory_are_not_read_as_files (test_safe_fs.SafeFilesystemTests.test_fifo_and_directory_are_not_read_as_files) ... ok
test_file_symlink_swap_before_open_rejected (test_safe_fs.SafeFilesystemTests.test_file_symlink_swap_before_open_rejected) ... ok
test_fsync_failure_before_publication_preserves_destination (test_safe_fs.SafeFilesystemTests.test_fsync_failure_before_publication_preserves_destination) ... ok
test_hardlink_rejected (test_safe_fs.SafeFilesystemTests.test_hardlink_rejected) ... ok
test_missing_paths_fail_without_creating_parents (test_safe_fs.SafeFilesystemTests.test_missing_paths_fail_without_creating_parents) ... ok
test_no_overwrite (test_safe_fs.SafeFilesystemTests.test_no_overwrite) ... ok
test_publication_race_never_overwrites_existing_file (test_safe_fs.SafeFilesystemTests.test_publication_race_never_overwrites_existing_file) ... ok
test_read_nested_regular_file (test_safe_fs.SafeFilesystemTests.test_read_nested_regular_file) ... ok
test_read_rejects_file_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_file_symlink) ... ok
test_read_rejects_internal_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_internal_symlink) ... ok
test_reject_absolute_traversal_and_ambiguous_paths (test_safe_fs.SafeFilesystemTests.test_reject_absolute_traversal_and_ambiguous_paths) ... ok
test_root_ancestor_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_ancestor_symlink_rejected) ... ok
test_root_must_be_private (test_safe_fs.SafeFilesystemTests.test_root_must_be_private) ... ok
test_root_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_symlink_rejected) ... ok
test_second_writer_refused_and_lock_released (test_safe_fs.SafeFilesystemTests.test_second_writer_refused_and_lock_released) ... ok
test_symlink_swap_before_directory_open_rejected (test_safe_fs.SafeFilesystemTests.test_symlink_swap_before_directory_open_rejected) ... ok
test_unicode_alias_refused (test_safe_fs.SafeFilesystemTests.test_unicode_alias_refused) ... ok

Ran 24 tests in 0.023s

OK
```

## Regression and acceptance

Full repository CI on Linux and macOS Intel/APFS is required at the published SHA (expected 50 tests per runner, including 26 unchanged characterization/planner tests). Pending execution; no fresh full-suite claim. Require actual logs, test counts and exit result. ARM64, exact target OS version, independent review, cross-process locking, ACL/xattr preservation and crash/recovery remain open. No production install, account switching, or release authorized.

## Rollback and handoff

Unintegrated module and tests may be reverted by a normal reviewed commit; original CLI and main unchanged. Preserve evidence. Next: verify full CI and address any failures, then close remaining H02 requirements before H03 journal and verified backup integration.

## Full-repository CI — verified result

- Date: 2026-12-16 UTC. Tested SHA: [2005bca9685d6dc3b1e3e67b136edae953828bff](https://github.com/DXBMARK/claude-switch/commit/2005bca9685d6dc3b1e3e67b136edae953828bff).
- Run: [49774171051](https://github.com/DXBMARK/claude-switch/actions/runs/49774171051), completed/success; both jobs and all their steps succeeded. GitHub API metadata and job logs verified.
- Linux x86_64: Python 3.14.4; 50/50 passed, 0.120s.
- macOS 15.8.3 Intel x86_64: Python 3.14.7; APFS fixture filesystem confirmed; 50/50 passed, 0.570s.
- 100 successful executions across 50 distinct tests: 24 new H02-A requirements and 26 unchanged baseline characterization/JSON planning tests per runner. Zero failed or skipped, exit 0. Original upstream CLI blob and unchanged workflow fingerprint confirmed against the remote tree. New code/test blobs match the locally tested copies.
- Workflow and app remained unchanged. Tests run with isolated HOME/TMPDIR and synthetic data; no Claude runtime, credentials, real workspace, application installation, account or cloud operation exercised.

### Full sanitized unittest result lines

#### characterize (ubuntu-latest)

[Job 153340288845](https://github.com/DXBMARK/claude-switch/actions/runs/49774171051/job/153340288845)

```text
2026-12-16T10:22:46.9158135Z Python 3.14.4
2026-12-16T10:22:47.0187239Z test_backup_has_no_generated_integrity_manifest (test_backup_baseline.BackupBaselineTests.test_backup_has_no_generated_integrity_manifest) ... ok
2026-12-16T10:22:47.0273423Z test_basic_session_bytes_are_copied (test_backup_baseline.BackupBaselineTests.test_basic_session_bytes_are_copied) ... ok
2026-12-16T10:22:47.0356920Z test_copy_failure_leaves_partial_backup_directory (test_backup_baseline.BackupBaselineTests.test_copy_failure_leaves_partial_backup_directory) ... ok
2026-12-16T10:22:47.0438007Z test_excluded_workspace_directories_not_backed_up (test_backup_baseline.BackupBaselineTests.test_excluded_workspace_directories_not_backed_up) ... ok
2026-12-16T10:22:47.0517990Z test_memory_extensions_and_worktree_metadata_omitted (test_backup_baseline.BackupBaselineTests.test_memory_extensions_and_worktree_metadata_omitted) ... ok
2026-12-16T10:22:47.0600108Z test_retention_does_not_validate_older_backup_before_pruning (test_backup_baseline.BackupBaselineTests.test_retention_does_not_validate_older_backup_before_pruning) ... ok
2026-12-16T10:22:47.0689315Z test_symlink_target_outside_backup_is_not_archived (test_backup_baseline.BackupBaselineTests.test_symlink_target_outside_backup_is_not_archived) ... ok
2026-12-16T10:22:47.0769926Z test_writer_interruption_preserves_destination_but_leaves_temp (test_backup_baseline.BackupBaselineTests.test_writer_interruption_preserves_destination_but_leaves_temp) ... ok
2026-12-16T10:22:47.0858560Z test_conflicting_record_is_silently_discarded (test_baseline.BaselineTests.test_conflicting_record_is_silently_discarded) ... ok
2026-12-16T10:22:47.0943873Z test_directory_symlink_allows_write_outside_destination (test_baseline.BaselineTests.test_directory_symlink_allows_write_outside_destination) ... ok
2026-12-16T10:22:47.1029515Z test_interruption_leaves_destination_missing (test_baseline.BaselineTests.test_interruption_leaves_destination_missing) ... ok
2026-12-16T10:22:47.1109375Z test_malformed_source_becomes_active_destination (test_baseline.BaselineTests.test_malformed_source_becomes_active_destination) ... ok
2026-12-16T10:22:47.1111873Z test_conflict_never_returns_replacement (test_json_plan.JsonPlanTests.test_conflict_never_returns_replacement) ... ok
2026-12-16T10:22:47.1114302Z test_disjoint_records_preserved_in_destination_order (test_json_plan.JsonPlanTests.test_disjoint_records_preserved_in_destination_order) ... ok
2026-12-16T10:22:47.1117042Z test_duplicate_ids_within_one_document (test_json_plan.JsonPlanTests.test_duplicate_ids_within_one_document) ... ok
2026-12-16T10:22:47.1118751Z test_duplicate_nested_keys (test_json_plan.JsonPlanTests.test_duplicate_nested_keys) ... ok
2026-12-16T10:22:47.1120384Z test_identical_record_is_deduplicated (test_json_plan.JsonPlanTests.test_identical_record_is_deduplicated) ... ok
2026-12-16T10:22:47.1122478Z test_invalid_destination_reports_side (test_json_plan.JsonPlanTests.test_invalid_destination_reports_side) ... ok
2026-12-16T10:22:47.1123953Z test_invalid_utf8 (test_json_plan.JsonPlanTests.test_invalid_utf8) ... ok
2026-12-16T10:22:47.1125569Z test_malformed_source_reports_side (test_json_plan.JsonPlanTests.test_malformed_source_reports_side) ... ok
2026-12-16T10:22:47.1127509Z test_missing_or_invalid_identifier (test_json_plan.JsonPlanTests.test_missing_or_invalid_identifier) ... ok
2026-12-16T10:22:47.1129186Z test_nonfinite_numbers (test_json_plan.JsonPlanTests.test_nonfinite_numbers) ... ok
2026-12-16T10:22:47.1130885Z test_numeric_and_boolean_values_not_equivalent (test_json_plan.JsonPlanTests.test_numeric_and_boolean_values_not_equivalent) ... ok
2026-12-16T10:22:47.1132567Z test_precise_numeric_conflict (test_json_plan.JsonPlanTests.test_precise_numeric_conflict) ... ok
2026-12-16T10:22:47.1133943Z test_size_limit (test_json_plan.JsonPlanTests.test_size_limit) ... ok
2026-12-16T10:22:47.1135289Z test_unsupported_schema (test_json_plan.JsonPlanTests.test_unsupported_schema) ... ok
2026-12-16T10:22:47.1136651Z test_bounded_read (test_safe_fs.SafeFilesystemTests.test_bounded_read) ... ok
2026-12-16T10:22:47.1138813Z test_case_alias_refused_even_on_case_sensitive_filesystem (test_safe_fs.SafeFilesystemTests.test_case_alias_refused_even_on_case_sensitive_filesystem) ... ok
2026-12-16T10:22:47.1140976Z test_closed_root_refuses_operations (test_safe_fs.SafeFilesystemTests.test_closed_root_refuses_operations) ... ok
2026-12-16T10:22:47.1164500Z test_create_new_private_file (test_safe_fs.SafeFilesystemTests.test_create_new_private_file) ... ok
2026-12-16T10:22:47.1168982Z test_dangling_symlink_rejected_for_read_and_create (test_safe_fs.SafeFilesystemTests.test_dangling_symlink_rejected_for_read_and_create) ... ok
2026-12-16T10:22:47.1183323Z test_directory_fsync_failure_is_not_reported_as_rollback (test_safe_fs.SafeFilesystemTests.test_directory_fsync_failure_is_not_reported_as_rollback) ... ok
2026-12-16T10:22:47.1188209Z test_directory_symlink_cannot_redirect_reads_or_writes (test_safe_fs.SafeFilesystemTests.test_directory_symlink_cannot_redirect_reads_or_writes) ... ok
2026-12-16T10:22:47.1192573Z test_fifo_and_directory_are_not_read_as_files (test_safe_fs.SafeFilesystemTests.test_fifo_and_directory_are_not_read_as_files) ... ok
2026-12-16T10:22:47.1199564Z test_file_symlink_swap_before_open_rejected (test_safe_fs.SafeFilesystemTests.test_file_symlink_swap_before_open_rejected) ... ok
2026-12-16T10:22:47.1205430Z test_fsync_failure_before_publication_preserves_destination (test_safe_fs.SafeFilesystemTests.test_fsync_failure_before_publication_preserves_destination) ... ok
2026-12-16T10:22:47.1208957Z test_hardlink_rejected (test_safe_fs.SafeFilesystemTests.test_hardlink_rejected) ... ok
2026-12-16T10:22:47.1212717Z test_missing_paths_fail_without_creating_parents (test_safe_fs.SafeFilesystemTests.test_missing_paths_fail_without_creating_parents) ... ok
2026-12-16T10:22:47.1216175Z test_no_overwrite (test_safe_fs.SafeFilesystemTests.test_no_overwrite) ... ok
2026-12-16T10:22:47.1228529Z test_publication_race_never_overwrites_existing_file (test_safe_fs.SafeFilesystemTests.test_publication_race_never_overwrites_existing_file) ... ok
2026-12-16T10:22:47.1233034Z test_read_nested_regular_file (test_safe_fs.SafeFilesystemTests.test_read_nested_regular_file) ... ok
2026-12-16T10:22:47.1236974Z test_read_rejects_file_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_file_symlink) ... ok
2026-12-16T10:22:47.1240902Z test_read_rejects_internal_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_internal_symlink) ... ok
2026-12-16T10:22:47.1245770Z test_reject_absolute_traversal_and_ambiguous_paths (test_safe_fs.SafeFilesystemTests.test_reject_absolute_traversal_and_ambiguous_paths) ... ok
2026-12-16T10:22:47.1249054Z test_root_ancestor_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_ancestor_symlink_rejected) ... ok
2026-12-16T10:22:47.1251987Z test_root_must_be_private (test_safe_fs.SafeFilesystemTests.test_root_must_be_private) ... ok
2026-12-16T10:22:47.1255471Z test_root_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_symlink_rejected) ... ok
2026-12-16T10:22:47.1267526Z test_second_writer_refused_and_lock_released (test_safe_fs.SafeFilesystemTests.test_second_writer_refused_and_lock_released) ... ok
2026-12-16T10:22:47.1274565Z test_symlink_swap_before_directory_open_rejected (test_safe_fs.SafeFilesystemTests.test_symlink_swap_before_directory_open_rejected) ... ok
2026-12-16T10:22:47.1279443Z test_unicode_alias_refused (test_safe_fs.SafeFilesystemTests.test_unicode_alias_refused) ... ok
2026-12-16T10:22:47.1281525Z Ran 50 tests in 0.120s
2026-12-16T10:22:47.1282088Z OK
```

#### characterize (macos-15-intel)

[Job 153340289378](https://github.com/DXBMARK/claude-switch/actions/runs/49774171051/job/153340289378)

```text
2026-12-16T10:22:48.6205790Z Python 3.14.7
2026-12-16T10:22:48.6443410Z ProductVersion:		15.8.3
2026-12-16T10:22:48.7812830Z    File System Personality:   APFS
2026-12-16T10:22:48.7814970Z    Type (Bundle):             apfs
2026-12-16T10:22:49.2624660Z test_backup_has_no_generated_integrity_manifest (test_backup_baseline.BackupBaselineTests.test_backup_has_no_generated_integrity_manifest) ... ok
2026-12-16T10:22:49.2884550Z test_basic_session_bytes_are_copied (test_backup_baseline.BackupBaselineTests.test_basic_session_bytes_are_copied) ... ok
2026-12-16T10:22:49.3133980Z test_copy_failure_leaves_partial_backup_directory (test_backup_baseline.BackupBaselineTests.test_copy_failure_leaves_partial_backup_directory) ... ok
2026-12-16T10:22:49.3419660Z test_excluded_workspace_directories_not_backed_up (test_backup_baseline.BackupBaselineTests.test_excluded_workspace_directories_not_backed_up) ... ok
2026-12-16T10:22:49.3692190Z test_memory_extensions_and_worktree_metadata_omitted (test_backup_baseline.BackupBaselineTests.test_memory_extensions_and_worktree_metadata_omitted) ... ok
2026-12-16T10:22:49.4090160Z test_retention_does_not_validate_older_backup_before_pruning (test_backup_baseline.BackupBaselineTests.test_retention_does_not_validate_older_backup_before_pruning) ... ok
2026-12-16T10:22:49.6550060Z test_symlink_target_outside_backup_is_not_archived (test_backup_baseline.BackupBaselineTests.test_symlink_target_outside_backup_is_not_archived) ... ok
2026-12-16T10:22:49.6560720Z test_writer_interruption_preserves_destination_but_leaves_temp (test_backup_baseline.BackupBaselineTests.test_writer_interruption_preserves_destination_but_leaves_temp) ... ok
2026-12-16T10:22:49.6778510Z test_conflicting_record_is_silently_discarded (test_baseline.BaselineTests.test_conflicting_record_is_silently_discarded) ... ok
2026-12-16T10:22:49.7042820Z test_directory_symlink_allows_write_outside_destination (test_baseline.BaselineTests.test_directory_symlink_allows_write_outside_destination) ... ok
2026-12-16T10:22:49.7300320Z test_interruption_leaves_destination_missing (test_baseline.BaselineTests.test_interruption_leaves_destination_missing) ... ok
2026-12-16T10:22:49.7536490Z test_malformed_source_becomes_active_destination (test_baseline.BaselineTests.test_malformed_source_becomes_active_destination) ... ok
2026-12-16T10:22:49.7558190Z test_conflict_never_returns_replacement (test_json_plan.JsonPlanTests.test_conflict_never_returns_replacement) ... ok
2026-12-16T10:22:49.7568030Z test_disjoint_records_preserved_in_destination_order (test_json_plan.JsonPlanTests.test_disjoint_records_preserved_in_destination_order) ... ok
2026-12-16T10:22:49.7576220Z test_duplicate_ids_within_one_document (test_json_plan.JsonPlanTests.test_duplicate_ids_within_one_document) ... ok
2026-12-16T10:22:49.7581750Z test_duplicate_nested_keys (test_json_plan.JsonPlanTests.test_duplicate_nested_keys) ... ok
2026-12-16T10:22:49.7589410Z test_identical_record_is_deduplicated (test_json_plan.JsonPlanTests.test_identical_record_is_deduplicated) ... ok
2026-12-16T10:22:49.7595820Z test_invalid_destination_reports_side (test_json_plan.JsonPlanTests.test_invalid_destination_reports_side) ... ok
2026-12-16T10:22:49.7601920Z test_invalid_utf8 (test_json_plan.JsonPlanTests.test_invalid_utf8) ... ok
2026-12-16T10:22:49.7606810Z test_malformed_source_reports_side (test_json_plan.JsonPlanTests.test_malformed_source_reports_side) ... ok
2026-12-16T10:22:49.7613390Z test_missing_or_invalid_identifier (test_json_plan.JsonPlanTests.test_missing_or_invalid_identifier) ... ok
2026-12-16T10:22:49.7618480Z test_nonfinite_numbers (test_json_plan.JsonPlanTests.test_nonfinite_numbers) ... ok
2026-12-16T10:22:49.7624220Z test_numeric_and_boolean_values_not_equivalent (test_json_plan.JsonPlanTests.test_numeric_and_boolean_values_not_equivalent) ... ok
2026-12-16T10:22:49.7630510Z test_precise_numeric_conflict (test_json_plan.JsonPlanTests.test_precise_numeric_conflict) ... ok
2026-12-16T10:22:49.7634990Z test_size_limit (test_json_plan.JsonPlanTests.test_size_limit) ... ok
2026-12-16T10:22:49.7638970Z test_unsupported_schema (test_json_plan.JsonPlanTests.test_unsupported_schema) ... ok
2026-12-16T10:22:49.7643240Z test_bounded_read (test_safe_fs.SafeFilesystemTests.test_bounded_read) ... ok
2026-12-16T10:22:49.7649460Z test_case_alias_refused_even_on_case_sensitive_filesystem (test_safe_fs.SafeFilesystemTests.test_case_alias_refused_even_on_case_sensitive_filesystem) ... ok
2026-12-16T10:22:49.7656970Z test_closed_root_refuses_operations (test_safe_fs.SafeFilesystemTests.test_closed_root_refuses_operations) ... ok
2026-12-16T10:22:49.7663350Z test_create_new_private_file (test_safe_fs.SafeFilesystemTests.test_create_new_private_file) ... ok
2026-12-16T10:22:49.7669660Z test_dangling_symlink_rejected_for_read_and_create (test_safe_fs.SafeFilesystemTests.test_dangling_symlink_rejected_for_read_and_create) ... ok
2026-12-16T10:22:49.7687500Z test_directory_fsync_failure_is_not_reported_as_rollback (test_safe_fs.SafeFilesystemTests.test_directory_fsync_failure_is_not_reported_as_rollback) ... ok
2026-12-16T10:22:49.7701880Z test_directory_symlink_cannot_redirect_reads_or_writes (test_safe_fs.SafeFilesystemTests.test_directory_symlink_cannot_redirect_reads_or_writes) ... ok
2026-12-16T10:22:49.7716780Z test_fifo_and_directory_are_not_read_as_files (test_safe_fs.SafeFilesystemTests.test_fifo_and_directory_are_not_read_as_files) ... ok
2026-12-16T10:22:49.7739670Z test_file_symlink_swap_before_open_rejected (test_safe_fs.SafeFilesystemTests.test_file_symlink_swap_before_open_rejected) ... ok
2026-12-16T10:22:49.7760550Z test_fsync_failure_before_publication_preserves_destination (test_safe_fs.SafeFilesystemTests.test_fsync_failure_before_publication_preserves_destination) ... ok
2026-12-16T10:22:49.7777370Z test_hardlink_rejected (test_safe_fs.SafeFilesystemTests.test_hardlink_rejected) ... ok
2026-12-16T10:22:49.7791210Z test_missing_paths_fail_without_creating_parents (test_safe_fs.SafeFilesystemTests.test_missing_paths_fail_without_creating_parents) ... ok
2026-12-16T10:22:49.7808150Z test_no_overwrite (test_safe_fs.SafeFilesystemTests.test_no_overwrite) ... ok
2026-12-16T10:22:49.7840580Z test_publication_race_never_overwrites_existing_file (test_safe_fs.SafeFilesystemTests.test_publication_race_never_overwrites_existing_file) ... ok
2026-12-16T10:22:49.7861400Z test_read_nested_regular_file (test_safe_fs.SafeFilesystemTests.test_read_nested_regular_file) ... ok
2026-12-16T10:22:49.7876010Z test_read_rejects_file_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_file_symlink) ... ok
2026-12-16T10:22:49.7893170Z test_read_rejects_internal_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_internal_symlink) ... ok
2026-12-16T10:22:49.7911480Z test_reject_absolute_traversal_and_ambiguous_paths (test_safe_fs.SafeFilesystemTests.test_reject_absolute_traversal_and_ambiguous_paths) ... ok
2026-12-16T10:22:49.7927870Z test_root_ancestor_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_ancestor_symlink_rejected) ... ok
2026-12-16T10:22:49.7940320Z test_root_must_be_private (test_safe_fs.SafeFilesystemTests.test_root_must_be_private) ... ok
2026-12-16T10:22:49.7956110Z test_root_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_symlink_rejected) ... ok
2026-12-16T10:22:49.7981840Z test_second_writer_refused_and_lock_released (test_safe_fs.SafeFilesystemTests.test_second_writer_refused_and_lock_released) ... ok
2026-12-16T10:22:49.8010230Z test_symlink_swap_before_directory_open_rejected (test_safe_fs.SafeFilesystemTests.test_symlink_swap_before_directory_open_rejected) ... ok
2026-12-16T10:22:49.8050540Z test_unicode_alias_refused (test_safe_fs.SafeFilesystemTests.test_unicode_alias_refused) ... ok
2026-12-16T10:22:49.8057130Z Ran 50 tests in 0.570s
2026-12-16T10:22:49.8058780Z OK
```

## Gate after CI

H02-A implementation and cross-platform synthetic tests: PASS. Review/acceptance: HOLD pending independent review and remaining H02 requirements. ARM64 and the owner's macOS target version not tested. No claim of secure live-workspace mutation, verified backup/restore, journal durability, integration, or supported account continuity. H03 remains unimplemented. The existing Node 20 checkout deprecation warning is a CI maintenance issue, not an application test failure; no dependency upgrade bundled in this slice.
