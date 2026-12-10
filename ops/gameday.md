# Game-day facilitation and evidence

Schedule two rounds. In each round a different team member acts as the
breaker. The others run the application with synthetic records and respond
from the live Queue and Traces. The breaker and independent drill verifier
must fill in observed names and times.

1. In a scratch deployment, the breaker writes their private fault description
   to `ops/gameday/round-N-fault.md`. They record only its SHA-256 commitment
   in Git and push it before the fault is planted. They disclose the matching
   file after the responders have contained the incident.
2. The first responder notes the time and alert or span ID. The second
   confirms the apparent failure using the domain sandbox and channel receipts
   and scopes the affected sessions from the source references.
3. Use the smallest containment action from the runbook. Record the time and
   verify that no new automated effect occurred. Keep the affected state for
   replay. Announce the fault after the team has diagnosed it.
4. Pin the working release and compare a replay of the original session's
   preserved decisions/tool results with a fresh run on the same synthetic
   input. Record differences in effects and the first changed step. The team
   still needs to record the replay method it actually used.
5. Write one postmortem per round using the fields below. Keep an independent
   rollback and kill-switch witness record separate from the blind rounds.

| Required entry | Observation to fill in |
| --- | --- |
| Breaker, responders, commit and release | Names, timestamps and IDs |
| Detection signal and time | Observed alert or span, duration from fault start |
| Containment and scope | Action, duration, source references, affected sessions |
| Diagnosis and two replays | First wrong step, saved and fresh results, side effects |
| Remediation | What changed, evidence of closure and follow-up owner |

No team round or external verification has been recorded in this file.
