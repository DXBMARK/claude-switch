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
