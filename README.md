# ClaimSense 🏥
### A Memory-Driven AI Agent for Intelligent Insurance Claim Review

**ClaimSense** is an AI-powered insurance claim review assistant that helps hospital billing teams identify potential documentation gaps before submitting insurance claims.

Unlike conventional rule-based validation systems, ClaimSense uses **persistent AI memory powered by Vectorize Hindsight** to retain reviewer feedback, recall relevant historical experiences and make subsequent claim reviews more context-aware.

The idea is simple: an intelligent system should not repeatedly make the same mistakes. It should learn from previous outcomes.

---

## 🎯 The Problem

Insurance claim rejections can occur due to missing documentation, authorization gaps, policy-specific requirements and inconsistencies in claim submissions.

Hospital billing teams often face challenges such as:

- Identifying missing or incomplete supporting documents.
- Understanding payer-specific documentation requirements.
- Repeating mistakes encountered in previous claims.
- Accessing relevant historical denial and correction information.
- Making informed decisions without sufficient historical context.

Traditional validation systems primarily depend on predefined rules. They can identify known requirements but often lack the ability to learn from previous reviewer decisions and claim outcomes.

## 💡 Our Solution

ClaimSense introduces a memory-driven AI agent that combines claim validation, historical experience and human feedback into one review workflow.

It evaluates claim information, identifies potential documentation gaps, retrieves relevant historical experiences and presents actionable recommendations to human reviewers.

Its distinguishing capability is its persistent memory layer: feedback from previous reviews can influence future reviews through Vectorize Hindsight.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| Claim Intake | Capture payer, plan, procedure and submitted documents. |
| Documentation Review | Identify potential missing documents and documentation gaps. |
| Risk Assessment | Display review status and risk level returned by the backend. |
| Evidence Visibility | Present evidence types, exceptions and uncertainties. |
| Historical Intelligence | Retrieve relevant previous claim experiences. |
| Reviewer Feedback | Record reviewer decisions, denial reasons and correction actions. |
| Persistent Memory | Retain contextual feedback using Vectorize Hindsight. |
| Memory Recall | Retrieve relevant experiences during subsequent claim reviews. |
| Retry Synchronization | Retry feedback records that have not synchronized successfully. |
| Human Oversight | Keep reviewers responsible for validating recommendations and making decisions. |

---

## 🧠 What Makes ClaimSense Different?

### Learning Through Hindsight

ClaimSense uses Vectorize Hindsight as its persistent memory layer.

Instead of treating every claim review as an isolated interaction, the system can use relevant experiences from previous reviews.

Its memory lifecycle follows:

**RETAIN → RECALL → REFLECT → ACT → FEEDBACK**

1. **Retain:** Store relevant reviewer feedback and claim experiences in persistent memory.
2. **Recall:** Retrieve relevant historical experiences using claim context, including payer and procedure.
3. **Reflect:** Identify recurring patterns, corrections and exceptions without treating every historical observation as a universal rule.
4. **Act:** Use retrieved context to support evidence-aware review recommendations.
5. **Feedback:** Capture reviewer decisions and outcomes to inform future experiences.

### Memory Synchronization

ClaimSense also supports a retry mechanism for feedback records whose Hindsight synchronization has not completed successfully.

This helps distinguish successful memory retention from feedback that is only locally recorded or awaiting synchronization.

---

## ⚙️ System Architecture

```mermaid
flowchart TD
    A[Hospital Billing Reviewer] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]

    C --> D[Claim Review Engine]
    D --> E[Documentation Gap Analysis]
    D --> F[Hindsight Memory Recall]

    F <--> G[Vectorize Hindsight]

    E --> H[Review Results]
    F --> H

    H --> I[Reviewer Feedback]
    I --> C

    C --> J[Feedback Persistence]
    J --> G

    C --> K[Retry Sync]
    K --> G

    H --> B
```

### Technology Stack

| Component | Technology |
|---|---|
| Frontend | Python, Streamlit |
| Backend | Python, FastAPI |
| API Communication | REST API, JSON, Requests |
| AI Memory | Vectorize Hindsight |
| Local Persistence | SQLite |
| Development Tools | VS Code, Git, GitHub |

---

## 🔄 Application Workflow

1. **Submit a Claim:** Enter payer, plan, procedure and available document information.
2. **Review the Claim:** The backend evaluates the submitted information.
3. **Recall Historical Experiences:** Relevant memories are retrieved from Hindsight.
4. **Display Review Results:** The frontend presents missing documents, potential gaps, historical evidence, exceptions, uncertainties and recommended actions.
5. **Record Reviewer Feedback:** The reviewer confirms or rejects warnings and records relevant outcomes.
6. **Retain Experiences:** Feedback is submitted for persistent memory retention.
7. **Improve Future Reviews:** Subsequent claim reviews can retrieve relevant previous experiences.

---

## 🖥️ Frontend Modules

The application is built using Streamlit and provides four main sections.

### 1. Dashboard
- Application overview.
- Navigation to claim review workflows.

### 2. New Claim
- Payer and plan information.
- Procedure details.
- Document checklist.
- Claim submission.

### 3. Review Results
- Claim ID and review ID.
- Review status and risk level.
- Missing documents.
- Potential documentation gaps.
- Evidence types.
- Historical cases and exceptions.
- Confidence and uncertainties.
- Recommended actions.

### 4. Reviewer Feedback
- Reviewer decisions.
- Claim outcomes.
- Denial reasons.
- Correction actions.
- Appeal results.
- Reviewer notes.
- Feedback submission and memory status.

---

## 🔌 API Reference

Base URL:

```text
/api/v1
```

| Method | Endpoint | Description |
|---|---|---|
| POST | `/claims/review` | Reviews a submitted claim and retrieves relevant historical memories. |
| GET | `/claims/{claim_id}` | Retrieves stored claim details and review information. |
| POST | `/feedback` | Records reviewer feedback and initiates Hindsight retention. |
| POST | `/feedback/{feedback_id}/retry-sync` | Retries synchronization of a feedback record with Hindsight. |

### Memory Status

The feedback API returns a `memory_status` field.

| Status | Meaning |
|---|---|
| `stored` | Feedback successfully retained in Hindsight Cloud. |
| `pending` | Feedback recorded, but cloud synchronization is pending. |
| `failed` | Hindsight synchronization failed. |

The retry-sync endpoint supports another attempt to synchronize eligible feedback records.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or later.
- Git.
- Visual Studio Code (recommended).
- A running ClaimSense backend.
- Appropriate Hindsight configuration for backend memory operations.

### 1. Clone the Repository

```bash
git clone <YOUR_PUBLIC_GITHUB_REPOSITORY_URL>
cd ClaimSense
```

### 2. Create a Virtual Environment

**Windows**

```bash
py -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Backend

Ensure the backend is running and accessible.

The frontend API configuration should point to:

```text
http://localhost:8000/api/v1
```

Replace this with the configured backend URL when using a remote deployment.

### 5. Run the Frontend

```bash
streamlit run app.py
```

Open the local address displayed in the terminal, usually:

```text
http://localhost:8501
```

**Note:** The frontend and backend are separate components. Follow the backend repository's setup instructions to configure its dependencies and environment variables.

---

## 🔐 Privacy and Security

Insurance and healthcare information can contain sensitive personal data.

ClaimSense is designed to be demonstrated using synthetic or appropriately anonymized information.

- Never commit real patient records or confidential insurance documents.
- Never expose API keys or authentication credentials.
- Keep sensitive environment files out of version control.
- Avoid storing personally identifiable information in persistent memory.
- Apply appropriate access controls and data protection measures before production deployment.

---

## ⚖️ Responsible AI and Human Oversight

ClaimSense is a decision-support system, not an autonomous insurance adjudication platform.

Its recommendations should be interpreted carefully.

- Historical denial patterns do not guarantee future rejection.
- Historical observations must not silently become universal policy rules.
- Policy requirements should be grounded in applicable, versioned policy sources.
- Exceptions and uncertainties should remain visible.
- Human reviewers retain responsibility for validating recommendations and making decisions.

ClaimSense does not guarantee claim approval or rejection.

---

## 🛠️ Future Scope

- More comprehensive payer-specific policy validation.
- Improved historical memory relevance evaluation.
- Enhanced evidence traceability and provenance.
- Expanded reviewer analytics.
- Additional document extraction and validation capabilities.
- Secure integration with hospital billing workflows.
- Evaluation using larger, anonymized datasets.

---

## 👥 Team

**Team Innov8**

**Team Members- @itsmouni0212 , 
@Charithakongara**


A collaborative project involving frontend engineering, backend development, AI integration, memory architecture and product design.

---

## 🙏 Acknowledgements

- [Vectorize Hindsight](https://hindsight.vectorize.io/) — Persistent memory for AI agents.
- [Hindsight GitHub](https://github.com/vectorize-io/hindsight)
- [Streamlit](https://streamlit.io/)
- [FastAPI](https://fastapi.tiangolo.com/)

---

## 📄 License

See the repository's LICENSE file for licensing and distribution information.
