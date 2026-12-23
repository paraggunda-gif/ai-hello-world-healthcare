#!/usr/bin/env python3
"""
Healthcare AI Hello World
=========================

Week 1 portfolio project for Parag Gundawar, Customer Solutions Architect
in Healthcare & Life Sciences.

What this script does
---------------------
A Healthcare & Life Sciences customer asks a question. This script turns
that question into a short, structured briefing with three sections:

    1. Business Goal
    2. Recommended Data & AI Pattern
    3. Healthcare Trust / Governance Check

Two ways to run it
------------------
Demo Mode (default when no API key is set, or when you pass --demo):
    Uses only the Python standard library. No internet. No API key.
    Perfect for day-1 review.

Live Mode (when OPENAI_API_KEY is set and you do not pass --demo):
    Calls OpenAI with the official Python SDK and asks the model to
    return the same three sections.

The API key is read only from the environment. It is never hardcoded.
"""

# ---------------------------------------------------------------------------
# Standard-library imports
# These ship with Python, so Demo Mode needs no extra install.
# ---------------------------------------------------------------------------
import argparse  # reads command-line arguments such as --demo
import json      # parses the structured JSON that Live Mode asks the model for
import os        # reads environment variables such as OPENAI_API_KEY
import sys       # lets us exit with a clear error code if something goes wrong
import textwrap  # wraps long lines so the printed briefing stays readable


# ---------------------------------------------------------------------------
# Beginner-friendly defaults
# ---------------------------------------------------------------------------

# If the reviewer runs the script with no question, we use this one.
# Prior authorization is a classic Healthcare payer / provider workflow:
# a clinician must get approval from the health plan before a service is covered.
DEFAULT_QUESTION = (
    "How can we summarize prior authorization requirements from payer PDFs "
    "so our utilization management team can review them faster?"
)

# Live Mode uses OpenAI's Responses API, which is the recommended API for
# new projects. GPT-6 Luna is a low-cost model that is a good fit for this
# short, structured briefing. Override with OPENAI_MODEL if you prefer.
DEFAULT_MODEL = "gpt-6-luna"

# The three section titles stay the same in Demo Mode and Live Mode so a
# reviewer always sees a consistent structure.
SECTION_TITLES = (
    "Business Goal",
    "Recommended Data & AI Pattern",
    "Healthcare Trust/Governance Check",
)


# ---------------------------------------------------------------------------
# Prompt template
# A prompt template is the reusable instruction we send to the model.
# We fill in the customer's question at runtime.
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """
You are a Healthcare & Life Sciences solutions architect helping a customer
think through an AI use case. Reply with JSON only, using exactly these keys:

- business_goal
- recommended_data_and_ai_pattern
- healthcare_trust_governance_check

Keep each value to 2-4 short sentences. Use plain language a business
stakeholder can follow. Do not invent patient-level details. Remind the
reader that a human must review any clinical, coverage, or compliance output.
""".strip()


def build_user_prompt(question):
    """Fill the prompt template with the customer's question."""
    return (
        "Customer question:\n"
        f"{question}\n\n"
        "Return a structured briefing with the three required JSON keys."
    )


# ---------------------------------------------------------------------------
# Command-line interface
# ---------------------------------------------------------------------------
def parse_args(argv=None):
    """Read the question and the optional --demo flag from the command line."""
    parser = argparse.ArgumentParser(
        description=(
            "Turn a Healthcare & Life Sciences customer question into a "
            "structured AI briefing."
        )
    )
    parser.add_argument(
        "question",
        nargs="?",  # the question is optional; we fall back to DEFAULT_QUESTION
        default=DEFAULT_QUESTION,
        help="Customer question in quotes. A prior-authorization default is used if omitted.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Force Demo Mode even if OPENAI_API_KEY is set.",
    )
    return parser.parse_args(argv)


def should_use_demo_mode(force_demo):
    """
    Demo Mode runs when:
      - the reviewer passed --demo, or
      - OPENAI_API_KEY is missing or blank.

    Live Mode runs only when a key is present and --demo was not passed.
    """
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    return force_demo or not api_key


# ---------------------------------------------------------------------------
# Demo Mode
# These answers are written by hand so the script is useful with no API key.
# ---------------------------------------------------------------------------
def demo_briefing(question):
    """
    Return a structured briefing without calling any AI service.

    If the question looks like the default prior-authorization example, we
    return a tailored Healthcare briefing. For any other question, we still
    return the same three sections and weave the customer's wording in.
    """
    lowered = question.lower()
    looks_like_prior_auth = any(
        phrase in lowered
        for phrase in (
            "prior authorization",
            "prior auth",
            "payer pdf",
            "utilization management",
        )
    )

    if looks_like_prior_auth:
        return {
            "business_goal": (
                "Help the utilization management team review prior authorization "
                "rules faster. Today those rules often live in long payer PDFs, "
                "so nurses and coordinators spend time hunting for medical-necessity "
                "criteria, required documents, and turnaround times. The goal is a "
                "clear summary a human can check, not an automatic coverage decision."
            ),
            "recommended_data_and_ai_pattern": (
                "Start with the source PDFs, a list of payer names, and a simple "
                "checklist of fields to extract: service, diagnosis or procedure "
                "codes if present, required clinical documents, and approval window. "
                "A practical first pattern is retrieval-augmented generation (RAG): "
                "split each PDF into passages, retrieve the passages that match the "
                "question, and ask a language model to draft a structured summary "
                "that cites those passages. Keep the original PDF one click away."
            ),
            "healthcare_trust_governance_check": (
                "Treat payer PDFs as operational documents, and keep protected "
                "health information (PHI) out of this first demo. Log which PDF "
                "and page supported each summary, require a utilization-management "
                "reviewer to approve the text, and do not let the model approve or "
                "deny care. Confirm the customer’s HIPAA, retention, and vendor "
                "review steps before any production data is used."
            ),
        }

    # Generic Healthcare & Life Sciences briefing for a custom question.
    return {
        "business_goal": (
            f"The customer asked: \"{question}\" "
            "Restate this as a business outcome: who is waiting, what decision "
            "they need to make, and what 'faster' or 'safer' would look like. "
            "In Healthcare & Life Sciences, the first win is usually less manual "
            "search and a clearer handoff to a qualified reviewer."
        ),
        "recommended_data_and_ai_pattern": (
            "List the documents or systems that already hold the answer, such as "
            "policies, SOPs, formularies, or de-identified knowledge articles. "
            "A beginner-friendly pattern is: retrieve the most relevant passages, "
            "ask a language model to draft a structured summary, and show the "
            "source next to the draft. Start with public or synthetic content "
            "before connecting any system that stores patient data."
        ),
        "healthcare_trust_governance_check": (
            "Ask four questions before a pilot: Does this touch PHI or other "
            "regulated data? Who is the human reviewer? Can we cite the source "
            "for every claim? What happens if the model is wrong? Keep an audit "
            "trail, limit access, and never present the model output as a final "
            "clinical, coverage, or regulatory decision."
        ),
    }


# ---------------------------------------------------------------------------
# Live Mode
# The openai package is imported only here, so Demo Mode still runs when
# that package is not installed.
# ---------------------------------------------------------------------------
def live_briefing(question):
    """
    Call OpenAI and return the same three-section structure.

    The SDK reads OPENAI_API_KEY from the environment. We never pass a
    hardcoded key into this function.
    """
    try:
        from openai import OpenAI
    except ImportError:
        print(
            "Live Mode needs the openai package.\n"
            "Install it with:  pip install -r requirements.txt\n"
            "Or run Demo Mode with:  python3 hello_healthcare_ai.py --demo",
            file=sys.stderr,
        )
        sys.exit(1)

    model = os.environ.get("OPENAI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    # OpenAI() looks up OPENAI_API_KEY in the environment by default.
    client = OpenAI()

    try:
        response = client.responses.create(
            model=model,
            instructions=SYSTEM_PROMPT,
            input=build_user_prompt(question),
        )
    except Exception as error:
        # A beginner-friendly error: say what failed, then point back to Demo Mode.
        print(
            "Live Mode could not complete the OpenAI request.\n"
            f"Details: {error}\n"
            "Check that OPENAI_API_KEY is valid, then retry, or run with --demo.",
            file=sys.stderr,
        )
        sys.exit(1)

    raw_text = (response.output_text or "").strip()
    return parse_model_json(raw_text)


def parse_model_json(raw_text):
    """
    Turn the model's JSON text into the three briefing sections.

    Models sometimes wrap JSON in Markdown fences such as ```json ... ```.
    We strip those fences before parsing. If parsing still fails, we keep
    the raw text so the reviewer can see what came back.
    """
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        # Drop the opening fence line and the closing fence.
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "business_goal": raw_text or "(The model returned an empty response.)",
            "recommended_data_and_ai_pattern": (
                "Live Mode expected JSON with three keys, but the model returned "
                "unstructured text. The raw text is shown in Business Goal above."
            ),
            "healthcare_trust_governance_check": (
                "Treat unstructured model output as a draft. A human reviewer "
                "should confirm every Healthcare claim against the source."
            ),
        }

    # Map the JSON keys to the display titles used by print_briefing().
    return {
        "business_goal": str(payload.get("business_goal", "")).strip()
        or "(No business goal returned.)",
        "recommended_data_and_ai_pattern": str(
            payload.get("recommended_data_and_ai_pattern", "")
        ).strip()
        or "(No data and AI pattern returned.)",
        "healthcare_trust_governance_check": str(
            payload.get("healthcare_trust_governance_check", "")
        ).strip()
        or "(No trust and governance check returned.)",
    }


# ---------------------------------------------------------------------------
# Printing
# ---------------------------------------------------------------------------
def wrap_paragraph(text, width=78):
    """Wrap a paragraph so the terminal output is easy to read."""
    return textwrap.fill(text, width=width)


def print_briefing(question, briefing, mode_label):
    """Print a readable, structured briefing with the three required sections."""
    divider = "=" * 78
    print(divider)
    print("Healthcare AI Hello World")
    print(f"Mode: {mode_label}")
    print(divider)
    print()
    print("Customer question")
    print("-" * 78)
    print(wrap_paragraph(question))
    print()

    sections = (
        (SECTION_TITLES[0], briefing["business_goal"]),
        (SECTION_TITLES[1], briefing["recommended_data_and_ai_pattern"]),
        (SECTION_TITLES[2], briefing["healthcare_trust_governance_check"]),
    )
    for title, body in sections:
        print(title)
        print("-" * 78)
        print(wrap_paragraph(body))
        print()

    print(divider)
    print("This briefing is a draft for a human reviewer, not a clinical decision.")
    print(divider)


# ---------------------------------------------------------------------------
# Main entry point
# Python runs this block only when you execute the file, for example:
#     python3 hello_healthcare_ai.py
# ---------------------------------------------------------------------------
def main(argv=None):
    args = parse_args(argv)
    question = args.question.strip() or DEFAULT_QUESTION

    if should_use_demo_mode(args.demo):
        briefing = demo_briefing(question)
        mode_label = "Demo Mode (no API key required)"
    else:
        briefing = live_briefing(question)
        mode_label = "Live Mode (OpenAI)"

    print_briefing(question, briefing, mode_label)
    return 0


if __name__ == "__main__":
    sys.exit(main())
