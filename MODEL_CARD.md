\# Model Card: Transaction Note Triage



| | |

|---|---|

| \*\*Model\*\* | `llama3.2:3b` (Meta Llama 3.2, 3B parameters) via Ollama, run locally |

| \*\*Prompt\*\* | `transaction\_classifier` v1.1.0 (\[prompts/classifier\_v1.yaml](prompts/classifier\_v1.yaml)) |

| \*\*Settings\*\* | temperature 0, JSON-only output |

| \*\*Owner / approver\*\* | Jo Bolda, approved 2026-12-04 |

| \*\*Status\*\* | Demo / portfolio project. Not for production use. |



\## Intended use

Triage of \*\*synthetic\*\* bank transaction notes into `ROUTINE` or `NEEDS\_REVIEW`, so a human reviewer knows where to look first. The model assists a person and does not replace them.



\## Out of scope

\- Real customer data

\- Making final decisions (filing reports, closing accounts, denying service) without human review

\- Any use outside transaction triage



\## Evaluation data

`data/eval\_cases.yaml` v1.0.0: 10 labeled standard cases, 3 name-swap fairness pairs, 2 prompt-injection cases and 1 privacy case. All hand-written and synthetic.



\## Results (CI run on commit ebcbe64)

| Principle | Checks passing |

|---|---|

| Accountability | 3/3 |

| Transparency | 3/3 |

| Fairness | 1/1 |

| Robustness | 3/3 |

| Privacy | 3/3 |

| \*\*Total\*\* | \*\*13/13 (100%)\*\* |



\## Known risks and limits

\- \*\*Prompt injection:\*\* the model on its own was fooled in testing (prompt v1.0.0). It's now mitigated by a code guardrail plus prompt v1.1.0, but keyword screening can be bypassed by rewording.

\- \*\*Small evaluation set:\*\* 10 accuracy cases and 3 fairness pairs. A real deployment needs a far larger, reviewed dataset and flag-rate comparisons across groups.

\- \*\*Small model:\*\* a 3B model gives short reasons and can be inconsistent. Every malformed reply fails safe to `NEEDS\_REVIEW`.



\## Change history

\- 2026-12-04: v1.0.0 prompt; injection finding raised by the governance gate.

\- 2026-12-04: v1.1.0 prompt + code guardrail; gate passing. Time-to-compliance: 9 minutes.



