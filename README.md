# CertPath Health

A multi-agent system that helps healthcare organizations manage internal Health IT certification programs — mapping roles to the certifications they require, generating grounded practice questions, scoring readiness, and rolling everything up into a manager-facing team risk summary.

Built on **Microsoft Foundry** with **Foundry IQ** for the Microsoft Agents League @ AI Skills Fest — Reasoning Agents track.

---

## The problem

Hospitals and health systems have to keep clinical and IT staff current on a moving target of certifications — HIPAA privacy, EHR proficiency, health-information security, and informatics management. Tracking who needs what, whether they're ready, and where a team's compliance risk sits is manual, fragmented, and easy to get wrong.

CertPath Health turns that into a single automated review: a team lead asks one question, and three specialized agents collaborate to answer it with evidence.

## How it works

The system is a sequential Foundry workflow, `certpath-orchestrator`, that chains three agents. Each agent's output is passed to the next as its input, so the answer is built up step by step.

```
Manager request
      │
      ▼
[ certpath-orchestrator · Foundry workflow ]
   Curator agent  →  Assessment agent  →  Manager Insights agent
      │                                          │
      └──────────  Foundry IQ (certpath-kb)  ─────┘
                 grounded, cited retrieval
      │
      ▼
Grounded team-readiness report
```

### The agents

- **Curator agent** — given a role, it identifies the required and recommended certifications and the topics each one covers. (e.g. a Clinical Nurse needs `HIPAA-PRIV-101` and is recommended `EHR-EPIC-AMB`.)
- **Assessment agent** — generates grounded, cited multiple-choice practice questions from the certification material and scores a learner's readiness against the cert's passing threshold (e.g. a score of 64 against a threshold of 75 → "Not ready").
- **Manager Insights agent** — aggregates individual readiness into a privacy-conscious, team-level view: who's ready, who's at risk, where the risk concentrates, and what training to prioritize.

### Grounding (Foundry IQ)

All three agents are attached to a Foundry IQ knowledge base, `certpath-kb`, running on Azure AI Search (Basic) with agentic retrieval. The agents do not invent certification facts — they retrieve and cite from the indexed source documents, which keeps answers accurate and auditable.

### Model

All agents run on `gpt-4.1-mini` (Global Standard) deployed in the Foundry project.

## Tech stack

| Layer | Technology |
|---|---|
| Orchestration | Microsoft Foundry — sequential workflow (`certpath-orchestrator`) |
| Agents | Microsoft Foundry agents (3) |
| Grounding / IQ layer | Foundry IQ knowledge base (`certpath-kb`) |
| Retrieval | Azure AI Search (Basic), agentic retrieval, extractive output |
| Embeddings | `text-embedding-3-small` |
| Model | `gpt-4.1-mini` |

## Data — synthetic only

This project uses **synthetic data exclusively. It contains no PII and no real patient, employee, or organizational information.** All certification codes (`HIPAA-PRIV-101`, `EHR-EPIC-AMB`, `HCISPP-CORE`, `CPHIMS-FND`) are fabricated for demonstration and do not reference any real-world certification or its content. The learner records are invented.

The knowledge base is built from three synthetic files:

- `synthetic_data/hipaa_training_guide.md` — a fictional HIPAA privacy training guide (PHI, minimum-necessary rule, breach response, patient consent).
- `synthetic_data/role_cert_map.json` — a fictional role → certification map plus cert definitions (skills, study hours, passing thresholds).
- `synthetic_data/learners.json` — five fictional learners with roles, certifications, scores, readiness, and team assignments.

## Repository structure

```
certpath-health/
├── README.md
├── LICENSE                  # MIT
├── .gitignore
├── agents/                  # exported agent definitions (YAML)
│   ├── curator-agent.yaml
│   ├── assessment-agent.yaml
│   └── manager-insights-agent.yaml
├── workflow/
│   └── certpath-orchestrator.yaml   # exported workflow definition
├── synthetic_data/
│   ├── hipaa_training_guide.md
│   ├── role_cert_map.json
│   └── learners.json
└── docs/
    └── architecture.svg     # architecture diagram
```

## Reproducing in Microsoft Foundry

1. Create a Foundry project and deploy `gpt-4.1-mini`.
2. Create an Azure AI Search (Basic) service and a Foundry IQ knowledge base (`certpath-kb`); upload the three files in `synthetic_data/`.
3. Create the three agents from the definitions in `agents/`, each attached to `certpath-kb`.
4. Create a sequential workflow from `workflow/certpath-orchestrator.yaml`: Start → Curator → Assessment → Manager Insights, passing each agent's response to the next.
5. Run it with a prompt such as: *"Review certification readiness for TEAM-A."*

## Safety and reliability

- Answers are grounded in and cited from the knowledge base, not free-generated.
- No PII or real organizational data is used anywhere in the system.
- The Manager Insights agent is prompted to stay at the team level and avoid exposing sensitive individual detail beyond readiness.

## Author

Prince Aglonoo — UNC Pembroke
Microsoft Learn: *princeaglonoo-8407*

## License

MIT — see [LICENSE](LICENSE).
