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
