# H00 checkpoint — 2026-12-16

Status: INCOMPLETE / HOLD. No live behavior has changed. Upstream baseline e2110cfed99683fd0c079604b364b93fd395b0a2 (CLI blob aeaa92ee34b8431333cce0658ec2e83b6c6be1b7).

Evidence from isolated Linux Python 3.13.5:
- Four characterization tests against manually materialized exact helper excerpts: 4/4 reproduced baseline defects (exit 0; these are NOT fix acceptance tests).
- H01 candidate test-first run before module creation: exit 1 (missing module).
- H01 isolated synthetic JSON planner: 14/14 passed. Combined run 18/18, exit 0.
- Baseline test safety hash guard added, then affected tests rerun: 4/4, exit 0.
- No full repository checkout was possible in the execution container (GitHub DNS unavailable); source reviewed via GitHub connector. Full-tree execution, independent review and macOS/APFS remain pending.
- The candidate is not connected to the CLI. No transaction implementation, live compatibility, backup restoration or application release is accepted by this checkpoint.

Reproduce from a verified checkout in an isolated environment, with disposable HOME and TMPDIR, no network, no mounted real user data, Python 3.10+:
    python3 -m unittest discover -s tests -v

The test_baseline suite intentionally demonstrates defects and pins exact helper hashes. Replace characterization assertions with safety invariants when fixing those helpers. A green characterization test is not proof of a repaired application.

Next: verify full pinned checkout and source fingerprints; establish synthetic schema adapters and conflict cases before integrating any changes. Review the roadmap and compatibility contract. Preserve original working trees and all account-owned information. Do not run the application, installers, authentication actions or switch commands. No automatic advancement beyond the review gate.

Tested file blob IDs:
- tests/test_baseline.py: 8254b31a23a0ca81fc517b8484084b5e4c4c2542
- tests/test_json_plan.py: 8dbfbb09680457b741fe071e33035f735d76c778
- integrity/json_plan.py: 9068ab9fb84e9c0e27533ae979dc7301ae34b98f
