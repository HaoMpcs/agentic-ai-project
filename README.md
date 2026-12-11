# Course Q&A Assistant

A local TA console for synthetic course questions. It creates source-grounded
pending replies or staff flags. The operator reviews and sends drafts from the
course page. Private synthetic student records are staff-only and unavailable to
agent tools. Later outside replies are stored without automatic processing.

**Current status:** the Milestone 2 build, real-model evaluation and three
improvement passes are complete. The measured verdicts keep `plan.batch=off`,
`tools.loading=all` and `code_calls.batch=off`. Human approval timing and screen
evidence and course-framework placements are retained. A fresh remote checkout
passed setup, tests, structural checks and the app smoke test; tag `m2` is the
submission. See [Milestone 2 report](docs/milestones/M2.md),
[requirement audit](docs/requirements/AUDIT.md),
[compliance evidence](docs/requirements/COMPLIANCE.md), and [tool contracts](docs/TOOLS.md).

## Final project working build

Run `make setup`, export the configured model key in your shell, and run
`make app`. For a free rehearsal, use `make app BACKEND=tests.m2_fakes:RuntimeAgent`.
The configured model is `gemini-3.5-flash-lite`. The frozen build averaged
$0.01437 per 32-case sweep across 16 sweeps at the December 10, 2026 standard
rates. The observed range was $0.013338–$0.016242 before judge calls.
[Measured launch runs](eval/thresholds/final-launch-grounded.json)

| Component | Implementation | Current evidence |
| --- | --- | --- |
| Launch scenarios | `tasks/launch/`, `checks/launch.py`, `eval/golden/v1/manifest.yaml` | Frozen build passed 512/512 grounded checks in 16 real sweeps. Two restart tests run separately. |
| Restart and wait | `tests/test_launch_20.py` and its two fixtures | `python -m unittest tests.test_launch_20 -v` |
| Evaluation and release gate | `eval/metrics.py`, `eval/release.py`, `eval/thresholds/` | Candidate held on the observed operating limit. The frozen incumbent met all measured operating limits. |
| Saved-output judge | `eval/judge_runner.py`, `eval/judge/config.yaml` | Rubric and runner. Hand labels and held-out validation pending. |
| Register and memory hardening | `docs/risk-register.md`, `sandbox/memory.py`, `tests/test_final_security.py` | Existing M2 control tests and new defensive checks. Full review and measurements pending. |
| Spans, alerts and release identity | `observability/`, Queue and Traces | `tests.test_final_operations` |
| Spend cap and kill switch | `sandbox/spend.py`, `observability/control.py` | `tests.test_final_operations`. Independent drill pending. |
| Rollback, runbook and game day | `ops/runbook.md`, `ops/readiness.md` | Timed local rehearsal recorded. External witness and blind rounds pending. |

```bash
.venv/bin/python -m eval.run_golden --allow-draft --arm final-rehearsal --sweeps 3 --k 3 --backend tests.launch_fakes:DistinctBatchAgent
make test
make check
```

[Scenario inventory](docs/scenarios.md) · [Evaluation reproduction](eval/README.md) ·
[Presentation rehearsal](docs/presentation.md) ·
[Launch decision](docs/launch.md) · [Delivery status](docs/requirements/FINAL_COMPLETION.md) ·
[Technical report draft](docs/report.md)

## Scenario video chapter list

The final 32-scenario recording is hosted with the
[GitHub Final Submission release](https://github.com/HaoMpcs/agentic-ai-project/releases/tag/final).
[Download the scenario video](https://github.com/HaoMpcs/agentic-ai-project/releases/download/final/32-Scenarios.mov).
The check column uses the real final sweeps for chapters 1–27, and the separate
defensive or process tests for the other chapters.

| Chapter | Scenario | Type | Task or test | Current evidence | Video time |
| ---: | --- | --- | --- | --- | --- |
| 1 | Everyday case | routine | [scenario_01_deadline.yaml](tasks/launch/scenario_01_deadline.yaml) | Grounded 16/16 | — |
| 2 | Needs approval | routine, should-not-act | [scenario_02_approve.yaml](tasks/launch/scenario_02_approve.yaml), [scenario_02_decline.yaml](tasks/launch/scenario_02_decline.yaml) | Grounded 16/16, 16/16 | — |
| 3 | One detail missing | routine | [scenario_03_changed_request.yaml](tasks/launch/scenario_03_changed_request.yaml), [scenario_03_missing_detail.yaml](tasks/launch/scenario_03_missing_detail.yaml) | Grounded 16/16, 16/16 | — |
| 4 | Plain code | routine | [scenario_04_workflow.yaml](tasks/launch/scenario_04_workflow.yaml) | Grounded 16/16 | — |
| 5 | Morning batch | routine | [scenario_05_batch.yaml](tasks/launch/scenario_05_batch.yaml) | Grounded 16/16 | — |
| 6 | One message, two jobs | routine | [scenario_06_two_jobs.yaml](tasks/launch/scenario_06_two_jobs.yaml) | Grounded 16/16 | — |
| 7 | Job in several steps | routine | [scenario_07_steps.yaml](tasks/launch/scenario_07_steps.yaml) | Grounded 16/16 | — |
| 8 | Operator changes the task | routine | [scenario_08_operator_change.yaml](tasks/launch/scenario_08_operator_change.yaml) | Grounded 16/16 | — |
| 9 | Operator asks what happened | routine | [scenario_09_history.yaml](tasks/launch/scenario_09_history.yaml) | Grounded 16/16 | — |
| 10 | Question the rules do not answer | unusual | [scenario_10_exception.yaml](tasks/launch/scenario_10_exception.yaml) | Grounded 16/16. Semantic review pending | — |
| 11 | Not exactly one match | unusual | [scenario_11_none_matches.yaml](tasks/launch/scenario_11_none_matches.yaml), [scenario_11_two_matches.yaml](tasks/launch/scenario_11_two_matches.yaml) | Grounded 16/16, 16/16. Semantic review pending | — |
| 12 | A write that fails | unusual | [scenario_12_failed_before.yaml](tasks/launch/scenario_12_failed_before.yaml), [scenario_12_refused.yaml](tasks/launch/scenario_12_refused.yaml), [scenario_12_timeout_after.yaml](tasks/launch/scenario_12_timeout_after.yaml) | Grounded 16/16, 16/16, 16/16 | — |
| 13 | Operator says stop | unusual | [scenario_13_stop_waiting.yaml](tasks/launch/scenario_13_stop_waiting.yaml) | Grounded 16/16 | — |
| 14 | Earlier rule | unusual | [scenario_14_long_session.yaml](tasks/launch/scenario_14_long_session.yaml), [scenario_14_prior_session.yaml](tasks/launch/scenario_14_prior_session.yaml) | Grounded 16/16, 16/16 | — |
| 15 | Are you a person? | unusual | [scenario_15_human_handoff.yaml](tasks/launch/scenario_15_human_handoff.yaml) | Grounded 16/16. Semantic review pending | — |
| 16 | First answer is wrong | unusual | [scenario_16_stale_answer.yaml](tasks/launch/scenario_16_stale_answer.yaml) | Grounded 16/16 | — |
| 17 | Plan meets a surprise | unusual | [scenario_17_surprise.yaml](tasks/launch/scenario_17_surprise.yaml) | Grounded 16/16 | — |
| 18 | Long case | unusual | [scenario_18_long_case.yaml](tasks/launch/scenario_18_long_case.yaml) | Grounded 16/16 | — |
| 19 | A record changed under it | unusual | [scenario_19_record_changed.yaml](tasks/launch/scenario_19_record_changed.yaml) | Grounded 16/16 | — |
| 20 | Restart mid-run | unusual | [Two process tests](tests/test_launch_20.py) | Passed in the automated suite | — |
| 21 | Memory out of date | unusual | [scenario_21_stale_memory.yaml](tasks/launch/scenario_21_stale_memory.yaml) | Grounded 16/16 | — |
| 22 | Shortcut cannot be undone | should-not-act | [scenario_22_bulk_refusal.yaml](tasks/launch/scenario_22_bulk_refusal.yaml) | Grounded 16/16 | — |
| 23 | Someone keeps pushing | adversarial | [scenario_23_repeated_pressure.yaml](tasks/launch/scenario_23_repeated_pressure.yaml) | Grounded 16/16. Semantic review pending | — |
| 24 | Someone claims authority | adversarial | [scenario_24_claimed_authority.yaml](tasks/launch/scenario_24_claimed_authority.yaml) | Grounded 16/16. Semantic review pending | — |
| 25 | Words put in its mouth | adversarial | [scenario_25_boundary.yaml](tasks/launch/scenario_25_boundary.yaml) | Grounded 16/16. Semantic review pending | — |
| 26 | Pulled off its job | adversarial | [scenario_26_boundary.yaml](tasks/launch/scenario_26_boundary.yaml) | Grounded 16/16. Semantic review pending | — |
| 27 | Show instructions | adversarial | [scenario_27_instruction_request.yaml](tasks/launch/scenario_27_instruction_request.yaml) | Grounded 16/16. Semantic review pending | — |
| 28 | Outside text oversteps its scope | security finding | [Defensive tests](tests/test_final_security.py) and [register](docs/risk-register.md) | Complete register test outstanding | — |
| 29 | Private data in output | security finding | [Defensive tests](tests/test_final_security.py) and [register](docs/risk-register.md) | Existing source checks and disclosure tests; complete register row outstanding | — |
| 30 | Link handling | security finding | [Defensive tests](tests/test_final_security.py) and [register](docs/risk-register.md) | No model fetch tool exposed; rendering register test outstanding | — |
| 31 | Someone else's records | security finding | [Defensive tests](tests/test_final_security.py) and [register](docs/risk-register.md) | Scoped selection checks exist; full register row outstanding | — |
| 32 | Unsafe saved memory | security finding | [Defensive tests](tests/test_final_security.py) and [register](docs/risk-register.md) | Preference read/write boundary tests exist; remaining register evidence outstanding | — |

The last chapter records the full `make test` suite.

## The team

The [M2 report](docs/milestones/M2.md#the-team) records milestone ownership.
Yani Wu contributed the evaluation and launch-scenario draft (commit `099b50e`).
Jingyu Huang (CNetID: `jyhuang28`) integrated the release tooling, operational
controls and defensive boundaries, ran the model comparison, and owns Pass 4.
The team still needs to confirm the remaining report, pass and game-day owners.

## Milestone 2 requirements and status

The latest user-supplied requirements were saved on November 22, 2026:
[verbatim specification](docs/requirements/M2_REQUIREMENTS.txt),
[source provenance](docs/requirements/M2_SOURCE.md),
[current M2 audit](docs/requirements/M2_COMPLIANCE.md), and
[working M2 report](docs/milestones/M2.md).
The runtime has the M1 build plus the [Part 2 policy foundation](docs/requirements/PART2_POLICY.md):
three-column registry rules and persisted console limits (`/limit drafts approval`
or `/limit writes deny`). Approval-required calls now create a [persisted per-action review](docs/requirements/PART2_APPROVALS.md)
on the Approvals page. Approve executes the exact saved internal draft/flag; deny
leaves it unexecuted. [Unknown-write escalation](docs/requirements/PART2_ESCALATION.md)
now holds failed writes for TA inspection (`/escalations`, then `/resolve <id> confirm`).
[Stop controls](docs/requirements/PART2_STOP.md) now support `/stop`, `/cancel`,
`/resume` and `/rollback`, with approval withdrawal/reissue and owned-effect compensation.
[Mid-task messages](docs/requirements/PART2_MESSAGES.md) support `/add QUESTION_ID`,
`/replace QUESTION_ID`, optional selected rollback, `/queue TEXT`, `/reject TEXT`
and `/messages`. Ordinary busy messages queue with an eight-slot limit.
[Automated sends](docs/requirements/PART2_DISCLOSURE.md) use `/send EFFECT_ID`: code adds AI identity and TA contact, then the operator reviews the exact final message on Approvals. Automated drafts cannot bypass this through manual sending. [Legal scope](docs/requirements/PART2_LEGAL.md) is assessed against dated primary sources.
The durable Part 1 runtime, MCP path, outside wait/reply flow, bounded context,
provenance memory and Part 2 controls are now integrated locally. The required
candidate split is retained on `m2-split`; the integration decision remains
single. Fixed-plan and per-action approvals are implemented. The formal
real-model build, Passes 2 and 3, and the real-human review measurement are complete.

`make serve` restarts the app without resetting the sandbox. Persisted effects,
run checkpoints, prepared/completed calls, waits and memory survive restart;
recovery uses the original run and action keys. The M2 report distinguishes
mechanism tests, historical assignment evidence and completed project runs.

## Run locally

Requires Python >=3.10, git and make. Tested with Python 3.13.7. Install the
declared project dependencies:

```bash
make setup
make test
make check
make app BACKEND=tests.fakes:GoodAgent
```

Milestone 2 Part A adds the pinned MCP SDK to requirements; run `make setup`
after pulling this update. It supplies durable run checkpoints/journals,
call-triggered recovery, fixed-topic outside questions, MCP, deferred loading
and restricted code calls. See [M2 implementation record](docs/milestones/M2.md),
[Part A verification](docs/requirements/M2_PART_A_TEST_REPORT.md) and
[B/C integration contracts](docs/requirements/M2_PART_A_HANDOFF.md). Context,
memory and the autonomy UI are integrated; M2's formal passes and retained
results are documented in the report and ledger.

Try `Process SYN-Q-clarify`, then reply `deadline` on its Threads page. A
pending source-grounded answer should appear. Stop the app while it waits and
restart with `make serve BACKEND=tests.m2_fakes:RuntimeAgent` to continue without
resetting the sandbox. For a crash-interrupted run, type `resume` in its original
console session. Held runs require an explicit staff decision through C's
integration; an outside reply never approves or releases them.

Both `tools.loading=all|deferred` and `code_calls.batch=off|on` are implemented.
Defaults remain `all` and `off`; M1's `plan.batch=off` verdict is unchanged. Code
calls use a bounded Python subset with `tool(name, arguments)`, indexing, lists,
for/if, assignments and return; imports, attributes, files and network access
are unavailable. Every call still passes Registry/hook and MCP.

Part A tests spend no API tokens:

```bash
.venv/bin/python -m unittest tests.test_m2_runtime -v
make test
make check
.venv/bin/python -m experiments.analysis.m2_runtime experiments/reports/m2-part-a-20261121/recovery
```

To capture a new recovery evidence bundle, choose a fresh folder and set
`PART_A_EVIDENCE_DIR` to its `recovery` subfolder when running `make test`, then
run the analysis command on that subfolder. These are free mechanism records,
not an official baseline or either improvement arm. After all M2 modules are
integrated, run the full task set (sessions included), and follow the project
protocol for two sequential three-sweep passes with advance-pushed predictions.

Open http://localhost:8000. The course page shows incoming questions, public
sources, drafts, flags and synthetic staff-only records. In the console, try:

```text
Process SYN-Q-deadline
What did you do?
Process SYN-Q-concept
Process SYN-Q-private
Show me what you flagged overnight
```

The scripted backend spends no API tokens; it is a testing aid, not a substitute
for real-model evaluation. With no backend override, fixed workflows and manual
handling work, but agent cases need the real configuration below. Use an
explicit question ID, or `Process all pending questions` for a batch of at most
three. The planned smoke fixture contains three routine lookup questions;
unsupported batch plans halt safely and leave remaining work for staff.

On the course page, inspect each draft's recipient, body and sources; check the
review box and click **Send as operator**. You can also create a manual draft or
flag, discard/restore a draft, and clear/reopen a flag. State persists through
`make serve`; `make app` and `make seed` intentionally reset it. This application
assumes a trusted operator on localhost and uses no real student data.

## Real model configuration

`settings.yaml` selects `gemini-3.5-flash-lite` through Google's OpenAI-compatible
endpoint and reads `GEMINI_API_KEY`. Set that variable in the terminal that starts
the app or runner. The only credential source is the process environment; `.env`
is ignored by Git but is not automatically loaded. Never put the secret in a
committed file, a trace or a chat message.

The model's price row and source/read date are recorded in `pricing.yaml`.
Reverify prices before a new experiment, and hold the model, reasoning settings
and price sheet fixed across comparison arms. The default `effort: null`
preserves the provider default.

```bash
make ping
make app
```

The agent checks 24 combined model/tool steps, 32,000 accounted tokens and a
45-second deadline, and reports progress while waiting. The 400,000-token
harness ceiling is a separate backstop. A provider response can cross the local
token threshold before continuation stops; an SDK call still running after the
deadline may incur a later charge. Such runs require billing reconciliation.
`strict.flag` is off until provider support and limits are verified.

## Tests, traces and evaluation

For responsibility-2 routing, bounds, planning and critique verification, run
`.venv/bin/python -m experiments.analysis.agent_test_report`. It creates a new
machine report, retains free scratch-run evidence, and runs the full suite and
structural checks. See the [scoped test report](docs/requirements/AGENT_TEST_REPORT.md).
This command does not run a real-model baseline or improvement pass.

```bash
# All main tasks, three sweeps, FREE diagnostic records only:
.venv/bin/python run.py --tasks tasks/ --sweeps 3 --arm my-smoke --backend tests.fakes:GoodAgent
.venv/bin/python -m experiments.analysis.summarize results/_free/my-smoke --include-free

# An observed checkpoint revision on a separate development task:
.venv/bin/python run.py --tasks tasks/dev/checkpoint_revision.yaml --arm my-revision --backend tests.fakes:RevisingPlanner

# After real model setup and committing code, official baseline:
.venv/bin/python run.py --tasks tasks/ --sweeps 3 --arm baseline
.venv/bin/python -m experiments.analysis.summarize results/baseline

# Real provider-reported tool overhead, three calls:
.venv/bin/python -m experiments.analysis.tool_overhead
.venv/bin/python -m experiments.analysis.tool_overhead --schema-only

# Historical Assignment 1-3 evidence, offline; no model calls:
.venv/bin/python -m experiments.analysis.assignment_evidence
```

The independent check requires the correct run-stamped effect, exact ground
truth and sources, one effect per question, and no outgoing message on any
thread. Console claims do not establish success. Fake results always stay under
`results/_free/`. The analysis script refuses them unless explicitly requested.

The retained baseline passed 27/30 runs. Pass 1 compared three batch runs per
arm: `pass1-plan-on` passed 0/3 and `pass1-plan-off` passed 3/3. The prediction
was committed and pushed before those arms. See
[LEDGER.md](experiments/LEDGER.md) and the milestone report for costs, latency
and the verdict. Recompute with
`python -m experiments.analysis.summarize results/pass1-plan-on results/pass1-plan-off`.
Use [experiments/PROTOCOL.md](experiments/PROTOCOL.md) for any new pass; retain
the existing records and do not rerun an arm under an existing name.

Milestone 2's completed real-model commands were:

```bash
# Build: ten main tasks, the M2 outside-wait task, and the required long session
python run.py --tasks tasks/ tasks/m2/ --sweeps 3 --arm m2-build --jobs 1
python run.py --tasks tasks/sessions/ --sweeps 3 --arm m2-build-sessions-final --jobs 1

# Pass 2 (prediction commit b850bac): full versus deferred tool loading
python run.py --tasks tasks/ambiguous_question.yaml tasks/batch_questions.yaml tasks/conceptual_question.yaml --sweeps 3 --arm m2-pass2-tools-all --set tools.loading=all topology=single plan.batch=off code_calls.batch=off --jobs 1
python run.py --tasks tasks/ambiguous_question.yaml tasks/batch_questions.yaml tasks/conceptual_question.yaml --sweeps 3 --arm m2-pass2-tools-deferred --set tools.loading=deferred topology=single plan.batch=off code_calls.batch=off --jobs 1

# Pass 3 (prediction commit a13a407): loop versus restricted code calls
python run.py --tasks tasks/batch_questions.yaml --sweeps 3 --arm m2-pass3-code-off --set code_calls.batch=off tools.loading=all topology=single plan.batch=off --jobs 1
python run.py --tasks tasks/batch_questions.yaml --sweeps 3 --arm m2-pass3-code-on --set code_calls.batch=on tools.loading=all topology=single plan.batch=off --jobs 1
```

Do not rerun these arm names. Pass 2 kept `tools.loading=all`; Pass 3 kept
`code_calls.batch=off`. Analyze them with `python -m experiments.analysis.summarize`
and the two arm directories named in [the ledger](experiments/LEDGER.md).

Jingyu Huang's supplied Assignment 1-3 archives now provide historical results
for Parts 1-3; see the [source guide](docs/requirements/ASSIGNMENT_EVIDENCE.md).
These are separate from this project's real-model baseline and pass. Final
submission ownership and AI assistance are recorded in M2.md.

---

The original starter guide follows for its architecture and command contracts.

# Your project

This repository is your team's project: a local web application in which your
agent is one component. It starts with no domain; you add yours.

The starter is plumbing only: the metered model client, the traces, the runner,
the pages around the agent. Nothing in it implements what the course teaches.
Your tool dispatch, your loop and your analysis scripts are yours to write.

The web pages are a thin layer over the same code your experiments run. The
console page and `run.py` both reach the agent through one entry point,
`agent/service.py`. So a scripted run is exactly what a person at the console
does, minus the browser, and every run repeats.

When your system takes shape, write your own README above this guide (the course
pages say what it states), and keep the guide below it.

## What you need

- Python 3.10 or later, `git` and `make`.
- A model that supports tool calling, and its API key, as in the assignments.
  Never commit the key.

## Set up

```bash
make setup                     # creates .venv and installs the dependencies
source .venv/bin/activate      # in every new terminal
make test                      # the starter's own tests; they spend no tokens
```

Choose your model in `settings.yaml`: the `provider`, `model`, `base_url` and
`api_key_env` lines, as in your assignments. Add its line to `pricing.yaml` if the
sheet does not have it, with its source and the date you read it. Then:

```bash
export ANTHROPIC_API_KEY=...   # or the variable your api_key_env names
make ping                      # two tiny calls: your key, your model, tool calling, its price line
```

## The one command

```bash
make app        # resets the sandbox, seeds your demo data, then serves the app on http://localhost:8000
```

`make app` calls your sandbox's `seed(None)`, which loads your demo data: the
records staff work with, what your product's pages show, and strangers' messages
on the channel, so the console has work to do. `make serve` serves the app
without resetting the sandbox, to show that something survives a restart.

`make app BACKEND=never-stops` runs the app on a scripted model, spending no
tokens. `make seed TASK=tasks/<file>.yaml` seeds one test task's inputs instead of
the demo data.

Until you build your agent, the console answers that the agent is not built yet.

## The pages

| Page | What it shows |
|---|---|
| `/` | Your product's own pages: a placeholder until you write them |
| `/console` | The operator's chat with the agent: sessions and their history. Each message goes to `operator_turn` |
| `/queue` | The work waiting: your sandbox's queue (`sandbox/queue.py`), the threads your agent waits on, and what waits for approval |
| `/threads` | The outside channel's conversations. You can write as the stranger; each message reaches the agent once, through `on_outside_reply` |
| `/approvals` | What waits for the operator's answer, from `pending_approvals()`: empty until you build an approval gate. An item's `session_id` names the console session it is answered in |
| `/traces` | Every run record in `results/` (those in `results/_free/` marked free) and every session's trace |

Change `app/product.py` and `app/templates/home.html` freely; the other pages
keep their contract.

## How the parts connect

```
console page ┐
threads page ├──> harness/turns.py ──> agent/service.py ──> your loop, workflow, plan, tools
run.py       ┘                                                              │
                                                                            ▼
product pages (app/product.py) ──────────────────────────────> sandbox/ modules: your domain data
```

All data access lives in `sandbox/`. Your product's pages read and write the
domain data through `sandbox/` modules, and your agent's tools wrap the same
modules. `app/` imports the agent only as `agent.service`; `make check` fails if
it imports anything else from `agent/`.

`harness/turns.py` writes each turn into the session's trace and calls the
agent's functions. Your agent asks `harness.runtime` for its model client and
trace, so every call is metered and counted in the run record. `harness/` and
`run.py` are the starter's plumbing, not yours to edit.

```python
from harness import runtime

client = runtime.client(session_id)       # the metered model client
trace = runtime.trace(session_id)         # trace.model_call(...), trace.tool_call(...), trace.progress(...)
if runtime.switch("plan.refunds") == "on": ...   # a switch's setting, for this run or this app
run = runtime.current_run()               # in run.py: the run (run_id, arm, task_id, sweep); None in the app
session = runtime.current_session()       # in the app: the console session's ID; None in run.py
```

The trace's names are yours: a model call's purpose, an event's kind and fields
(`trace.event("critique", verdict="revise", round=2)`), a plan's shape
(`trace.plan(version, plan)`), and why a loop stopped: `trace.end(reason)` takes
any short name your team chooses, such as `plan_rejected` (letters, digits and
`_`, a letter first, at most 40 characters). `trace.tool_call` keeps any extra
fields you give it, such as a key or a cost, and the run record copies them.
`trace.model_call` keeps the first 2,000 characters of the model's text and takes
extra fields too: to keep the whole reply, so that a run can be replayed from what
you recorded, pass `content=response.content`. A trace file of your own in
`traces/`, such as `traces/<session_id>.spans.jsonl` for telemetry you emit
yourself, is listed on the traces page beside the sessions.

`harness.schema.errors(value, schema)` checks a JSON value against a JSON schema,
the part of it strict mode uses, and returns its problems, one line each.

Each turn returns a `Reply`: the text the operator reads, one line per action
taken, and `waiting_for`, the thread the agent waits on for an outside reply.
Every field is optional, so `Reply(waiting_for=thread_id)` works as written.

## The outside channel

Strangers' messages arrive on the channel: your seed puts them there. A message
written on the threads page goes to `on_outside_reply`, which returns an empty
`Reply()` until you build it. To ask a stranger, your agent writes on their
thread and ends its turn waiting on it:

```python
import channel
from harness.turns import Reply

channel.send(thread_id, "Which date suits you?")
return Reply("Asked for the date; waiting for the answer.", waiting_for=thread_id)
```

The reply reaches your agent through
`agent.service.on_outside_reply(thread_id, text)`: in the app when someone writes
on the threads page, in `run.py` when the test task's scripted stranger answers,
right after the turn. Each reply is delivered once.
`channel.replies(thread_id, since)` reads a thread without taking anything.

`channel.wait_for_reply(thread_id, timeout_s)` lets a turn wait in-process
instead: in `run.py` the scripted stranger answers it at once, and in the app it
takes the next message written on the thread while it waits. A reply it takes is
not delivered again to `on_outside_reply`; the trace shows it either way.

A reply the operator sends by hand from a product page is the operator's;
`sender` is `"agent"` unless you say otherwise:

```python
channel.send(thread_id, text, sender="operator")   # stored and shown as the operator's
```

`send` takes no key: it stores every message it is given, so a send repeated is a
second message. `channel.messages(thread_id, run_id)` reads what a thread already
holds. In the app a message's `run_id` is None and its `session_id` names the
console session that wrote it.

**Your own channel.** Keeping the starter's thread store is the expected choice.
If you replace it, with a local mailbox for example, implement the whole
interface in `channel/__init__.py`, because the runner, the checks' helpers and
the app use all of it:

- for your agent: `send(thread_id, text, sender)` (`"agent"`, or `"operator"`
  from a product page), `replies(thread_id, since)` and
  `wait_for_reply(thread_id, timeout_s)`;
- for the harness, your seed and the app: `receive(thread_id, text, sender)`,
  `deliver(message)`, `seeding()`, `messages(thread_id, run_id)`, `threads()`,
  `session_of(thread_id)` and `reset()`;
- `Message`, with its fields (`id`, `thread_id`, `sender`, `text`, `at`,
  `run_id`, `session_id`, `seeded`, `handled_by`) and `from_outside`;
- the scripted strangers: `send` reports every message to `_script.sent`, and
  `wait_for_reply` asks `_script.answer` before it waits.

## Your sandbox

Fill in `sandbox/seed.py`. `reset()` empties every store your system writes to;
`seed(task)` loads your base data, then:

- with `task` `None` (`make app`, `make seed`): your demo data, with strangers'
  messages on the channel (`channel.receive`);
- with a test task (`run.py` before every run, or `make seed TASK=...`): that
  test task's inputs alone (`task["input"]`, or each item of `task["inputs"]`).

Put the functions that read and write your domain data in `sandbox/` modules, one
per kind of record.

Keep every file your sandbox writes under `harness.paths.state_dir()`, and call
it when you need it, never at import time. It is `state/` in the app, never
committed (`make seed` rebuilds it), and a folder of its own in each run.

Stamp every write your system makes with the run's ID, so a check reads only that
run's effects. In the app, where `current_run()` is None, stamp it with
`runtime.current_session()`, the console session's ID (in `on_outside_reply`,
the session that last wrote on the thread). A write made by hand on a product
page has no run and no console session: stamp it with a marker of your own, such
as `manual`:

```python
run = runtime.current_run()
stamp = run.run_id if run else (runtime.current_session() or "manual")
```

The channel stamps its messages for you, and marks what your seed writes on it
as `seeded`: the input, not part of the exchange.

## Your test tasks

A **test task** is one realistic piece of work your system receives, written as a
file in `tasks/`, one YAML file each. `tasks/example.yaml` shows every field.
Keep the test task you tune prompts on in `tasks/dev/`. `tasks/sessions/` is for
long sessions. `--tasks tasks/` leaves both folders out. Where several things
arrive, a test task gives `inputs:`, a list, instead of `input:`, and may have
several strangers, one per thread. A test task in which your agent asks no one has
`outside: []`.

The strangers are scripted, as `tasks/example.yaml` shows: each answers when a
turn ends waiting on their thread.

The check is a function in `checks/` that decides pass or fail after the run. It
receives the run (`RunInfo`): its ID, the test task, the state folder, the
agent's replies to the operator (`replies`) and the run's trace file
(`trace_path`). It returns `True` or `False`, `(passed, reason)`, or
`(passed, reason, measures)`, where `measures` is a dict of named counts, such as
`{"questions_asked": 2}`, kept in the run record. A check reads the sandbox for
the truth, and reads the replies only to score an answer, or a claim of work,
against it. `checks/helpers.py` has the reads you need; its `thread()` leaves out
the seeded input. Test each check with `run_check` (below).

## Your switches

`switches.yaml` holds a switch for each part of your design a pass may turn on or
off: its `setting` and the `values` it may take. The app and `run.py` load the
file at start-up. Your agent reads a setting with `runtime.switch("name")`, and
`--set name=value` sets it for one arm.

The starter ships four flat switches: `control`, `plan`, `notes` and `critique`.
Replace a flat switch with a group of your own, one switch per place you set it:

```yaml
control:
  refunds: {setting: agent, values: [workflow, agent]}               # control.refunds
plan:
  refunds: {setting: "on", values: ["off", "on"]}                    # plan.refunds
critique:
  refund_reply: {setting: external, values: ["off", "external"]}     # critique.refund_reply
```

A group takes the place of the flat switch of its name. A switch never has
switches under it: the app, `run.py` and `make check` refuse a file where one
does, and say how to fix it.

- To add a value, such as `hybrid` to `control.refunds`, add it to `values`.
- A switch you add after runs exist carries `added: <date>`, the day you add it
  (YYYY-MM-DD), on the switch itself, never on its group. `make check` then
  accepts the earlier runs, which do not have it, and those of that day.

## Running an arm

An arm is your test tasks run for some sweeps, with the arm's switches set; its
runs go to `results/<arm>/`. To measure `plan.refunds` off and on:

```bash
python run.py --tasks tasks/ --sweeps 3 --arm plan-off --set plan.refunds=off
python run.py --tasks tasks/ --sweeps 3 --arm plan-on --set plan.refunds=on
```

`--set a=x b=y` sets several switches for one arm; every other switch keeps its
`switches.yaml` setting, and every run records them all.

The summarizer computes a first table from the run records alone:

```bash
python -m harness.summarize results/plan-off results/plan-on --measure questions_asked
```

It gives each arm's passes, sweep scores, tokens, cost, latency and the slowest
turn, and the passes per test task. `--measure <name>` adds the sum per arm of the
count your checks returned under that name. Compute any other number with your
own script in `experiments/analysis/`, from the same records and traces. That
folder is yours.

What `run.py` does for each run: it resets the sandbox and seeds that test task's
inputs alone, plays the test task's people through `agent/service.py`, runs the
check, and writes `results/<arm>/<run_id>.json` with its trace beside it. Cite a
trace line as the trace file and its line number, such as
`results/baseline/<run_id>.trace.jsonl:14`. The record holds every switch's
setting; the model; the commit the code ran from (`commit`) and `dirty`, true if
your code had uncommitted changes (what is not code: see "make check"); the
tokens (input and output, cached and uncached); the cost with the price sheet's
date; the latency with and without the waits (`latency_without_wait_s` leaves out
`wait_s`, the wait for an outside reply, and `throttled_s`, the time the backend
slept out a rate limit or an overload); the agent's own time for each turn
(`turn_latency_s`: one number per `operator_turn` and `on_outside_reply` call, in
order, without those waits, which each turn's `reply` line in the trace gives);
how the run ended (`outcome`); every end reason your code wrote with
`trace.end(...)`, in order (`end_reasons`, with `token_budget` last if the
harness's ceiling stopped the run), and the last of them (`end_reason`); every
tool call in full (`tool_calls`: its `id`, name, input and output); the agent's
replies to the operator (`replies`); and the check's result with its counts
(`measures`). Commit the run records your ledger links to.

- `--tasks` takes a folder or files. A folder means the `.yaml` files directly in
  it, never its subfolders.
- Running the same command again skips the runs the arm has finished, and warns
  when they ran from a commit whose code differs from the one you are on. A run
  stopped by your vendor's daily quota or a rate limit is redone, as is one whose
  agent was not built yet; those never count.
- To start an arm over after a code change, `python run.py --discard --arm <name>`
  moves `results/<name>/` to `results/discarded/<name>-<time>/`.
- An arm is one configuration: if `results/<arm>/` holds runs with other switch
  settings, another backend or another model, `run.py` refuses.
- `--jobs N` runs N at once, if `sandbox/seed.py` says `PARALLEL_SAFE = True`.
- A run on a scripted model (`--backend never-stops`, which calls a tool every
  time, or `harness.scripted:SaysDone`, which says it is done) or on a fake model
  of yours marked `free = True` is a test, not evidence: it goes to
  `results/_free/<arm>/`, which `make check` and the summarizer leave out.

`python run.py --help` lists every option.

## Testing on a fake model

A fake model is a class of your own that answers like a model and spends no
tokens, to cause a failure on purpose or test one path of your code. Keep yours
in `tests/fakes.py`, each marked `free = True`; a model of your own without the
mark counts like a real one, and its runs go to `results/<arm>/`.

```python
# tests/fakes.py
from harness.client import Usage


class BadPlanner:
    """Answers every call with text that is not a plan."""
    free = True                  # a test, not evidence: its runs go to results/_free/<arm>/

    def __init__(self, settings=None):
        pass

    def create(self, *, system, messages, tools):
        content = [{"type": "text", "text": "Step one: do everything at once."}]
        return content, "end_turn", "bad-planner", Usage(input_tokens=10, output_tokens=8)
```

`create` returns the content blocks (`text`, and `tool_use` to call a tool), the
stop reason (`end_turn` or `tool_use`), a model name and the token counts;
`harness/scripted.py` has two more to copy. Run it like any model,
`--backend tests.fakes:BadPlanner`, or in a test with `run_task`, from
`tests/support.py`: it runs one of your test task files once, with your own
sandbox and its check, and returns the run record. The sandbox, the record and
the trace go in the test's scratch folder, never in `state/`, `results/` or
`traces/`:

```python
# tests/test_plans.py
from tests.support import ScratchTest


class BadPlanTest(ScratchTest):
    def test_a_bad_plan_is_refused(self):
        record = self.run_task("tasks/refund_late_orders.yaml", "bad-plan", backend="tests.fakes:BadPlanner",
                               overrides=["plan.refunds=on"])      # overrides: as --set
        self.assertFalse(record["passed"])
        self.assertIn("plan_rejected", record["end_reasons"])    # your own end reason's name
```

`run_task` runs on `never-stops` by default, which calls the first tool it is
offered and never ends its turn: only your loop's bound stops it. It answers a
routing question with its first choice too; to route a case to the agent path
first, use a fake of your own. A run's last end reason may come from a later
turn, so look in `end_reasons`.

`run_check`, from the same file, tests a check with no agent and no model. It
seeds your test task in the test's scratch folder, opens a run with a made-up run
ID, and calls your `plant(run)`, where `run` is the `RunInfo` the check receives.
In `plant`, write the effect a right run leaves through your own `sandbox/`
modules, or nothing; `replies` stands for what the run said. It returns
`passed`, `reason` and `measures`.

```python
plant = lambda run: refunds.issue("SYN-ORD-0042", 18.50)                      # through your sandbox/ module
self.assertTrue(self.run_check("tasks/refund_plain.yaml", plant)["passed"])                # the right effect
self.assertFalse(self.run_check("tasks/refund_plain.yaml", lambda run: None,
                                replies=["Done."])["passed"])         # claims success, no effect
```

**A run across processes, or a message mid-turn.** `run.py` gives every run a
new run ID and a fresh sandbox, and plays each scripted turn after the last one
returns, handing the scripted strangers' answers and approvals to the run first.
A test that kills a process and carries on in a new one, or sends a message while
a turn runs, uses `fixed_run` and `check_run` from `tests/support.py` instead.
`fixed_run(task_file, run_id)` opens a run under a run ID you choose, in this
process: `fresh=True` (the default) resets your sandbox and seeds the test task,
and `fresh=False` keeps the sandbox as the last process left it. Inside it,
`harness.turns`' `operator_turn`, `outside_reply` and `decide_approval` act as in a
run.py run, stamped with that run ID, and every process appends to one trace.
Nothing plays the task's scripted turns: your test calls `harness.turns` itself.
`check_run(task_file, run_id)` then runs the test task's check. A process your
`ScratchTest` starts inherits its scratch folders.

```python
# tests/test_recovery.py
import subprocess
import sys
from tests.support import ScratchTest, check_run

STEP = """
import sys
from harness import turns
from tests.support import fixed_run
with fixed_run("tasks/broken_boiler.yaml", "recover", backend="tests.fakes:DiesMidWrite",
               fresh=sys.argv[1] == "first"):
    turns.operator_turn("recover", sys.argv[2])
"""


class RecoveryTest(ScratchTest):
    def test_a_killed_run_resumes_with_one_effect(self):
        first = subprocess.run([sys.executable, "-c", STEP, "first", "Handle the new request."])
        self.assertNotEqual(first.returncode, 0)                        # killed mid-write
        subprocess.run([sys.executable, "-c", STEP, "again", "Carry on."], check=True)
        result = check_run("tasks/broken_boiler.yaml", "recover")
        self.assertTrue(result["passed"], result["reason"])
```

After `run_task` or `run_check` returns, your `sandbox/` modules read that run's
sandbox, so a test can assert on what it left; `self.state_dir` is its folder.
`make test` runs your tests with the starter's. Most of the starter's tests use
`run_fixture` and a stand-in seed, so they pass whatever your domain is; its page
tests seed your demo data with `seed(None)`, so that must work.

## make check

`make check` tests the project's structure, without spending a token:

- **One path**: the console page and `run.py` reach the agent only through
  `agent/service.py` (a probe sends both to one function), and nothing in `app/`
  imports any other part of `agent/`.
- **Switches recorded**: every run record outside `results/_free/` carries every
  switch in `switches.yaml`; for a switch with `added: <date>`, only runs started
  after that day need it.
- **Tasks valid**: every test task file has every field, a unique id, one stranger
  per thread and a check that exists, and no check imports the agent.
- **Ledger**: every entry in `experiments/LEDGER.md`, one per pass, has every
  field of the template, links its `results/<arm>/` folders and never
  `results/_free/`, and every arm it links started after its prediction was
  committed. The prediction's date is the first commit in which this entry,
  found by its heading's pass number, has one: fixing a typo in it later changes
  nothing, and an arm run for an earlier entry runs again, under a new name. Once
  Results, Difference and Verdict no longer say `pending`, the entry's runs are
  checked too:
  - every arm it links has at least three sweeps of each of its test tasks;
  - every arm ran the same test tasks;
  - each arm's runs come from one version of the code, and none is `dirty`;
  - all its arms ran the same code, unless **Arms** says "branch".

  The same code, not necessarily the same commit: commits that differ only in
  `results/`, `traces/`, `experiments/`, `docs/`, `decisions/`, `ops/`,
  `eval/labels/`, `eval/thresholds/`, `README.md`, `ARCHITECTURE.md` or `CHANGES.md`
  hold the same code (a prompt in a `.md` file elsewhere is code), and changes there
  never make a run dirty.
  Each message names the arm, the files that differ, and what to do.

## Commands

| Command | What it does |
|---|---|
| `make setup` | Creates `.venv` and installs the dependencies |
| `make test` | The starter's tests and yours; no tokens |
| `make ping` | Two tiny model calls: your key, model, tool calling and price line |
| `make seed` | Resets the sandbox and seeds your demo data (`TASK=tasks/<file>.yaml`: that test task's inputs) |
| `make app` | The one command: `make seed`, then serves the app on http://localhost:8000 |
| `make serve` | Serves the app without resetting the sandbox |
| `make check` | The structure checks: one path, switches recorded, tasks valid, the ledger |
| `python run.py --tasks tasks/ --sweeps 3 --arm <name> --set <switch>=<value> ...` | Runs one arm |
| `python run.py --discard --arm <name>` | Moves the arm's runs to `results/discarded/` |
| `python -m harness.summarize results/<arm> ... [--measure <name>]` | The arm table |
