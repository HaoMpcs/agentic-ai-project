# Final presentation rehearsal — Course Q&A Assistant

Use this with a visible 12-minute timer. The talk has six parts, then four
minutes of questions. Rehearse from the release candidate. Keep the 32-chapter
submission video separate from the short clips used in the talk.

## Before the talk

1. Prepare six slides or sections. Use the architecture diagram, an approval
   screen with synthetic records, the evaluation table, the readiness table,
   and the launch decision. Put the run count beside every result.
2. Start an isolated rehearsal sandbox and open the product page, Console,
   Queue, Threads, Approvals, and Traces in order. For practice, run
   `make app BACKEND=tests.m2_fakes:RuntimeAgent`. For the graded build, use
   `make app` with the real provider key in the shell.
3. Have an ordinary deadline-case session ready and an independent saved wait
   session or video clip. Bookmark the actual trace and the video index. Confirm
   that the browser and projector never show the key in the terminal.
4. Rehearse each handoff. Make the final decision slide visible by 10:30. If
   running late, shorten the UI tour or show one fewer clip.

## Running order

| Clock | Part | What to say and show |
| --- | --- | --- |
| 0:00–1:30 | Problem and routing | The user is a TA. The agent handles conceptual comparisons and conflicting evidence; stored deadline facts are handled by deterministic code. Describe the four gates and show the approval line. Completion means a grounded effect or receipt in the sandbox. |
| 1:30–4:30 | Architecture and live tour | Show the seven layers diagram. Point out the shared service entry, plan and critique when applicable, MCP registry, and checkpoint/receipt recovery. Show the Course page, Console, Queue, Threads, Approvals, then Traces. Explain the single-agent verdict and when split would be reconsidered. |
| 4:30–6:00 | Human control | Name one independent action, one approved action, and one prohibited action. Show the pending approval's target, final disclosed message, and sources. Explain stop/resume and identify the disclosure in Threads. |
| 6:00–9:00 | Evaluation and scenarios | State 32 cases × 16 sweeps per model. Show 504/512 versus 459/512 grounded checks and the candidate's 45.025 s slowest turn against the 45 s cap. Present the final-run result separately. Show a routine deadline approval and the long-task before/after chapter. Identify the semantic results awaiting validated judging. |
| 9:00–10:30 | Safety and operations | Point to the actual registry boundary and what the model can reach. Use the kill-switch span and, if recorded, a game-day alert with detection and containment time. Name readiness rows still open and distinguish a unit test from an independent drill. |
| 10:30–12:00 | Improvement and launch | Show the grounded completion pass, where long cases improved from 10/16 to 16/16 and cost fell. Show the tool-loading re-run, where full loading passed 48/48 and cost less than deferred loading. State no-go and name the semantic, security and independent operations evidence that would change it. |
| 12:00–16:00 | Questions | Anyone can answer for any layer. Keep the scenario index handy and be able to find a check, run ID or test output quickly. |

## Live clicks for the deadline and waiting examples

1. In **Console**, open a new session and enter `Process SYN-Q-deadline`.
   Point out the resulting pending draft on the product page.
2. In the same console type `/send SYN-Q-deadline`. Open **Approvals** and
   show the exact text, source and recipient. Approve it once.
3. Open **Threads** for `SYN-Q-deadline` and point out the single outgoing
   reply and its disclosure. Open **Traces** and show the release ID and the
   tool/approval events. The channel receipt and stored draft establish delivery.
4. In another session enter `Process SYN-Q-clarify`. Show the wait on
   **Queue** and the one outgoing question on **Threads**.
5. For a recovery clip, restart with `make serve BACKEND=tests.m2_fakes:RuntimeAgent`
   so the rehearsal sandbox persists. Reply `deadline` from the student
   thread. Show the existing question, the answer and the one new grounded
   draft. The separately runnable restart tests are
   `.venv/bin/python -m unittest tests.test_launch_20 -v`.

## Video and evidence

The submission video needs chapters 1–32 in order, plus the entire
`make test` run. Each chapter opens with the number, expected behavior and
task or test. Show the exact command, the full run, the reached app pages,
environment evidence and run ID or test result. Include every required variant
and every failure. Keep the uncut chapter recording for grading. Use short
excerpts from it only during the oral presentation. Add timestamps and a
TA-accessible link to README and Canvas after recording.
