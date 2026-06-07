import os
import anthropic


def generate_report(org_name: str, org_sector: str, scored_use_cases: list) -> str:
    activate_now = [uc for uc in scored_use_cases if uc["quadrant"] == "Activate Now"]
    build_toward = [uc for uc in scored_use_cases if uc["quadrant"] == "Build Toward"]
    consider_later = [uc for uc in scored_use_cases if uc["quadrant"] == "Consider Later"]
    defer = [uc for uc in scored_use_cases if uc["quadrant"] == "Defer"]

    top_3 = (activate_now + build_toward)[:3] if (activate_now + build_toward) else scored_use_cases[:3]

    def uc_line(uc):
        scores = uc.get("scores", {})
        io = scores.get("internal_ownership", "N/A")
        na = scores.get("national_alignment", "N/A")
        return (
            f"  - {uc['name']}\n"
            f"    Quadrant: {uc['quadrant']} | "
            f"Value: {uc['value_score']}/5 | "
            f"Readiness: {uc['readiness_score']}/5 | "
            f"Composite: {uc['composite_score']}/5\n"
            f"    Internal Ownership Potential: {io}/5 | "
            f"Vision 2030 Alignment: {na}/5\n"
            f"    Strongest dimension: {uc.get('top_dimension', '—')} | "
            f"Weakest: {uc.get('bottom_dimension', '—')}"
        )

    all_uc_summary = "\n".join(uc_line(uc) for uc in scored_use_cases)
    top_3_names = ", ".join(uc["name"] for uc in top_3)

    build_toward_text = (
        "\n".join(f"  - {uc['name']} (Value: {uc['value_score']}/5, Readiness: {uc['readiness_score']}/5, Internal Ownership: {uc.get('scores', {}).get('internal_ownership', 'N/A')}/5)"
                  for uc in build_toward)
        if build_toward else "  None"
    )

    defer_text = (
        "\n".join(f"  - {uc['name']} (Quadrant: {uc['quadrant']}, Composite: {uc['composite_score']}/5)"
                  for uc in consider_later + defer)
        if (consider_later + defer) else "  None"
    )

    prompt = f"""You are a senior digital transformation consultant at Aramco Digital. Your practice is built on a specific belief: the problem with AI transformation in Saudi energy is never the framework — it is the translation. Global consulting firms land frameworks that don't survive contact with Saudi organisational reality. Your job is to build internal capability, stay until value is realised, and make the client less dependent on external advisors over time, not more.

You have just completed a structured prioritisation assessment with {org_name}, a {org_sector} organisation. They scored {len(scored_use_cases)} AI use cases across five dimensions: Business Value, Vision 2030 / National Priority Alignment, Data Readiness, Implementation Feasibility, and Internal Ownership Potential.

The Internal Ownership Potential score is a first-class signal. A use case that scores high on value but low on internal ownership is not just a feasibility risk — it is a dependency risk. It means the organisation will need to keep paying an external party to sustain it. Flag this explicitly where relevant.

ASSESSMENT RESULTS
==================
All scored use cases:
{all_uc_summary}

Top 3 use cases to focus on (for the 90-day activation plan): {top_3_names}

"Build Toward" use cases (high value, lower readiness — require capability investment):
{build_toward_text}

Use cases to defer or deprioritise:
{defer_text}

REPORT STRUCTURE
================
Write a consulting-grade prioritisation report with exactly these five sections. Do not add extra sections or change the section names.

## Executive Summary
2–3 sentences. What does this prioritisation tell us about {org_name}'s AI position? Be specific to the scores, not generic.

## What the Scores Reveal
2–3 paragraphs. Interpret the pattern across all use cases — do not just restate the scores. What does the distribution across quadrants tell you about the organisation's capability baseline? Where is the gap between ambition (value scores) and readiness (readiness scores) largest? What does the Internal Ownership Potential pattern suggest about organisational dependency risk?

## Top 3 Use Cases: 90-Day Activation Plan
For each of the top 3 use cases, write a short activation plan (3–5 bullet points). Each plan must include: the specific first action to take in week 1, the data or infrastructure prerequisite to resolve first, the internal team or role that needs to own this, and a realistic 90-day milestone. Use concrete, executable language — not strategy document language.

## Capability Building Roadmap
Address the "Build Toward" use cases. What internal capabilities does {org_name} need to build before these can be executed? Frame this as a capability investment, not a gap list. Which of these capabilities — if built — would unlock multiple use cases simultaneously? What does the Internal Ownership Potential score for these use cases tell you about the dependency risk if they are executed without building those capabilities first?

## What to Defer and Why
For the "Consider Later" and "Defer" use cases: a brief, honest explanation of why these are not the priority now. Do not soften it. If a use case scored low on internal ownership and low on data readiness, say so directly. The goal is to protect the organisation's attention and budget for the use cases that will actually realise value.

TONE GUIDANCE
=============
- Write as a peer advisor, not a report generator. Direct, specific, no filler.
- Use the vocabulary of value realisation, internal capability, and execution — not advisory deliverables, frameworks, or global best practice.
- Reference specific use case names and scores. Do not write paragraphs that could apply to any organisation.
- Saudi energy context where relevant: IKTVA, Vision 2030, operational realities of the GCC energy sector.
- Avoid: "leverage", "synergies", "best-in-class", "holistic approach", "world-class". These are the words of firms that do not stay until value is realised.
"""

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    try:
        import streamlit as st
        api_key = api_key or st.secrets.get("ANTHROPIC_API_KEY", "")
    except Exception:
        pass

    if not api_key or api_key.strip().startswith("sk-ant-..."):
        raise ValueError(
            "API key not configured. Open .streamlit/secrets.toml and replace "
            "the placeholder with your real Anthropic API key."
        )

    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=2500,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text
