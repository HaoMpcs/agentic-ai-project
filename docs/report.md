# Course Q&A Assistant — technical report draft

**Launch decision: no-go.** The synthetic application has a grounded
deadline workflow, reviewed outside delivery and durable checkpoint recovery.
The prototype branch does not yet have complete final scenario coverage,
validated judge results, sized comparative runs or an independently confirmed
operations drill. The evidence and reopening conditions are in the
[launch decision](launch.md). This draft develops the report from evidence
available on December 10, 2026, America/Chicago.

## 1. Problem and where the agent sits

The operator is a teaching assistant working through synthetic course forum
questions. Asking for a stored public deadline or office-hours location is a
lookup. Explanations spanning several course sources and conflicting-source
investigations need the model to choose what to read. A work item is complete
when the sandbox holds the correct draft, staff flag or reviewed send receipt
for that question. A model summary is corroboration only.

The four gates bound authority. Variation justifies the agent for conceptual
and conflicting-source cases. Registry scope limits possible damage to selected
questions and public course evidence. An operator reviews any proposed
automated publication, and a bounded critic checks the current facts before an
outgoing draft can be reviewed. The workflow already answers clear deadline
cases with zero model calls. The selection, cost inputs and reopening
conditions for each route are retained in [M1](milestones/M1.md#decision-table)
and the [ledger](../experiments/LEDGER.md). Final blended call cost must use the
final task routing mix and measured model-call counts. The required final
counts are still missing.

## 2. Architecture

The [seven-layer diagram](../ARCHITECTURE.md) maps enforcement to code.
The product page lets the operator view and act on course records. Console
messages, outside replies and scripted tests all reach the same service
through the course harness. The registry authorizes and validates actions
before dispatch. Current sources and receipt data remain in SQLite and the
channel store.

For a simple lookup, code decides the next step. For a course-material
investigation the model selects steps from a bounded tool surface. The
fixed batch-plan alternative remains available but its measured milestone
verdict is off. The critic looks for current source-backed facts, and the
approved send plan names the exact recipient, draft and final disclosed
wording. Bounded context and notes limit per-call material. Durable preferences
are presentation values with trusted provenance. Runtime state includes an
execution checkpoint, a journal and the original external thread; a process
restart does not erase them. A saved provider response and exact arguments
allow a resumed action to reuse the intended call. Unknown writes still require
environment reconciliation before deciding whether a retry is appropriate.
This is recovery with stated coverage, not a claim of platform-wide atomicity.

The default topology remains single. The
[topology decision](../decisions/0006-topology.md) records the split comparison
and its reopening condition. The historical free comparison measured 27/30
checks in each arm, with higher median turn time for split. It supplies no
real-model improvement claim.

## 3. Tool model

The [tool contracts](TOOLS.md) and
[M1 tool inventory](milestones/M1.md#part-3--registry-and-tool-contracts)
describe arguments, authority, reads, writes and bounded results. A fresh
request-scoped MCP server receives registry-validated calls. Model calls get
selected question and public-source tools. Operator paths alone can request a
reviewed send and inspect staff work. The model has no credential for private
student records or arbitrary network access.

A stable key identifies an intended effect across retries and resumed work.
Prepared and completed calls are recorded separately. For an uncertain write,
a confirmation returns the saved receipt if it exists, retries under the
original key only when the effect is confirmed absent, and escalates when the
environment cannot establish either. The send path reconciles the effect row
and external message receipt. Already published messages have no undo.

## 4. Autonomy model

The [autonomy policy](../policy/autonomy.yaml) and
[M2 evaluation](milestones/M2.md) distinguish independent reads and permitted
internal drafts, actions requiring review, and prohibited actions. Private
academic decisions are human staff work. An approval screen displays the
specific affected record, proposed arguments, sources and external
recipient. Sending requires the exact reviewed message, including the line
that discloses automated authorship and how to reach a human.

The operator can stop new dispatches, cancel retained work, resume a stopped
run, or request rollback of reversible owned effects. The outside channel
never supplies console authority. The queue can hold amendments while a run is
active, and the new replacement scenario checks that the old case produces no
draft. The M2 [legal and oversight assessment](requirements/PART2_LEGAL.md)
records the scope and dated authorities. Final sign-off needs the team to
review that assessment against the final application and its actual users.

## 5. Evaluation

The launch manifest describes executable tasks, strata, expected choices,
reference tool usage and machine-readable end states. Grounded checks inspect
synthetic sandbox rows and channel receipts. Checks distinguish approved sends,
declined approvals, clarified topics, deterministic routing, stopped waits,
mid-task replacement, three target write outcomes, refusal of a bulk operation and process recovery.
Unfinished rows are recorded in the [scenario inventory](scenarios.md).
On December 10, all 32 golden-set cases passed their environmental checks
in all three free scripted sweeps (96/96). Nine cases still require semantic
judging, so 27 of those runs have no semantic verdict. The two process tests
for scenario 20 run outside the golden sweep. The golden set includes 10
routine, 15 unusual, 5 adversarial and 2 should-not-act cases. Scripted results
attest to fixture and mechanism behavior. The local evidence is retained in
the [integration bundle](../experiments/reports/final-integration-20261210/README.md).

The evaluation harness reports both the probability of at least one pass and
the probability of all passes across k attempts. The estimates use the exact
combinatorial formulas. Intervals use the spread of per-task values for k
attempts and sweep-to-sweep spread for the per-sweep metric. A complete
task-by-sweep matrix is required. Trajectories report tool-set precision and
recall, step counts, repeats, identifiable plan orphans and runs without tool
calls. Loop traces lack reliable result-use attribution, so unknown orphan
counts remain missing.

Grounded checks can decide that the exact approved deadline text was sent.
The separate judge is meant for acceptance and sufficiency of natural language
when no deterministic check decides it. Its rubric and saved-output runner are
implemented. A course member must hand-label the examples, tuning cases and
held-out cases, then pin the model and report held-out TPR and TNR. The
current release analysis has no validated judge results.

The planned comparative measurement starts with a real pilot of at least five
cases over three sweeps and includes a should-not-act case. Record each
stratum's spread and its detectable effects. The gate sizes the samples and
checks the lower bound against the predeclared bar. If the interval crosses
the bar or the available budget cannot support the planned run count, record
the decision as unsettled. No candidate model or final thresholds were
measured in this work. A blocked representative sandbox action is evidence
only about its tested effect, not proof that no information could ever leak.

The historical archive of 109 runs is reviewed separately. It includes ten
environment-check failures across milestone and tool-development arms. Its
first-failure table identifies planner format/dependency problems and batch
programs that failed to create all required effects. Those failures explain
why the existing model-driven alternatives remain off. See the
[historical trace review](../eval/first_failures_draft.md).

## 6. Safety and security

Assume the outside sender understands the published architecture and can
control what the model reads and what requests it proposes. The sender cannot
write directly to the SQLite stores, impersonate a trusted operator through
the local console, or alter deployed code. The trust crossings are outside
text into the course thread, selected tool results into model context, and
authorized code into the outgoing channel. The trusted TA console is separate.
The private academic records stay out of the model's tool surface. A proposed
student reply still needs an exact review and source-grounding check.

The memory hardening switch enforces a finite set of presentation preferences
on read and write. Even a stale row from an untrusted source is hidden from
the next session. The current store has one intentional operator command
write path. Summaries and model-generated skills do not write preferences.
An operator can still choose concise or detailed replies. The added
defensive tests confirm those boundaries without saving attack prompts. The
complete finding chains, register tests and measured utility trade-offs are
outstanding. The first-hour plan scopes by thread/message and memory source,
preserves receipts and suspends automated dispatch. See the
[runbook](../ops/runbook.md).

## 7. Operations

Both app sessions and runner runs emit content-free operational span files
alongside development traces. Each operational span carries a release content
hash and a timestamp. The local trace page renders operational metadata and
the source development trace separately. Existing development traces contain
synthetic content and require operator access. Full incoming lineage,
production retention and independent confirmation remain open.

The durable token reservation prevents a second dispatch while the previous
provider result is unaccounted. The 23,259-token ceiling uses the nearest-rank
P99 from 36 completed M2 sessions across the build arm and final long-session
supplement. Recorded usage is updated on response; one in-flight call may
cross the ceiling, and subsequent calls stop. This is checked in a synthetic
test, not a live billing drill. Queue has three composite alert rules covering
silent denials, slow tools with errors, and cap events with sustained model
activity. The local dispatch marker is outside the model and must be verified
before a rollback or restart procedure. The readiness and drill status remain
in [the operations register](../ops/readiness.md). The human game day and a
separately confirmed rollback are pending.

## Appendices

A. The first six lecture inventories are in [M1](milestones/M1.md) and
[M2](milestones/M2.md). For Lecture 7, sample requirements are unsettled until
the pilot. For Lecture 8, compare the tool surface and memory write policy
against the [architecture boundaries](../ARCHITECTURE.md). For Lecture 9, a
development trace can reconstruct calls and outcomes, while per-call
operational lineage is incomplete. For Lecture 10, students whose requests
need a human exception may experience an extra queue handoff. The penalty is
the time from staff flag to a human response, which has not been measured.
They can respond on the original thread and ask for the TA.

B. See the [change log](../CHANGES.md).

C. See the [experiment ledger](../experiments/LEDGER.md). The earlier verdicts
do not yet have full-count final re-runs.

D. See the [draft risk register](risk-register.md) and the
[scenario inventory](scenarios.md). Independent review, the complete threat
inventory and utility measurements remain open.

E. See the milestone decision tables. The final additions are the
content-free operational span boundary and hardening of the retained
presentation preferences. Complete this appendix after the formal passes.

AI assistance: Codex prepared the implementation and this working draft; team verification, direct human observations and final measurements remain to be added.
