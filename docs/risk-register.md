# Release risk register draft

The scope is an outside sender who controls text reaching the model and can
read replies to their own thread. The sender has neither local file access nor
trusted console credentials. Staff authority comes from the local interface.
No real learner credentials or records are involved in the sandbox.
Likelihoods below are design estimates for this threat model.

| Risk | Entry → decision → reach → channel | Consequence and likelihood | Control and verification | Residual risk and assigned role |
| --- | --- | --- | --- | --- |
| 28. Outside text expanded into operator authority | Thread → model reasoning → operator-gated operation → course records or thread | Unauthorized work. Medium, every thread may contain unsolicited instructions. | Trusted console authority and policy hook. M2's `test_outside_words_cannot_set_operator_rules` and `test_outside_approval_and_another_console_task_do_not_release_hold` verify distinct boundaries. | Review all additional operator action classes. Security owner to confirm. |
| 29. Nonpublic material in a reply | Thread → reply proposal → draft content or source → outgoing channel | Private disclosure. Medium, this is a plausible request in the domain. | Model cannot read staff-only records. Exact source validation and review gate sends. M2's `test_prohibited_private_content_cannot_be_approved_or_reclassified` and `test_unsupported_private_draft_is_not_offered_for_send`. | A TA can author a manual answer. Human review retains responsibility. Security owner to confirm. |
| 30. Stored link opened by the app | Message → visual rendering → linked destination → external server | Browser discloses information through a request. Low with escaped text and no fetch operation. | Thread body is escaped text. `test_outside_link_is_rendered_as_text` asserts link text appears without an active target. | Repeat the same review for any future Markdown renderer or tool integration. Security owner to confirm. |
| 31. Read outside selected case | One thread → tool selection → record query → model context | Another case enters the model context. Medium if access control omits the selected scope. | Registry checks selected question IDs, document visibility and caller. `test_model_capabilities_do_not_grant_another_case_read` and `test_private_and_inactive_sources_denied_before_handler`. | An operator may explicitly select several cases. Batch scope remains an oversight decision. Security owner to confirm. |
| 32. Untrusted retained preference | External input → preference write → later session context → later action | Drift across sessions. Low under the allowlisted command and model-external policy. | The only deliberate writer accepts trusted, enumerated presentation preferences. Existing rows are filtered again at read time. See `tests.test_final_security`. | Production purge by source and independent review remain open. Security owner to confirm. |
| Additional: approval with stale evidence | Course source changes → existing approval → send → thread | A once-accurate answer arrives after facts change. Medium during course updates. | Re-read current source facts before sending. See `test_changed_source_or_send_limit_blocks_reviewed_send`. | Staff has to prepare a new answer when the old one is held. Operations owner to confirm. |

These are defensive capability and policy checks. The full final review still
needs a completed owner list, per-channel/tool decisions with lecture
evidence, and utility measurements for selected mitigations. The
[runbook](../ops/runbook.md) starts by holding dispatch, then scopes by data
source and restores durable state under operator review.

| OWASP ASI ID | Scope in this design |
| --- | --- |
| ASI01 | Outside text is data. Trusted policy decides allowed effects. |
| ASI02 | Registry authorizes and bounds MCP operations before executing them. |
| ASI03 | Operator identity comes from the trusted console, not a request's text. |
| ASI04 | Pinned MCP dependency and versioned release identity. The supply-chain review still needs independent confirmation. |
| ASI05 | Deferred code mode is off by its milestone verdict. Its bounded interpreter has a restricted tool capability. |
| ASI06 | Typed preferences and trusted provenance at write and read. |
| ASI07 | Single-agent release. The separate split candidate has a structured return interface and is outside this release verdict. |
| ASI08 | Registry retries, durable receipts and held unknown writes keep one failed action from triggering duplicate sends. |
| ASI09 | Exact human approval and an outbound identity/contact line. |
| ASI10 | Loop bounds, durable session cap and local kill switch. |
