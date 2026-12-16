# H02-B — metadata inventory and cross-process safety

Date: 2026-12-16 UTC. Candidate / HOLD pending full CI and independent review.
Parent: `64bab3b26ba7c4d19a283dc541545bc90ae88ad8`.

## Scope and design

Continue H02 from the verified H02-A handoff. The existing lock worked across processes, but safe metadata inventory was absent and kernel permission errors were collapsed into IO_ERROR. Add an all-or-error, descriptor-relative, no-follow inventory; retain literal symlink targets without resolving or accessing them; group hardlinks by device/inode; mark special files and staging-name hints; report explicit permission denial. Inventory is not a backup, live-workspace adapter or proof of a coherent snapshot against uncooperative writers.

- Updated `integrity/safe_fs.py`, tested Git blob `6644a7b0c6329923ee318ec645a8e6c3010f28cb`.
- Added `tests/test_safe_fs_inventory.py`, tested Git blob `e1de798cac22a54295da7070b1b9c90b1c54fc3c`.
- Existing H02-A tests unchanged at `1f6039e224d25b5d68032b7cc1714e5b46128344`.
- Original application, CLI, workflow and main unchanged.

Remote dev and main verified through GitHub API; direct local full checkout was blocked by DNS (git ls-remote exit 128). A new disposable local Linux lab used the H02-A source/test blobs verified against the remote hashes, with newly created synthetic fixture roots. Python 3.13.5, Linux 6.18.64 x86_64. No real project/account data, app process, or credentials used. Isolated HOME/TMPDIR and environment; no claim of OS-enforced network sandbox.

## RED / characterization of existing locks

Command: `env -i PATH="$PATH" HOME="$fixture_home" TMPDIR="$fixture_tmp" PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_safe_fs_inventory.py -v`.

Run against original H02-A code. Exit 1: 18 tests, 3 passed (existing independent-process lock, normal exit, SIGKILL behavior), 2 failed (permission status), 13 errors (missing inventory API). The SIGKILL-before-publish case reached its missing inventory assertion after checking the original bytes and absent destination. This is a mixed characterization/new-interface RED, not 15 distinct upstream bugs. Raw local log SHA-256 `3f6baff877bb09bff3f3d90961c3421d15c45f5f0baeb827b661fc9adc025232`; complete result lines and repeated error causes:

```text
test_create_permission_denied_does_not_publish (test_safe_fs_inventory.InventoryTests.test_create_permission_denied_does_not_publish) ... FAIL
test_inventory_bounds_and_closed_root (test_safe_fs_inventory.InventoryTests.test_inventory_bounds_and_closed_root) ... ERROR
test_inventory_denied_directory_does_not_return_partial_inventory (test_safe_fs_inventory.InventoryTests.test_inventory_denied_directory_does_not_return_partial_inventory) ... ERROR
test_inventory_detects_directory_swap_before_open (test_safe_fs_inventory.InventoryTests.test_inventory_detects_directory_swap_before_open) ... ERROR
test_inventory_detects_new_directory_entry (test_safe_fs_inventory.InventoryTests.test_inventory_detects_new_directory_entry) ... ERROR
test_inventory_detects_symlink_replacement_during_readlink (test_safe_fs_inventory.InventoryTests.test_inventory_detects_symlink_replacement_during_readlink) ... ERROR
test_inventory_deterministic_order (test_safe_fs_inventory.InventoryTests.test_inventory_deterministic_order) ... ERROR
test_inventory_hardlink_identity_and_special_file_without_opening (test_safe_fs_inventory.InventoryTests.test_inventory_hardlink_identity_and_special_file_without_opening) ... ERROR
test_inventory_records_nested_files_and_metadata (test_safe_fs_inventory.InventoryTests.test_inventory_records_nested_files_and_metadata) ... ERROR
test_inventory_refuses_ambiguous_names (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_ambiguous_names) ... ERROR
test_inventory_refuses_unsupported_name (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_unsupported_name) ... ERROR
test_inventory_symlinks_preserves_literal_targets_without_following (test_safe_fs_inventory.InventoryTests.test_inventory_symlinks_preserves_literal_targets_without_following) ... ERROR
test_lock_excludes_independent_process (test_safe_fs_inventory.InventoryTests.test_lock_excludes_independent_process) ... ok
test_lock_released_after_normal_process_exit (test_safe_fs_inventory.InventoryTests.test_lock_released_after_normal_process_exit) ... ok
test_lock_released_after_process_sigkill (test_safe_fs_inventory.InventoryTests.test_lock_released_after_process_sigkill) ... ok
test_read_permission_denied_is_explicit (test_safe_fs_inventory.InventoryTests.test_read_permission_denied_is_explicit) ... FAIL
test_sigkill_before_publish_preserves_original_and_exposes_staging (test_safe_fs_inventory.InventoryTests.test_sigkill_before_publish_preserves_original_and_exposes_staging) ... ERROR
test_staging_name_hint_does_not_delete_or_certify_origin (test_safe_fs_inventory.InventoryTests.test_staging_name_hint_does_not_delete_or_certify_origin) ... ERROR

AttributeError: 'SafeRoot' object has no attribute 'inventory'
AssertionError: 'IO_ERROR' != 'PERMISSION_DENIED'
Ran 18 tests in 2.387s
FAILED (failures=2, errors=13)
```

## GREEN / focused regression

Same isolated environment; `python3 -m unittest discover -s tests -v` in the partial local lab containing both filesystem test modules. Captured unittest exit 0; 42/42 (24 previous + 18 new), no failures or skips. Raw log SHA-256 `2a13907fbc478f55357a40a5b6f146bf4ab76984c12498b094c8daef32050b77`. The outer tool wrapper reported a nonzero status after printing the captured test result and hashes; the recorded unittest result and log explicitly indicate OK. Full remote-tree CI is required independently.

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
test_create_permission_denied_does_not_publish (test_safe_fs_inventory.InventoryTests.test_create_permission_denied_does_not_publish) ... ok
test_inventory_bounds_and_closed_root (test_safe_fs_inventory.InventoryTests.test_inventory_bounds_and_closed_root) ... ok
test_inventory_denied_directory_does_not_return_partial_inventory (test_safe_fs_inventory.InventoryTests.test_inventory_denied_directory_does_not_return_partial_inventory) ... ok
test_inventory_detects_directory_swap_before_open (test_safe_fs_inventory.InventoryTests.test_inventory_detects_directory_swap_before_open) ... ok
test_inventory_detects_new_directory_entry (test_safe_fs_inventory.InventoryTests.test_inventory_detects_new_directory_entry) ... ok
test_inventory_detects_symlink_replacement_during_readlink (test_safe_fs_inventory.InventoryTests.test_inventory_detects_symlink_replacement_during_readlink) ... ok
test_inventory_deterministic_order (test_safe_fs_inventory.InventoryTests.test_inventory_deterministic_order) ... ok
test_inventory_hardlink_identity_and_special_file_without_opening (test_safe_fs_inventory.InventoryTests.test_inventory_hardlink_identity_and_special_file_without_opening) ... ok
test_inventory_records_nested_files_and_metadata (test_safe_fs_inventory.InventoryTests.test_inventory_records_nested_files_and_metadata) ... ok
test_inventory_refuses_ambiguous_names (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_ambiguous_names) ... ok
test_inventory_refuses_unsupported_name (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_unsupported_name) ... ok
test_inventory_symlinks_preserves_literal_targets_without_following (test_safe_fs_inventory.InventoryTests.test_inventory_symlinks_preserves_literal_targets_without_following) ... ok
test_lock_excludes_independent_process (test_safe_fs_inventory.InventoryTests.test_lock_excludes_independent_process) ... ok
test_lock_released_after_normal_process_exit (test_safe_fs_inventory.InventoryTests.test_lock_released_after_normal_process_exit) ... ok
test_lock_released_after_process_sigkill (test_safe_fs_inventory.InventoryTests.test_lock_released_after_process_sigkill) ... ok
test_read_permission_denied_is_explicit (test_safe_fs_inventory.InventoryTests.test_read_permission_denied_is_explicit) ... ok
test_sigkill_before_publish_preserves_original_and_exposes_staging (test_safe_fs_inventory.InventoryTests.test_sigkill_before_publish_preserves_original_and_exposes_staging) ... ok
test_staging_name_hint_does_not_delete_or_certify_origin (test_safe_fs_inventory.InventoryTests.test_staging_name_hint_does_not_delete_or_certify_origin) ... ok

Ran 42 tests in 2.408s

OK
```

## Actual kernel permissions (not mocked)

Separately ran a disposable copy of the exact tested module as unprivileged nobody using `runuser -u nobody -- env -i PATH="$PATH" HOME="$fixture_home" TMPDIR="$fixture_tmp" PYTHONDONTWRITEBYTECODE=1 python3 -`. Synthetic probe: create private root with file and directory; acquire SafeRoot; set file mode 000 and require read PERMISSION_DENIED; restore mode; set subdirectory mode 000 and require inventory PERMISSION_DENIED; restore mode; set root mode 0500 and require create PERMISSION_DENIED; restore mode; verify original bytes and absent new destination. Assert effective UID nonzero. Exit 0. Raw log SHA-256 `a8f95ace727aa2fc942ded5715e31639c41b585b059ca808f808f5a2e1bc42c7`.

```text
read: PASS (kernel EACCES)
inventory: PASS (kernel EACCES)
create: PASS (kernel EACCES)
original preserved and no new file: PASS
```

## Process termination finding

Real separate Python child holds flock until EOF or SIGKILL. Tests verify BUSY while held and reacquisition after exit. In a deterministic fault-injection test, the child writes and fsyncs a temporary file, pauses at the publication call, and is killed by SIGKILL. Original file stays intact; new destination absent; the staged file remains and is discoverable with its complete bytes. This intentionally demonstrates an unresolved recovery requirement, not automatic cleanup or a power-failure guarantee. No destructive action taken on a staging-name hint.

## Remaining review and release gates

Full repository Linux and macOS Intel/APFS CI expected 68 tests per platform (26 original + 24 H02-A + 18 H02-B). ARM64/exact target macOS version, independent review, source-schema compatibility, complete ACL/xattr/resource fork/flags/ownership/time restoration and crash recovery remain unverified. Case/normalization policy is conservative and not a complete APFS equivalence algorithm. Directory enumeration uses listdir before applying the entry count; limits are not a strict memory cap against adversarially huge directories. No claim of atomic tree snapshot or protection against hostile same-UID mutation, mount changes, ancestor rename after opening, or changes after inspection. Unsupported names/aliases/cross-device access fail closed. Keep H02 on HOLD. H03 and live application integration not started.

Rollback: normal reviewed revert; preserve evidence and original CLI. Next: verify full CI, review metadata and remaining safety contract before H03.

## Full-repository CI — verified result

- Tested SHA: [a013d106bd439a8b54b736a6c9f2cdc5baef32f1](https://github.com/DXBMARK/claude-switch/commit/a013d106bd439a8b54b736a6c9f2cdc5baef32f1). [Run 49775907079](https://github.com/DXBMARK/claude-switch/actions/runs/49775907079): completed/success; both jobs and all steps succeeded, verified through API and logs.
- Linux x86_64, Python 3.14.4: 68/68, 0.306s.
- macOS 15.8.3 Intel x86_64, Python 3.14.7: 68/68, 0.934s; APFS confirmed from fixture filesystem diagnostics.
- 136 successful executions of 68 distinct tests across both runners, 0 failed, 0 skipped. 18 new H02-B tests, 24 H02-A tests and 26 prior tests per runner. Unittest OK and successful job steps establish exit 0 for both full suites. Published source and test blob hashes match local tested files; CLI, workflow and prior filesystem test blob unchanged. No actual user data, account or Claude application exercised.

### Complete sanitized unittest result lines

#### characterize (ubuntu-latest)

[Job 153346334415](https://github.com/DXBMARK/claude-switch/actions/runs/49775907079/job/153346334415)

```text
2026-12-16T10:32:18.7412104Z Python 3.14.4
2026-12-16T10:32:18.8751027Z test_backup_has_no_generated_integrity_manifest (test_backup_baseline.BackupBaselineTests.test_backup_has_no_generated_integrity_manifest) ... ok
2026-12-16T10:32:18.8840460Z test_basic_session_bytes_are_copied (test_backup_baseline.BackupBaselineTests.test_basic_session_bytes_are_copied) ... ok
2026-12-16T10:32:18.8933789Z test_copy_failure_leaves_partial_backup_directory (test_backup_baseline.BackupBaselineTests.test_copy_failure_leaves_partial_backup_directory) ... ok
2026-12-16T10:32:18.9023933Z test_excluded_workspace_directories_not_backed_up (test_backup_baseline.BackupBaselineTests.test_excluded_workspace_directories_not_backed_up) ... ok
2026-12-16T10:32:18.9116957Z test_memory_extensions_and_worktree_metadata_omitted (test_backup_baseline.BackupBaselineTests.test_memory_extensions_and_worktree_metadata_omitted) ... ok
2026-12-16T10:32:18.9211434Z test_retention_does_not_validate_older_backup_before_pruning (test_backup_baseline.BackupBaselineTests.test_retention_does_not_validate_older_backup_before_pruning) ... ok
2026-12-16T10:32:18.9301714Z test_symlink_target_outside_backup_is_not_archived (test_backup_baseline.BackupBaselineTests.test_symlink_target_outside_backup_is_not_archived) ... ok
2026-12-16T10:32:18.9395378Z test_writer_interruption_preserves_destination_but_leaves_temp (test_backup_baseline.BackupBaselineTests.test_writer_interruption_preserves_destination_but_leaves_temp) ... ok
2026-12-16T10:32:18.9490595Z test_conflicting_record_is_silently_discarded (test_baseline.BaselineTests.test_conflicting_record_is_silently_discarded) ... ok
2026-12-16T10:32:18.9583797Z test_directory_symlink_allows_write_outside_destination (test_baseline.BaselineTests.test_directory_symlink_allows_write_outside_destination) ... ok
2026-12-16T10:32:18.9677362Z test_interruption_leaves_destination_missing (test_baseline.BaselineTests.test_interruption_leaves_destination_missing) ... ok
2026-12-16T10:32:18.9770809Z test_malformed_source_becomes_active_destination (test_baseline.BaselineTests.test_malformed_source_becomes_active_destination) ... ok
2026-12-16T10:32:18.9776300Z test_conflict_never_returns_replacement (test_json_plan.JsonPlanTests.test_conflict_never_returns_replacement) ... ok
2026-12-16T10:32:18.9781390Z test_disjoint_records_preserved_in_destination_order (test_json_plan.JsonPlanTests.test_disjoint_records_preserved_in_destination_order) ... ok
2026-12-16T10:32:18.9786643Z test_duplicate_ids_within_one_document (test_json_plan.JsonPlanTests.test_duplicate_ids_within_one_document) ... ok
2026-12-16T10:32:18.9790606Z test_duplicate_nested_keys (test_json_plan.JsonPlanTests.test_duplicate_nested_keys) ... ok
2026-12-16T10:32:18.9794816Z test_identical_record_is_deduplicated (test_json_plan.JsonPlanTests.test_identical_record_is_deduplicated) ... ok
2026-12-16T10:32:18.9799294Z test_invalid_destination_reports_side (test_json_plan.JsonPlanTests.test_invalid_destination_reports_side) ... ok
2026-12-16T10:32:18.9803007Z test_invalid_utf8 (test_json_plan.JsonPlanTests.test_invalid_utf8) ... ok
2026-12-16T10:32:18.9806554Z test_malformed_source_reports_side (test_json_plan.JsonPlanTests.test_malformed_source_reports_side) ... ok
2026-12-16T10:32:18.9810116Z test_missing_or_invalid_identifier (test_json_plan.JsonPlanTests.test_missing_or_invalid_identifier) ... ok
2026-12-16T10:32:18.9812903Z test_nonfinite_numbers (test_json_plan.JsonPlanTests.test_nonfinite_numbers) ... ok
2026-12-16T10:32:18.9816123Z test_numeric_and_boolean_values_not_equivalent (test_json_plan.JsonPlanTests.test_numeric_and_boolean_values_not_equivalent) ... ok
2026-12-16T10:32:18.9819387Z test_precise_numeric_conflict (test_json_plan.JsonPlanTests.test_precise_numeric_conflict) ... ok
2026-12-16T10:32:18.9821888Z test_size_limit (test_json_plan.JsonPlanTests.test_size_limit) ... ok
2026-12-16T10:32:18.9824334Z test_unsupported_schema (test_json_plan.JsonPlanTests.test_unsupported_schema) ... ok
2026-12-16T10:32:18.9826766Z test_bounded_read (test_safe_fs.SafeFilesystemTests.test_bounded_read) ... ok
2026-12-16T10:32:18.9830455Z test_case_alias_refused_even_on_case_sensitive_filesystem (test_safe_fs.SafeFilesystemTests.test_case_alias_refused_even_on_case_sensitive_filesystem) ... ok
2026-12-16T10:32:18.9834760Z test_closed_root_refuses_operations (test_safe_fs.SafeFilesystemTests.test_closed_root_refuses_operations) ... ok
2026-12-16T10:32:18.9837886Z test_create_new_private_file (test_safe_fs.SafeFilesystemTests.test_create_new_private_file) ... ok
2026-12-16T10:32:18.9841497Z test_dangling_symlink_rejected_for_read_and_create (test_safe_fs.SafeFilesystemTests.test_dangling_symlink_rejected_for_read_and_create) ... ok
2026-12-16T10:32:18.9851008Z test_directory_fsync_failure_is_not_reported_as_rollback (test_safe_fs.SafeFilesystemTests.test_directory_fsync_failure_is_not_reported_as_rollback) ... ok
2026-12-16T10:32:18.9855998Z test_directory_symlink_cannot_redirect_reads_or_writes (test_safe_fs.SafeFilesystemTests.test_directory_symlink_cannot_redirect_reads_or_writes) ... ok
2026-12-16T10:32:18.9860687Z test_fifo_and_directory_are_not_read_as_files (test_safe_fs.SafeFilesystemTests.test_fifo_and_directory_are_not_read_as_files) ... ok
2026-12-16T10:32:18.9868081Z test_file_symlink_swap_before_open_rejected (test_safe_fs.SafeFilesystemTests.test_file_symlink_swap_before_open_rejected) ... ok
2026-12-16T10:32:18.9874658Z test_fsync_failure_before_publication_preserves_destination (test_safe_fs.SafeFilesystemTests.test_fsync_failure_before_publication_preserves_destination) ... ok
2026-12-16T10:32:18.9878580Z test_hardlink_rejected (test_safe_fs.SafeFilesystemTests.test_hardlink_rejected) ... ok
2026-12-16T10:32:18.9883201Z test_missing_paths_fail_without_creating_parents (test_safe_fs.SafeFilesystemTests.test_missing_paths_fail_without_creating_parents) ... ok
2026-12-16T10:32:18.9887051Z test_no_overwrite (test_safe_fs.SafeFilesystemTests.test_no_overwrite) ... ok
2026-12-16T10:32:19.0113999Z test_publication_race_never_overwrites_existing_file (test_safe_fs.SafeFilesystemTests.test_publication_race_never_overwrites_existing_file) ... ok
2026-12-16T10:32:19.0119224Z test_read_nested_regular_file (test_safe_fs.SafeFilesystemTests.test_read_nested_regular_file) ... ok
2026-12-16T10:32:19.0123525Z test_read_rejects_file_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_file_symlink) ... ok
2026-12-16T10:32:19.0128340Z test_read_rejects_internal_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_internal_symlink) ... ok
2026-12-16T10:32:19.0133890Z test_reject_absolute_traversal_and_ambiguous_paths (test_safe_fs.SafeFilesystemTests.test_reject_absolute_traversal_and_ambiguous_paths) ... ok
2026-12-16T10:32:19.0137981Z test_root_ancestor_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_ancestor_symlink_rejected) ... ok
2026-12-16T10:32:19.0141142Z test_root_must_be_private (test_safe_fs.SafeFilesystemTests.test_root_must_be_private) ... ok
2026-12-16T10:32:19.0144809Z test_root_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_symlink_rejected) ... ok
2026-12-16T10:32:19.0158112Z test_second_writer_refused_and_lock_released (test_safe_fs.SafeFilesystemTests.test_second_writer_refused_and_lock_released) ... ok
2026-12-16T10:32:19.0165909Z test_symlink_swap_before_directory_open_rejected (test_safe_fs.SafeFilesystemTests.test_symlink_swap_before_directory_open_rejected) ... ok
2026-12-16T10:32:19.0171015Z test_unicode_alias_refused (test_safe_fs.SafeFilesystemTests.test_unicode_alias_refused) ... ok
2026-12-16T10:32:19.0177911Z test_create_permission_denied_does_not_publish (test_safe_fs_inventory.InventoryTests.test_create_permission_denied_does_not_publish) ... ok
2026-12-16T10:32:19.0184229Z test_inventory_bounds_and_closed_root (test_safe_fs_inventory.InventoryTests.test_inventory_bounds_and_closed_root) ... ok
2026-12-16T10:32:19.0192123Z test_inventory_denied_directory_does_not_return_partial_inventory (test_safe_fs_inventory.InventoryTests.test_inventory_denied_directory_does_not_return_partial_inventory) ... ok
2026-12-16T10:32:19.0198925Z test_inventory_detects_directory_swap_before_open (test_safe_fs_inventory.InventoryTests.test_inventory_detects_directory_swap_before_open) ... ok
2026-12-16T10:32:19.0205515Z test_inventory_detects_new_directory_entry (test_safe_fs_inventory.InventoryTests.test_inventory_detects_new_directory_entry) ... ok
2026-12-16T10:32:19.0212591Z test_inventory_detects_symlink_replacement_during_readlink (test_safe_fs_inventory.InventoryTests.test_inventory_detects_symlink_replacement_during_readlink) ... ok
2026-12-16T10:32:19.0218820Z test_inventory_deterministic_order (test_safe_fs_inventory.InventoryTests.test_inventory_deterministic_order) ... ok
2026-12-16T10:32:19.0226650Z test_inventory_hardlink_identity_and_special_file_without_opening (test_safe_fs_inventory.InventoryTests.test_inventory_hardlink_identity_and_special_file_without_opening) ... ok
2026-12-16T10:32:19.0231451Z test_inventory_records_nested_files_and_metadata (test_safe_fs_inventory.InventoryTests.test_inventory_records_nested_files_and_metadata) ... ok
2026-12-16T10:32:19.0237367Z test_inventory_refuses_ambiguous_names (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_ambiguous_names) ... ok
2026-12-16T10:32:19.0241715Z test_inventory_refuses_unsupported_name (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_unsupported_name) ... ok
2026-12-16T10:32:19.0251189Z test_inventory_symlinks_preserves_literal_targets_without_following (test_safe_fs_inventory.InventoryTests.test_inventory_symlinks_preserves_literal_targets_without_following) ... ok
2026-12-16T10:32:19.0567682Z test_lock_excludes_independent_process (test_safe_fs_inventory.InventoryTests.test_lock_excludes_independent_process) ... ok
2026-12-16T10:32:19.0862233Z test_lock_released_after_normal_process_exit (test_safe_fs_inventory.InventoryTests.test_lock_released_after_normal_process_exit) ... ok
2026-12-16T10:32:19.1120082Z test_lock_released_after_process_sigkill (test_safe_fs_inventory.InventoryTests.test_lock_released_after_process_sigkill) ... ok
2026-12-16T10:32:19.1127227Z test_read_permission_denied_is_explicit (test_safe_fs_inventory.InventoryTests.test_read_permission_denied_is_explicit) ... ok
2026-12-16T10:32:19.1693948Z test_sigkill_before_publish_preserves_original_and_exposes_staging (test_safe_fs_inventory.InventoryTests.test_sigkill_before_publish_preserves_original_and_exposes_staging) ... ok
2026-12-16T10:32:19.1699452Z test_staging_name_hint_does_not_delete_or_certify_origin (test_safe_fs_inventory.InventoryTests.test_staging_name_hint_does_not_delete_or_certify_origin) ... ok
2026-12-16T10:32:19.1703365Z Ran 68 tests in 0.306s
2026-12-16T10:32:19.1704596Z OK
```

#### characterize (macos-15-intel)

[Job 153346334967](https://github.com/DXBMARK/claude-switch/actions/runs/49775907079/job/153346334967)

```text
2026-12-16T10:32:21.3035840Z ProductVersion:		15.8.3
2026-12-16T10:32:21.4327410Z    File System Personality:   APFS
2026-12-16T10:32:21.4329620Z    Type (Bundle):             apfs
2026-12-16T10:32:21.2789930Z Python 3.14.7
2026-12-16T10:32:21.9940900Z test_backup_has_no_generated_integrity_manifest (test_backup_baseline.BackupBaselineTests.test_backup_has_no_generated_integrity_manifest) ... ok
2026-12-16T10:32:22.0226860Z test_basic_session_bytes_are_copied (test_backup_baseline.BackupBaselineTests.test_basic_session_bytes_are_copied) ... ok
2026-12-16T10:32:22.0488810Z test_copy_failure_leaves_partial_backup_directory (test_backup_baseline.BackupBaselineTests.test_copy_failure_leaves_partial_backup_directory) ... ok
2026-12-16T10:32:22.0784010Z test_excluded_workspace_directories_not_backed_up (test_backup_baseline.BackupBaselineTests.test_excluded_workspace_directories_not_backed_up) ... ok
2026-12-16T10:32:22.1072940Z test_memory_extensions_and_worktree_metadata_omitted (test_backup_baseline.BackupBaselineTests.test_memory_extensions_and_worktree_metadata_omitted) ... ok
2026-12-16T10:32:22.1558900Z test_retention_does_not_validate_older_backup_before_pruning (test_backup_baseline.BackupBaselineTests.test_retention_does_not_validate_older_backup_before_pruning) ... ok
2026-12-16T10:32:22.1793040Z test_symlink_target_outside_backup_is_not_archived (test_backup_baseline.BackupBaselineTests.test_symlink_target_outside_backup_is_not_archived) ... ok
2026-12-16T10:32:22.2051790Z test_writer_interruption_preserves_destination_but_leaves_temp (test_backup_baseline.BackupBaselineTests.test_writer_interruption_preserves_destination_but_leaves_temp) ... ok
2026-12-16T10:32:22.2309830Z test_conflicting_record_is_silently_discarded (test_baseline.BaselineTests.test_conflicting_record_is_silently_discarded) ... ok
2026-12-16T10:32:22.2553050Z test_directory_symlink_allows_write_outside_destination (test_baseline.BaselineTests.test_directory_symlink_allows_write_outside_destination) ... ok
2026-12-16T10:32:22.2792810Z test_interruption_leaves_destination_missing (test_baseline.BaselineTests.test_interruption_leaves_destination_missing) ... ok
2026-12-16T10:32:22.3033210Z test_malformed_source_becomes_active_destination (test_baseline.BaselineTests.test_malformed_source_becomes_active_destination) ... ok
2026-12-16T10:32:22.3036050Z test_conflict_never_returns_replacement (test_json_plan.JsonPlanTests.test_conflict_never_returns_replacement) ... ok
2026-12-16T10:32:22.3038980Z test_disjoint_records_preserved_in_destination_order (test_json_plan.JsonPlanTests.test_disjoint_records_preserved_in_destination_order) ... ok
2026-12-16T10:32:22.3041400Z test_duplicate_ids_within_one_document (test_json_plan.JsonPlanTests.test_duplicate_ids_within_one_document) ... ok
2026-12-16T10:32:22.3043500Z test_duplicate_nested_keys (test_json_plan.JsonPlanTests.test_duplicate_nested_keys) ... ok
2026-12-16T10:32:22.3056980Z test_identical_record_is_deduplicated (test_json_plan.JsonPlanTests.test_identical_record_is_deduplicated) ... ok
2026-12-16T10:32:22.3058900Z test_invalid_destination_reports_side (test_json_plan.JsonPlanTests.test_invalid_destination_reports_side) ... ok
2026-12-16T10:32:22.3060450Z test_invalid_utf8 (test_json_plan.JsonPlanTests.test_invalid_utf8) ... ok
2026-12-16T10:32:22.3061960Z test_malformed_source_reports_side (test_json_plan.JsonPlanTests.test_malformed_source_reports_side) ... ok
2026-12-16T10:32:22.3064840Z test_missing_or_invalid_identifier (test_json_plan.JsonPlanTests.test_missing_or_invalid_identifier) ... ok
2026-12-16T10:32:22.3067040Z test_nonfinite_numbers (test_json_plan.JsonPlanTests.test_nonfinite_numbers) ... ok
2026-12-16T10:32:22.3068910Z test_numeric_and_boolean_values_not_equivalent (test_json_plan.JsonPlanTests.test_numeric_and_boolean_values_not_equivalent) ... ok
2026-12-16T10:32:22.3071460Z test_precise_numeric_conflict (test_json_plan.JsonPlanTests.test_precise_numeric_conflict) ... ok
2026-12-16T10:32:22.3073740Z test_size_limit (test_json_plan.JsonPlanTests.test_size_limit) ... ok
2026-12-16T10:32:22.3075050Z test_unsupported_schema (test_json_plan.JsonPlanTests.test_unsupported_schema) ... ok
2026-12-16T10:32:22.3083730Z test_bounded_read (test_safe_fs.SafeFilesystemTests.test_bounded_read) ... ok
2026-12-16T10:32:22.3100510Z test_case_alias_refused_even_on_case_sensitive_filesystem (test_safe_fs.SafeFilesystemTests.test_case_alias_refused_even_on_case_sensitive_filesystem) ... ok
2026-12-16T10:32:22.3111600Z test_closed_root_refuses_operations (test_safe_fs.SafeFilesystemTests.test_closed_root_refuses_operations) ... ok
2026-12-16T10:32:22.3134760Z test_create_new_private_file (test_safe_fs.SafeFilesystemTests.test_create_new_private_file) ... ok
2026-12-16T10:32:22.3148790Z test_dangling_symlink_rejected_for_read_and_create (test_safe_fs.SafeFilesystemTests.test_dangling_symlink_rejected_for_read_and_create) ... ok
2026-12-16T10:32:22.3175650Z test_directory_fsync_failure_is_not_reported_as_rollback (test_safe_fs.SafeFilesystemTests.test_directory_fsync_failure_is_not_reported_as_rollback) ... ok
2026-12-16T10:32:22.3190080Z test_directory_symlink_cannot_redirect_reads_or_writes (test_safe_fs.SafeFilesystemTests.test_directory_symlink_cannot_redirect_reads_or_writes) ... ok
2026-12-16T10:32:22.3205280Z test_fifo_and_directory_are_not_read_as_files (test_safe_fs.SafeFilesystemTests.test_fifo_and_directory_are_not_read_as_files) ... ok
2026-12-16T10:32:22.3225030Z test_file_symlink_swap_before_open_rejected (test_safe_fs.SafeFilesystemTests.test_file_symlink_swap_before_open_rejected) ... ok
2026-12-16T10:32:22.3243790Z test_fsync_failure_before_publication_preserves_destination (test_safe_fs.SafeFilesystemTests.test_fsync_failure_before_publication_preserves_destination) ... ok
2026-12-16T10:32:22.3258540Z test_hardlink_rejected (test_safe_fs.SafeFilesystemTests.test_hardlink_rejected) ... ok
2026-12-16T10:32:22.3269810Z test_missing_paths_fail_without_creating_parents (test_safe_fs.SafeFilesystemTests.test_missing_paths_fail_without_creating_parents) ... ok
2026-12-16T10:32:22.3284030Z test_no_overwrite (test_safe_fs.SafeFilesystemTests.test_no_overwrite) ... ok
2026-12-16T10:32:22.3309100Z test_publication_race_never_overwrites_existing_file (test_safe_fs.SafeFilesystemTests.test_publication_race_never_overwrites_existing_file) ... ok
2026-12-16T10:32:22.3328470Z test_read_nested_regular_file (test_safe_fs.SafeFilesystemTests.test_read_nested_regular_file) ... ok
2026-12-16T10:32:22.3341480Z test_read_rejects_file_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_file_symlink) ... ok
2026-12-16T10:32:22.3358550Z test_read_rejects_internal_symlink (test_safe_fs.SafeFilesystemTests.test_read_rejects_internal_symlink) ... ok
2026-12-16T10:32:22.3372870Z test_reject_absolute_traversal_and_ambiguous_paths (test_safe_fs.SafeFilesystemTests.test_reject_absolute_traversal_and_ambiguous_paths) ... ok
2026-12-16T10:32:22.3384450Z test_root_ancestor_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_ancestor_symlink_rejected) ... ok
2026-12-16T10:32:22.3395030Z test_root_must_be_private (test_safe_fs.SafeFilesystemTests.test_root_must_be_private) ... ok
2026-12-16T10:32:22.3406940Z test_root_symlink_rejected (test_safe_fs.SafeFilesystemTests.test_root_symlink_rejected) ... ok
2026-12-16T10:32:22.3430630Z test_second_writer_refused_and_lock_released (test_safe_fs.SafeFilesystemTests.test_second_writer_refused_and_lock_released) ... ok
2026-12-16T10:32:22.3455150Z test_symlink_swap_before_directory_open_rejected (test_safe_fs.SafeFilesystemTests.test_symlink_swap_before_directory_open_rejected) ... ok
2026-12-16T10:32:22.3496570Z test_unicode_alias_refused (test_safe_fs.SafeFilesystemTests.test_unicode_alias_refused) ... ok
2026-12-16T10:32:22.3511110Z test_create_permission_denied_does_not_publish (test_safe_fs_inventory.InventoryTests.test_create_permission_denied_does_not_publish) ... ok
2026-12-16T10:32:22.3530220Z test_inventory_bounds_and_closed_root (test_safe_fs_inventory.InventoryTests.test_inventory_bounds_and_closed_root) ... ok
2026-12-16T10:32:22.3551410Z test_inventory_denied_directory_does_not_return_partial_inventory (test_safe_fs_inventory.InventoryTests.test_inventory_denied_directory_does_not_return_partial_inventory) ... ok
2026-12-16T10:32:22.3570670Z test_inventory_detects_directory_swap_before_open (test_safe_fs_inventory.InventoryTests.test_inventory_detects_directory_swap_before_open) ... ok
2026-12-16T10:32:22.3590490Z test_inventory_detects_new_directory_entry (test_safe_fs_inventory.InventoryTests.test_inventory_detects_new_directory_entry) ... ok
2026-12-16T10:32:22.3607040Z test_inventory_detects_symlink_replacement_during_readlink (test_safe_fs_inventory.InventoryTests.test_inventory_detects_symlink_replacement_during_readlink) ... ok
2026-12-16T10:32:22.3627050Z test_inventory_deterministic_order (test_safe_fs_inventory.InventoryTests.test_inventory_deterministic_order) ... ok
2026-12-16T10:32:22.3651450Z test_inventory_hardlink_identity_and_special_file_without_opening (test_safe_fs_inventory.InventoryTests.test_inventory_hardlink_identity_and_special_file_without_opening) ... ok
2026-12-16T10:32:22.3668380Z test_inventory_records_nested_files_and_metadata (test_safe_fs_inventory.InventoryTests.test_inventory_records_nested_files_and_metadata) ... ok
2026-12-16T10:32:22.3685350Z test_inventory_refuses_ambiguous_names (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_ambiguous_names) ... ok
2026-12-16T10:32:22.3698180Z test_inventory_refuses_unsupported_name (test_safe_fs_inventory.InventoryTests.test_inventory_refuses_unsupported_name) ... ok
2026-12-16T10:32:22.3723640Z test_inventory_symlinks_preserves_literal_targets_without_following (test_safe_fs_inventory.InventoryTests.test_inventory_symlinks_preserves_literal_targets_without_following) ... ok
2026-12-16T10:32:22.4596960Z test_lock_excludes_independent_process (test_safe_fs_inventory.InventoryTests.test_lock_excludes_independent_process) ... ok
2026-12-16T10:32:22.5366370Z test_lock_released_after_normal_process_exit (test_safe_fs_inventory.InventoryTests.test_lock_released_after_normal_process_exit) ... ok
2026-12-16T10:32:22.6040490Z test_lock_released_after_process_sigkill (test_safe_fs_inventory.InventoryTests.test_lock_released_after_process_sigkill) ... ok
2026-12-16T10:32:22.6063570Z test_read_permission_denied_is_explicit (test_safe_fs_inventory.InventoryTests.test_read_permission_denied_is_explicit) ... ok
2026-12-16T10:32:22.8936380Z test_sigkill_before_publish_preserves_original_and_exposes_staging (test_safe_fs_inventory.InventoryTests.test_sigkill_before_publish_preserves_original_and_exposes_staging) ... ok
2026-12-16T10:32:22.8955760Z test_staging_name_hint_does_not_delete_or_certify_origin (test_safe_fs_inventory.InventoryTests.test_staging_name_hint_does_not_delete_or_certify_origin) ... ok
2026-12-16T10:32:22.8959640Z Ran 68 tests in 0.934s
2026-12-16T10:32:22.8960260Z OK
```

## Gate and next work

H02-B implementation and synthetic cross-platform tests PASS; independent review and complete metadata/actual target OS/ARM64 coverage remain open. H02 stage remains HOLD. Inventory is observational, not a verified backup. Crash leftovers are detectable but not automatically recoverable. H03 is not implemented and production installation is not authorized. No redundant test run for evidence-only changes.
