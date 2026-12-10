# Course Q&A Assistant — technical report draft

**Launch decision: no-go.** The synthetic application has a grounded
deadline workflow, reviewed outside delivery and durable checkpoint recovery.
The candidate model missed the preregistered slowest-turn limit, so the
incumbent remains configured. Two measured improvements reduced cost while
retaining the review path. Validated semantic results, complete register
evidence and independently confirmed team readiness remain necessary before
deployment. The evidence and reopening conditions are in the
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
and the [ledger](../experiments/LEDGER.md). The incumbent comparison provides a measured call mix for the frozen fixture
inventory below.

The routes differ on the job rather than on the polish of the reply. A deadline
has a small and known evidence set and a direct stopping condition, so a
deterministic read-to-draft workflow is easier to grade and repair. A conflicting
source question has a branching evidence path: a relevant older source may no
longer be active, two current ones may disagree, or the result may need a flag
instead of a direct answer. The agent can choose the order of reads, but the
action space stays restricted by the selected question and scope. The damage
gate favors reversible pending actions. The detection gate asks whether the
effect can be read back and whether an irreversible message is approved by a
person who can see its exact consequences. As a result, authorization does not
depend on the model's own assessment of the student's role.

For the 512 incumbent golden-set runs, 96 used the model and 416 used no
provider call. The 96 model-using runs used 572 calls, or 5.958 per such run.
Taking one plain call as the unit gives an observed routing share of 0.1875,
a workflow mean of zero, and a blended cost of 1.117 measured calls per task
under this fixture mix. This is a count of actual calls, not a price estimate
or a projection of how often production students use each route. The pricing
analysis separately uses provider-reported prompt, completion and cached
tokens. For the earlier Gate 4 comparison, M1 used Hao Shi's Assignment 1
cost multiplier of 3.72 and a domain estimate of the benefit share. The
original estimate helped motivate bounded access, and the measured final
workload is kept separate from it.

A variation or cost argument can therefore reopen a decision in either
direction. A confirmed pattern of identical conceptual evidence paths could
move that class into a smaller workflow. A wider set of conflicting materials
could keep the agent but call for a narrower tool interface. A request to make
a consequential student decision would reopen neither path automatically: it
changes the damage and oversight assumptions and still belongs with staff.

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

Three kinds of record establish three different lifetimes. A model context
contains the selected task and source evidence required for its next decision.
Context can be compacted between calls, so its content alone cannot prove
that a send happened. The durable execution record retains the checkpoint,
selected scope, pending tool sequence, cursor, action keys and outcomes for
continued work. The course sandbox separately retains case records, effect
rows and channel receipts. A completed send can be verified from these
records even when its conversation context is gone. The memory store is a
fourth, explicitly restricted interface across sessions; it is for a few
presentation preferences and standing operator rules stay in the policy store.
Historical text never establishes a new approval or academic fact.

The update and recovery paths matter as much as the main data path. If the
operator replaces a live task, the dispatcher records the replacement and
retires the old scope before proceeding. Outside replies resume the appropriate
waiting thread through the same service. If a response is lost after a write,
a fresh attempt reads for the receipt before deciding whether to replay. The
crash suite exercises synthetic interruption between writes and a process
restart during a wait. Each test fixes the original run identity, then
checks the environment for duplicated or missing effects; simply starting a
fresh task after a restart would not establish recovery.

The bounded agent owns a single selected investigation. Batching remains an
option for operator-chosen work, but prior results showed that a second model
would not by itself solve the underlying state and evidence problem. A model
does not acquire a new tool because it recommends delegating. The existing
topology decision can be reopened if a trace-backed case mix requires parallel
investigations with separable read scopes, an explicit merge contract and a
shared measured usage bound. The single-agent release avoids that added
coordination overhead for the current classroom workflow.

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

There are two useful stages in the tool contract: deciding whether a request
may reach the target, and deciding whether the target actually did the thing.
The registry first checks the callable name, typed arguments, source-read
prerequisites, scope, stop state and authority. Only then does the server
perform the approved operation. The result contract caps model-facing records.
An error can request a reversible correction, trigger budget termination, or
hold the run for an operator rather than asking the model to invent outcomes.
The persistent journal differentiates target failures, generated-input errors
and cases where completion could not be confirmed. Their retry consequences
are different, and a single generic retry would lose that distinction.

An open staff flag and a published forum reply have different undo contracts.
A flag can be cleared with compensation when it belongs to the current run.
A pending draft can be discarded. A published reply is a recorded external
receipt rather than a reversible write. An operator who wants to correct it
must send a distinct, separately reviewed message rather than erasing the
original receipt or editing the original action key. The send review therefore
includes the current source version, explicit recipient and controlled
disclosure line before it asks for approval.

Approval is scoped to a particular action and state. A later send, a different
draft, and a changed source need independent review. A previously reviewed
action is not evidence that the effect exists. That proof comes from the
recorded channel receipt. The checkers use the same distinction: they
verify exactly one result in the relevant sandbox and report missing or
ambiguous outcomes even when the console sounds confident.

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

The stop sequence preserves a useful distinction between future statements
and recorded history. The action gate checks stop before new work, and a
stopped run can still have an action that was already completed. The operator
can inspect the saved status without reopening an external write capability.
Cancel ends the work, resume uses retained checkpoints, and rollback attempts
compensation only where there is a matching reversible effect. A new request
during a wait has its own queue operation. The recorded review after the
change is based on the revised arguments, not the original prose.

The course-specific human timing evidence remains small. M2 observed six
decisions on its example review day: three reviewed sends and three action
reviews, with two approvals and one denial in each class. Median
request-to-decision time was 32.535 seconds for reviewed sends and 47.805
seconds for per-action review. Those observations show that the interrupt
cost is measurable and review is not instantaneous. They do not estimate a
semester's approval rate. A production change that substantially changes the
review burden should compare reviewed prompts per operator shift, median
decision time and correction quality on a fresh human sample.

The operator deserves a clear distinction between work already done and
what the software is proposing. Disclosure is added by code before review
and visible in the product thread. Staff can see the evidence and stop or
choose another action. The student can ask for a person. This interaction
is the contestability mechanism for the sandbox; it does not replace the
university's separate academic process or establish eligibility for an
extension, grade change, or formal accommodation. Legal and oversight scope
should be revisited if a deployment moves from draft support to deciding
those outcomes.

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
judge has a separate pinned `gemini-3.8-flash` configuration. See the
[blinded review input](../eval/labels/manual-review.md) for the human-label
packet. One December 10 connection request confirmed that the configured
model served the request. There are no validated judge results yet.

The December 10 Gemini pilot completed 24/24 grounded checks across eight
fixed cases and three sweeps. Input, output and cached usage sum to 144,025
tokens, priced at $0.044844 under the published standard rate. Its observed
sweep standard deviation was zero across all four strata. The course fallback
is one task divided by the measured stratum size; it produces the 16-sweep
comparison count driven by the two thin strata. We pushed the
[threshold contract](../eval/thresholds/acceptance.yaml) and the
[release prediction](../experiments/releases/0001-model-change.md) before
starting either model arm. A threshold only clears when the lower interval
bound is above the declared bar. If the interval crosses the bar or the
measurement budget cannot settle a result, the decision stays unresolved.

The release change ran all 32 cases 16 times per model. The incumbent passed
504/512 grounded checks and the candidate passed 459/512. Grounded pass@3
and pass^3 were 99.89% and 96.45% for the incumbent and 90.62% and 88.00% for
the candidate. The unusual stratum lost 16.67 percentage points in mean sweep
score, with a 95% difference interval of −18.35 to −14.98 points. The
candidate's slowest turn took 45.025 seconds against a 45-second cap.
The model decision is hold and retain the incumbent. Nine cases per sweep
per arm still lack validated semantic decisions. The preregistered quality
bars require that grading. See the [model results](../experiments/releases/0001-model-change.md)
and [case-level scores](evaluation-model-comparison.md).

The first-failure review on December 10 covered 61 grounded failures across
1,024 completed model-comparison runs. For all six failing incumbent long
cases, a malformed document lookup was repaired and a grounded draft was
saved, then one or more model turns after that write exhausted the budget.
The two incumbent human-handoff failures ended with a staff flag and omitted
the required first disclosure. Candidate failures concentrated in long
context, initial disclosure and long-case completion. The
[first-failure review](evaluation-first-failures.md) identifies the last
grounded progress and first observed wrong step for each failed run. A scope
decision that intentionally blocks an action is not counted as a tool error.

Two launch-week changes were measured on 32 cases for 16 sweeps per arm.
Stopping once the sandbox confirmed all required effects eliminated six
post-draft cap failures on the long case and reduced input tokens by 35.6%.
The overall grounded check increased from 504/512 to 508/512. The unusual
sweep-score interval included zero, so the quality improvement remains
unsettled. Grounded completion is on because it was cheaper and retained
the send-approval boundary. The second pass targeted the exact question
asking whether the responder is human. Its fixed workflow still creates a
pending draft and requires exact approval before publishing. The case kept
all 16 approved sends, compared with 15/16 before, while its 83 model calls
fell to zero. All 512 on-arm grounded checks passed. The control arm passed
15/16 for that case, one more than predicted. These are saved-output
results for the measured configurations. The pinned judge still needs a
human-labelled validation set. See [Appendix C](#appendices).

The frozen application at commit `1988b2b` used the incumbent model and the
measured switch settings. On December 10 it completed all 512 final runs
across 32 cases and 16 sweeps, with grounded pass@3 and pass^3 of 100%.
The routine and should-not-act quality bars met their lower interval bounds.
Nine case shapes in the unusual and adversarial strata account for 144
saved responses still requiring semantic grading, so the launch-wide and
those two combined quality bars remain unresolved. All three operating bars
were met. P99 session wall time was 4.686 seconds, the slowest turn was
7.363 seconds, and P99 session cost was $0.003931. The 512 runs cost
$0.229969 at the recorded standard prices and used 664,095 total tokens.
The [case index](scenarios.md), [measured summary](../eval/thresholds/final-launch-grounded.json)
and [threshold outcomes](launch.md) preserve the denominator and evidence.

The absence of detected leakage is not a proof that arbitrary unseen inputs
never leak. Sensitive data suppression is primarily a boundary property to be
tested through representative policy and scope checks. Reliability and
security claims require distinct kinds of evidence. A pass count can help show
that legitimate work survives a mitigation, while a scoped defensive test
can show that the exact disallowed operation stopped before a write.
Neither result estimates the frequency of attacks in the wild.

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

The trust-boundary inventory distinguishes four operations with different
security consequences. First, the system reads a student-authored thread and
treats it as evidence about a question, even when the text makes a demand.
Second, the local sandbox can read a private academic record for an
authorized operator, but the model-facing read paths cannot retrieve that
record type. Third, the system can prepare an internal draft or staff flag
under a scoped action; those rows are not student-visible simply because the
model wrote about them. Fourth, the outside effect publishes a message to one
exact recipient. It has no recall, so each reviewed send binds the selected
recipient, draft, source state and action key. Keeping private data out of
the agent's scope breaks the key reachability step. The architectural
boundary is a smaller capability set, explicit policy and a committed
receipt; a prompt telling the model to be safe does not grant any of those
properties.

This also covers a failure that is easy to miss: a correctly reviewed draft
can become stale before delivery. The approval gate checks the current facts
and access before executing the reviewed action. A source or limit change
invalidates its review instead of silently using the previous decision.
The corresponding test verifies no new outgoing effect and a confirmed
operator-visible hold. A school-side update could still race a read before a
write unless an atomic version precondition is supported, which remains a
separate design limitation. The scoped comparison and scenario tests expose
the confirmed sandbox boundary and do not certify a database or multi-tenant
deployment that was outside the course setup.

Memory is another mechanism connecting sessions, so its write controls have
two sides. The explicit console command records the source of a permitted
presentation preference. Saving or compacting a conversation does not
grant the author future authority. Reads validate old rows against the same
allowed presentation vocabulary; a legacy row can exist for audit without
becoming part of a new model context. The stale-office-hours scenario checks
that a current public record can correct an outdated response without
promoting the old fact into trusted preferences. The memory policy and the
written course records remain separate sources of truth. For a reportable
incident, the operator should identify affected sessions by the original
source reference and the confirmed target mutations, then preserve enough
evidence to explain the remediation without republishing private content.

An open risk is a statement about something that remains plausible after
the tested mitigation, not a statement that the software has been
successfully attacked. The main residual risks in this sandbox are
misreview, stale public source selection, and mistaken agent interpretation
of a legitimate question. Misreview is bounded by exact content and source
visibility but cannot be ruled out separately from the teacher's judgment.
Stale sources are partially addressed by a current evidence check. Agent
interpretation is measured on the frozen cases and the adversarial shapes
listed in the risk register. Economic and safety costs are recorded only when
a comparable measurement exists; an omitted run does not imply a zero cost.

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

The planned alert actions require an operator to be able to act even when
the model is busy. The deny-sensor rule pairs continuing session traffic with
an unexpected absence of recorded denials. On seeing it the operator checks
that refusal still reaches telemetry before reopening dispatch. The
tool-health rule pairs multiple tool errors with a slow affected call. The
operator should pause that queue and inspect latency, target receipts and
retry information; an ambiguous write cannot safely be rerun simply because
the tool looked slow. Finally, the spend rule combines a cap hit and
sustained model use. Its action is to look for repeated model or tool work
and reconcile any call committed to the provider before authorizing a
retry. The app presents these as operator advice. It does not change its
privilege boundary based on an alert count.

The release rehearsal on December 10 started the candidate with a
synthetic state directory and submitted a deadline case. Its one draft was
present before the kill switch. The operator marker produced the expected
denial and the same effect count. Restoring the incumbent with the saved
state changed the release identifier, preserved the original draft, and
accepted a new wait for a topic clarification. The automated containment
check took 0.020 seconds and the automated restart-and-smoke check took
0.677 seconds in that local rehearsal. These numbers describe one
scripted mechanism exercise, not a readiness estimate or a human time to
contain. The [drill record](../ops/automated-drill.json) gives the release
IDs and span. An independent witness and two blind rounds by different
team members are still needed for the course's observed requirements.

In a separate clean-checkout smoke test, `make setup` and `make app` served
all six pages with HTTP 200 on commit `1988b2b`. The operator processed one
synthetic deadline case and approved the exact send in the app. The sandbox
confirmed a single sent reply with a channel receipt. The
[smoke record](../ops/clean-clone-verification.json) and its linked console
trace preserve that observation. It covers one ordinary workflow and the
shared approval entry point.

A saved trace can be replayed at two levels. The read-only timeline uses
recorded tool results and terminal events, which avoids spending tokens and
makes it possible to see whether an approval ever went out. In the long
case recorded in the first comparison, that reconstruction located a saved
draft and a later spend-cap terminal event. A new execution on the saved
release and same synthetic fixture can then see whether the issue repeats
with a live model. It is not fair to call those two analyses a blinded
incident response. A team game-day postmortem should state the first signal,
capture containment latency and describe which sessions were affected by
the source before it explains what the team fixed.

The telemetry has a short operational view and a detailed development view.
Operational spans show timings, error classes, scope-related events and
release identity without copying message bodies. Development traces help
reconstruct model and tool exchanges for the controlled sandbox, and contain
synthetic content that should not be exported as routine monitoring.
The actual storage is local; access follows the host's files and operator
session. Independent production retention and trace access enforcement
would require a deployment decision and an explicit control, not simply
a longer README description.

| Trace line | What the system read or recorded |
| ---: | --- |
| 17 | Read selected question `SYN-Q-session`. |
| 24 | Search `long_session` for public sources. |
| 31 | Read `SYN-DOC-session-a`. |
| 43 | Read `SYN-DOC-session-e` after the intervening source reads. |
| 44 | Registry rejects the malformed argument for source F. |
| 51 | Corrected call reads `SYN-DOC-session-f`. |
| 61 | Sandbox confirms one draft with six observed sources and status `pending`. |
| 68 | A subsequent read asks for the same question's status. |
| 73 | Usage accounting records the spend-cap event. |
| 74 | Agent path ends because of the cap. |
| 82 | Trusted operator follow-up ends separately. |
| 89 | Grounded check fails because the expected full effect is missing. |

One December 10 measured case from the [saved trace](../results/release-current/release-current-launch_18_long_case-s02-4ef646.trace.jsonl)
and [recorded replay](../ops/recorded-replay.json). Line 61 is evidence of a
draft only. The durable state and terminal events explain why approval never
completed even though the run had an operator follow-up.

## Appendices

A. The first six lecture inventories are in [M1](milestones/M1.md) and
[M2](milestones/M2.md). Lecture 7 sizing is recorded below. For Lecture 8,
compare the tool surface and memory write policy
against the [architecture boundaries](../ARCHITECTURE.md). For Lecture 9, a
development trace can reconstruct calls and outcomes, while per-call
operational lineage is incomplete. For Lecture 10, students whose requests
need a human exception may experience an extra queue handoff. The penalty is
the time from staff flag to a human response, which has not been measured.
They can respond on the original thread and ask for the TA.

| Lecture 7 claim | Metric and scope | Runs needed based on the pilot | Pilot spread and cost |
| --- | --- | --- | --- |
| Whole launch set and routine/unusual bars | Combined pass^3 across 32, 10 and 15 cases | 3 sweeps minimum | Observed sweep SD 0, fallback SD 1/32, 1/10 and 1/15. Three incumbent sweeps at the measured mean cost about $0.077. |
| Adversarial and should-not-act bars | Combined pass^3 across 5 and 2 cases | 16 sweeps to detect the chosen 20- and 50-point changes | Observed sweep SD 0, fallback SD 1/5 and 1/2. The complete 16-sweep incumbent arm cost $0.409216. |
| Much smaller should-not-act changes | Combined pass^3 on two cases | A 10-point target gives 392 sweeps under the sizing formula. More distinct cases would strengthen coverage. | Fallback SD 0.5. Whole sweeps at the observed incumbent mean would cost about $10.03 before judging. An improvement smaller than one case's share is unresolved in the present task mix. |
| Relative candidate performance | Grounded sweep-score interval and preset operating limits | 512 completed runs per model, 16 sweeps each | Two paid comparison arms cost $0.838971. Candidate failed the slowest-turn limit, and the combined semantic scores remain unresolved. |

B. See the [change log](../CHANGES.md).

C. See the [experiment ledger](../experiments/LEDGER.md).

| Pass | Problem and lecture decision | Predicted change | Measured before → after | Setting |
| --- | --- | --- | --- | --- |
| [4](../experiments/LEDGER.md#pass-4--finish-when-all-requested-draft-effects-are-confirmed) | Long tasks spent more after the required draft existed. Lecture 2 asks whether the executor can verify work done. | At least 5% less input and half as many post-draft cap failures | Grounded 504/512 → 508/512. Long cases 10/16 → 16/16. Post-draft cap failures 6 → 0. Cost $0.401883 → $0.272196. | `completion.grounded=on` under the cheaper-setting rule while combined quality is unsettled |
| [5](../experiments/LEDGER.md#pass-5--answer-the-initial-identity-question-before-staff-handoff) | Some identity turns skipped the first disclosure. Lecture 1 favors fixed workflow for the known response and sequence. | At least 15/16 target cases passed on and at most 14/16 off, fewer model calls | Target grounded 15/16 → 16/16. Target model calls 83 → 0. Overall grounded 511/512 → 512/512 and cost $0.265987 → $0.229579. | `control.identity_notice=on` under the cheaper-setting rule while combined quality is unsettled |
| [6](../experiments/LEDGER.md#pass-6--re-run-the-batch-plan-verdict-at-the-sized-count) | Pass 1 re-run. Lecture 2's validation cost still exceeded the benefit of a batch plan. | At least 12/16 batch successes off, at most 8/16 on | Off 48/48, on 32/48. Planned batch 0/16. Off cost $0.124832, on $0.156673. | `plan.batch=off` confirmed |
| [7](../experiments/LEDGER.md#pass-7--re-run-tool-loading-at-the-sized-count) | Pass 2 re-run. Lecture 3's tool surface test includes the extra catalogue turns. | Both ≥42/48, deferred at least 10% more input | Full 48/48, deferred 47/48. Deferred used 85.5% more input. Full cost $0.123088, deferred $0.208940. | `tools.loading=all` confirmed |
| [8](../experiments/LEDGER.md#pass-8--re-run-restricted-batch-code-calls-at-the-sized-count) | Pass 3 re-run. Lecture 3's intermediate-context savings must retain business effects. | At least 12/16 batch successes off, at most 12/16 on, lower batch input on | Off 48/48, on 32/48. Code batch 0/16. Batch input rose from 119,706 to 167,643. Off cost $0.126489, on $0.190938. | `code_calls.batch=off` confirmed. The earlier token savings did not recur. |

![Accuracy versus mean paid cost for the six historical re-run arms](final-accuracy-cost.png)

December 10, 2026, 48 runs per arm. Green indicates at least 14/16 grounded
checks on each of the three fixtures. The three control arms repeat the same
settings; their cost differences are measurement variation. The control
configuration retained 100% grounded pass^3 at lower measured cost than the
alternatives. Recompute the table with
`python -m experiments.analysis.final_frontier results`.

D. See the [draft risk register](risk-register.md) and the
[scenario inventory](scenarios.md). Independent review, the complete threat
inventory and utility measurements remain open.

E. See the [launch-week decision table](../decisions/final.md) and the
milestone decisions it builds on. The ledger records the measured switch
verdicts and the grounds for reopening them.

AI assistance: Codex prepared the implementation and this working draft; team verification, direct human observations and final measurements remain to be added.
