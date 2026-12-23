# Healthcare AI Hello World

**Week 1 portfolio project** for Parag Gundawar, Customer Solutions Architect in Healthcare & Life Sciences.

This repository is a first public AI project: a small, readable Python script that turns a Healthcare customer question into a structured briefing. It is meant to run on day 1, including for reviewers who do not have an API key.

## Why this project matters

Healthcare & Life Sciences customers rarely start with “we want a chatbot.” They start with a workflow that is slow, document-heavy, and tightly governed. A common example is **prior authorization**: utilization management teams read long payer PDFs to find medical-necessity rules, required documents, and turnaround times.

A Solutions Architect’s job is to translate that question into:

1. a clear **business goal**
2. a practical **data and AI pattern**
3. a **trust and governance check** before anyone talks about production

This project practices that conversation in code. The same three-section structure is useful in a customer workshop, a discovery call, or a first prototype.

## What the script returns

`hello_healthcare_ai.py` accepts a customer question and prints three sections:

| Section | What it answers |
| --- | --- |
| **Business Goal** | What outcome the customer actually needs |
| **Recommended Data & AI Pattern** | Which documents to start with, and a simple first architecture |
| **Healthcare Trust/Governance Check** | PHI, human review, citations, and what the model must not decide |

If you run the script with no question, it uses this default:

> How can we summarize prior authorization requirements from payer PDFs so our utilization management team can review them faster?

## How it works

```mermaid
flowchart TD
    A[Reviewer runs python3 hello_healthcare_ai.py] --> B{Question provided?}
    B -->|No| C[Use the default prior-authorization question]
    B -->|Yes| D[Use the question from the command line]
    C --> E{Demo Mode?}
    D --> E
    E -->|--demo flag, or OPENAI_API_KEY is not set| F[Demo Mode<br/>Python standard library only]
    E -->|OPENAI_API_KEY is set| G[Live Mode<br/>OpenAI Responses API]
    F --> H[Structured briefing]
    G --> H
    H --> I[Business Goal]
    H --> J[Recommended Data and AI Pattern]
    H --> K[Healthcare Trust / Governance Check]
```

ASCII version of the same flow:

```text
Customer question
        |
        v
+-------------------+     no API key, or --demo
|  Choose a mode    | ----------------------------> Demo Mode
+-------------------+                               (standard library)
        |
        | OPENAI_API_KEY is set
        v
   Live Mode (OpenAI)
        |
        v
Structured briefing
  1. Business Goal
  2. Recommended Data & AI Pattern
  3. Healthcare Trust/Governance Check
```

## Quickstart: Demo Mode (no API key)

Demo Mode is the default when `OPENAI_API_KEY` is not set. It uses only the Python standard library, so you can run it immediately.

```bash
python3 hello_healthcare_ai.py
```

You can also force Demo Mode, even on a machine that already has a key:

```bash
python3 hello_healthcare_ai.py --demo
```

Ask a different Healthcare question:

```bash
python3 hello_healthcare_ai.py --demo "How should we extract adverse event mentions from call-center notes?"
```

Expected result: a readable briefing with the three sections above. No install step is required for Demo Mode.

## Quickstart: Live Mode (OpenAI API key)

Live Mode calls OpenAI and asks the model for the same three sections. The API key is read **only** from the environment. Never paste a key into the script or commit it to GitHub.

```bash
# 1. Create a virtual environment (optional, but tidy)
python3 -m venv .venv
source .venv/bin/activate

# 2. Install the optional OpenAI SDK
pip install -r requirements.txt

# 3. Set the key in your current terminal session
export OPENAI_API_KEY="your-key-here"

# 4. Run Live Mode
python3 hello_healthcare_ai.py
```

Optional: choose a different model.

```bash
export OPENAI_MODEL="gpt-6-luna"
python3 hello_healthcare_ai.py "How can we summarize prior authorization requirements from payer PDFs?"
```

To keep the key out of shell history on your own machine, you can put it in a local `.env` file. `.env` is listed in `.gitignore` so it is not committed. This script reads `OPENAI_API_KEY` from the environment; load the file first if you use one, for example with your shell or a tool such as `direnv`.

If Live Mode cannot import `openai` or the API call fails, the script prints a short error and points you back to `--demo`.

## Project files

| File | Purpose |
| --- | --- |
| `hello_healthcare_ai.py` | The Week 1 script. Heavily commented so a Python beginner can follow it. |
| `README.md` | This overview, run instructions, and glossary. |
| `requirements.txt` | Lists `openai`, which is optional because Demo Mode does not need it. |
| `.gitignore` | Keeps Python cache files, virtual environments, and `.env` API keys out of Git. |
| `LICENSE` | MIT license. |

## What I learned

A short beginner glossary from building this first project:

- **Repo (repository):** The project folder Git tracks. This repo holds the script, README, and history of changes.
- **Branch:** A named line of work. I built this project on a feature branch so `main` stayed stable until review.
- **Commit:** A saved snapshot of changes, with a short message that explains why the snapshot exists.
- **Pull Request:** A request to merge a branch into `main`. It is where a reviewer can read the diff, run the script, and leave comments.
- **Prompt Template:** Reusable instructions sent to a language model. In this project, the template asks for three JSON fields and then inserts the customer question.
- **Structured Output:** A response with a predictable shape, here three named sections, so a person or another program can read it reliably.

## Safety note

This is a learning project. Demo Mode uses hand-written sample text. Live Mode drafts a briefing from a model. Neither mode should be used to approve care, deny coverage, or make a clinical decision. A qualified human reviewer stays in the loop.
