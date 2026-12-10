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

The controls below are mapped against the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/), read December 10, 2026. The mapping describes this project’s sandbox boundaries.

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

## Trust and channel inventory

| Crossing | Outside-controlled input | Private data allowed to cross | Visible effect and audience | Undo or containment |
| --- | --- | --- | --- | --- |
| Student thread to service | Student body and selected thread input | The selected thread's text. Other students' grades and submissions stay outside model tools. | Responses and supported fixed clarification, visible to that thread's participant | Suspend dispatch and read the exact thread receipt. A published reply cannot be recalled. |
| Trusted console to service | Staff task text. Student text may appear as quoted evidence. | Staff-only context remains with the console and its own record role. | Command result, Queue and approvals visible to the operator | Cancel or stop a held task. Reissue an approval after scope changes. |
| Model to registry, and registry result to model | Model-selected operation and derived arguments. Returned document content is treated as data. | Scoped question metadata, public sources and the selected thread | Synthetic reads, drafts and flags. Drafts remain internal until separately approved. | Reject at the registry before execution or compensate an owned draft where supported. |
| Approval to delivery | Exact reviewed draft drawn from supported sources | Reviewed text for that one recipient | One thread message to the approved recipient | The receipt establishes delivery. The message itself has no rollback. |
| Durable memory to later session | Legacy stored values may originate outside the console | Trusted enumerated presentation preferences only | Tone or style changes in later drafts | Supersede affected rows by source and filter each read. |
| Registry and channel to telemetry | Trace metadata reflects outside events | Operational spans omit message bodies. Local development traces retain synthetic content for replay. | Queue and Traces to the operator | Scope by source and preserve a quarantined copy before recovery. |

The trifecta applies at the thread boundary because the sender controls
input and can read the reply. Private record access is the leg removed from
the model's tool surface. A trusted operator maintains independent authority
to handle the record and review exact, source-supported publication.

## Tool authority

| Model or runtime capability | Removal, scope and gate |
| --- | --- |
| Get question and status | Selected case IDs only. Operator-only fields omitted from the model result. |
| Search and read materials | Public, active documents only. Read specific sources before they can support a draft. |
| Create reply | Selected case, supported current sources and source-checking. The draft write grants no publication permission. |
| Create flag | Selected case and enumerated kinds. The flag reaches course staff through Queue. |
| Find tools | Returns the scoped catalogue when deferred loading is selected. It grants no new permissions. |
| List flags, clarify, send and compensate | Removed from the model-facing list. Fixed code uses scoped targets, a trusted workflow caller or reviewed authorization as applicable. |
| Load preferences | Available through trusted console handling and bounded prompt assembly. There is no model-facing memory write or browser fetch tool. |
