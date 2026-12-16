# Execution evidence and commit documentation

Applies to every contributor and automated agent. Record evidence as part of the change, not as an optional retrospective.

## 1. Before changing anything

Verify the repository, branch, parent SHA, working-tree status and active roadmap stage. Read the latest handoff. Record the defect or requirement, relevant baseline and scope. Preserve existing uncommitted work. Use only synthetic fixtures for integrity testing.

## 2. Document each implementation slice

In the commit body or a linked stage evidence record, include:

- Stage and requirement/defect IDs, motivation, scope and files affected.
- Technical approach, important design decisions, alternatives rejected and known limitations.
- Parent SHA, tested commit/tree or exact file blob hashes, and environment/tool versions.
- Test commands, expected behavior, actual behavior, exit codes, counts (passed, failed, skipped) and relevant failure output.
- RED/GREEN evidence for behavioral changes; distinguish characterization tests that reproduce defects from assertions that demonstrate fixes.
- Links to CI jobs, sanitized logs and evidence, including cancelled or blocked jobs.
- Risks, rollback approach, reviewer/owner gate status and exact next action.

Store durable test evidence under [evidence/](evidence/). Preserve complete sanitized test output where available. Keep raw private data, credentials, machine-specific paths, and sensitive logs outside Git. Reference restricted evidence without disclosing it. Prefer concise summaries in ordinary reports; do not duplicate full logs in multiple documents.

## 3. Publish and verify

Use a descriptive commit subject and body explaining why the change exists and linking its evidence. Include tests and relevant documentation with code changes. Record tests not run and their reasons. A documentation-only commit does not require rerunning unchanged code merely to report a fresh PASS.

A commit cannot contain its own final SHA. Record the tested parent/tree or file hashes before publication; after publication verify the remote SHA and attach subsequent CI evidence in a follow-up evidence commit or review. Never claim tests on an untested SHA.

For CI, distinguish a successful test job from an accepted release. Record the exact tested SHA, runner, run/job IDs and conclusion. Use NOT TESTED for unexecuted cases, CANCELLED for cancelled jobs, BLOCKED for unavailable prerequisites, FAIL for actual failed assertions/requirements, and PASS only for executed and verified checks. No inferred billing/runner causes without evidence.

## 4. Checkpoint and handoff

Update [HANDOFF.md](HANDOFF.md) with accepted and incomplete stages, evidence links, outstanding blockers, rollback information and the next authorized task. Keep historical evidence records and refer to prior commits instead of rewriting results. Maintain a single writer per working tree. Never call unfinished work ACCEPTED or advance past an owner-controlled gate.

## Evidence template

```text
Stage / requirement:
Status / acceptance:
Reason and scope:
Parent SHA:
Tested SHA or tree / file hashes:
Environment:
Changed files:
Design decisions / limitations:
Commands and exit codes:
RED / GREEN / regression counts:
Full sanitized evidence / CI run and job URLs:
Failures / skipped / cancelled / blocked:
Independent review / owner decision:
Rollback:
Next task:
```

## Safety scope

A passing synthetic filesystem test does not establish support for proprietary Claude Desktop/Cowork formats, cloud data portability, authorization to combine usage allowances, or production readiness. Preserve account ownership and official service controls. Do not access or manipulate authentication stores in this project.
