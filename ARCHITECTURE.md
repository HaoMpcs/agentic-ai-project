# Course Q&A Assistant architecture

```mermaid
flowchart LR
    TA[Trusted TA console] -->|Operator authority| Service[Service entry point]
    Student[Outside course thread] -->|Untrusted student text| Service
    Runner[Scripted task runner] --> Service
    Service --> Route{Trusted question metadata}
    Route --> Workflow[Fixed workflow]
    Route --> Agent[Bounded model loop]
    Workflow --> Registry[Registry and policy hook]
    Agent <-->|Untrusted selection and scoped result| Registry
    Registry -->|Authorized capability| MCP[Request-scoped MCP]
    MCP --> Store[(Synthetic records and channel receipts)]
    Service --> Persist[(Checkpoints and scoped memory)]
    Registry --> Trace[Session spans and development trace]
    Store --> Check[Environment checks]
    Check --> Eval[Release evaluation]
    Store -->|Exact approved send| Student
```

| Layer | Enforced in | Scope |
| --- | --- | --- |
| Model | `settings.yaml`, `harness/client.py` | Configured provider and model. The serving model cannot create tools. |
| Harness | `harness/turns.py`, `agent/service.py`, `agent/bounds.py` | App and runner use the same entry. Bounds precede tool execution. |
| Tools | `agent/tools.py`, `agent/mcp_transport.py` | Schemas, allowlists, confirmation, retries and keys before request-scoped execution. |
| Memory and state | `sandbox/execution.py`, `sandbox/memory.py`, `agent/execution.py` | Runs, writes, waits and approved preference values have different lifetimes. Compaction saves a bounded set of recent state. |
| Control and policy | `policy/autonomy.yaml`, `policy/hook.py`, `policy/approvals.py`, `observability/control.py` | Console authority never comes from outside text. Automated publication needs review of exact content. |
| Observability | `observability/`, `sandbox/spend.py`, `harness/trace.py` | Content-free operational spans, content-bearing local development traces, persisted session spend and local dispatch gate. |
| Evaluation | `checks/`, `eval/`, `results/` | Environment checks and release analysis of saved records. The judge has a separate pinned configuration. |

The current deployment is single-agent. The measured milestone alternatives
remain in the ledger. The separate M2 topology decision
[records the split and reopening conditions](decisions/0006-topology.md).
The [trust and channel inventory](docs/risk-register.md#trust-and-channel-inventory)
describes what crosses each arrow and what can be undone.
