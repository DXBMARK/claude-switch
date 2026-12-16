# Claude Switch development instructions

Work on `dev` in small, reviewable slices. Preserve the upstream baseline and keep `main` unchanged unless the owner authorizes otherwise.

- **Start:** Read [HANDOFF.md](docs/development/HANDOFF.md) and [ROADMAP.md](docs/development/ROADMAP.md); verify the actual repository, branch, HEAD and working tree. Resume only the authorized stage.
- **Compatibility:** Read [COMPATIBILITY.md](docs/development/COMPATIBILITY.md) before any filesystem, format, backup, or workspace change. Keep account, authentication and service-limit boundaries unchanged. Use disposable synthetic fixtures; never exercise real Claude data or credentials.
- **Evidence:** Follow [EVIDENCE_POLICY.md](docs/development/EVIDENCE_POLICY.md) for every commit, test run, review and interruption. Publish the change rationale, exact evidence, limitations and next action. Distinguish test success from stage acceptance.
- **Finish:** Update the handoff and stage status, verify the remote commit, and stop at the authorized review gate. No release, install, upstream PR or live-account operations without approval.

Do not publish private data, original transcripts, or real workspace paths to this public fork.
