# Local final integration evidence — December 10, 2026

Base: Yani Wu's Part A contribution `099b50e` on the team remote's main.
These are integration diagnostics, independent of the historical measured
M1 and M2 runs. No model provider was called.

| Verification | Outcome |
| --- | --- |
| Complete offline set | 32 task variants, 3 sweeps, 96/96 environmental checks, 27 runs unresolved by the semantic judge |
| Prespecified pilot harness | Eight cases spanning all four strata, 3 scripted sweeps, 24/24 environment checks |
| Full unit/integration suite | 313 passed |
| Golden-runner and focused late checks | 13 passed after adding isolated sweep workspaces |
| HTTP app smoke | Six pages returned 200. A single approved deadline send appeared in Threads with its disclosure; Traces showed the environment outcome and release spans. |
| Structure | All four `make check` checks passed |

Two diagnostics initially interfered because they ran simultaneously on the
course harness's default shared state path. The launcher now gives each
invocation a separate ignored state directory. The full and pilot diagnostics
in this bundle passed when re-run simultaneously. The full offline command
still exits nonzero because semantic verdicts are pending. The pilot run is
a rehearsal; its costs and spread must never size a real release evaluation.
