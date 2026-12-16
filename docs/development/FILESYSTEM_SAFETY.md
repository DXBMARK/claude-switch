# Filesystem safety contract — H02-A

## Purpose and boundaries

Independent candidate for explicit private staging directories only. It is not a general-purpose filesystem sandbox, live Claude workspace adapter, backup/restore tool or account migration feature. Never point it at real Claude data in this harness. No external dependency beyond Python POSIX standard library. Use a context manager for descriptor ownership.

## API and invariants

- `SafeRoot(root)`: caller supplies an approved, canonical absolute private directory owned by effective UID. Open every ancestor by descriptor using O_DIRECTORY/O_NOFOLLOW. Nonblocking exclusive flock on the root descriptor. Lock is advisory: cooperating processes must use the same root inode and protocol. No creation of missing root or parent folders.
- `read(relative_path, max_bytes)`: no absolute path, dot segments, empty components, backslash or NUL. Descriptor-relative traversal; compare lstat/fstat identity, reject symlinks (including internal), non-regular files, multiple hardlinks, device changes and detectable mutation. Bounded in-memory byte read, 64 MiB hard ceiling. No implicit traversal into external targets. Use actual directory spelling; NFC/casefold alias check is deliberately conservative, not a complete APFS name-equivalence model.
- `create(relative_path, bytes)`: create NEW regular file only. Write a uniquely named exclusive 0600 temp file inside the already opened parent; fsync file; publish with same-directory hard link that cannot replace an existing destination; unlink temp; fsync directory. No replace/delete of existing destination. Exact existing destination or alias blocks. No fallback to an unsafe overwrite. Temporary hardlink during publication is internal to the primitive, not support for arbitrary source hardlinks.

| Code | Interpretation |
|---|---|
| INVALID_PATH / UNSAFE_ROOT | Invalid relative path or unsafe root |
| NOT_FOUND / NOT_DIRECTORY / NOT_REGULAR | Unsupported or missing path component |
| SYMLINK / HARDLINK / CROSS_DEVICE | Refuse unsupported link or volume |
| NAME_ALIAS | Ambiguous case or Unicode-normalized name |
| BUSY / CLOSED | No usable exclusive root handle |
| CHANGED | Detected concurrent change |
| EXISTS | No-clobber destination refusal |
| SIZE_LIMIT | Unsupported size or argument |
| IO_ERROR | I/O error; no successful publication asserted |
| STAGING_CLEANUP_FAILED | Failed cleanup before publication; inspect staging root |
| PUBLICATION_UNCERTAIN | Publication occurred; cleanup or directory durability not established; do not blindly retry |

## Threat model and limitations

Descriptor-relative operations prevent the tested symlink substitution before open and exact-name publication race. Advisory locking does not restrain the OS, Claude, or any uncooperative same-UID process. An opened ancestor can be renamed elsewhere; mount changes, same-UID writes, ACLs and filesystem-specific aliasing are not fully constrained. Do not claim protection against a hostile live workspace. This is only a primitive for a private staging root and cooperative writers, not a security boundary for arbitrary existing directories.

No power-loss durability claim from fsync alone. A termination may leave staging files or transient link counts. Journal recovery must resolve uncertain publication and abandoned staging. File mode 0600 applies to new synthetic files; no ownership, xattr, ACL, resource-fork, timestamps or source-mode preservation yet. No streaming support beyond bounded bytes, no existing-file replacement, restore, recursive copy, or schema inference. Existing symlink/hardlink data is not deleted; future support requires a separate explicit preservation policy and verification. Never follow targets to copy unrelated data.

Remaining H02 work: verify cross-process lock/exit behavior, test permission and additional race scenarios, inventory links without following them, define target APFS case/normalization and metadata rules, verify actual target OS/architecture and obtain independent review. H03 must handle durable transaction journals, verified snapshots, recovery after process death, disk-full and rollback interruptions. H04 integration stays blocked pending gates.
