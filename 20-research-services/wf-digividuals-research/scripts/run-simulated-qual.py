#!/usr/bin/env python3
"""Generate simulated qualitative dialogues from digividual profiles.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Produce deterministic synthetic interview dialogue logs for a study.

Inputs:
    A study slug and the canonical digividual profile file.

Outputs:
    Dialogue markdown files, notes, and an index CSV under the study logs area.

Side effects:
    Writes simulated dialogue artefacts to disk.

Runtime assumptions:
    Python 3 and a valid digividual profile source file.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import random
from pathlib import Path

from research_repo import ROOT, RepoValidationError, load_yaml_file


OUTPUT_DIR = "simulated-qual-dialogues"
OUTPUT_INDEX = "simulated-qual-dialogues-index.csv"
OUTPUT_NOTES = "simulated-qual-dialogues-notes.md"


def stable_rng(seed_text: str) -> random.Random:
    seed = int(hashlib.sha256(seed_text.encode("utf-8")).hexdigest()[:16], 16)
    return random.Random(seed)


def participant_id(name: str) -> str:
    return name.lower().replace(" ", "-")


def to_first_person(text: str) -> str:
    cleaned = text.strip().rstrip(".")
    lowered = cleaned.lower()
    replacements = [
        ("wants to ", "I want to "),
        ("wants ", "I want "),
        ("seeks ", "I am looking for "),
        ("looks for ", "I am looking for "),
        ("prefers to ", "I prefer to "),
        ("prefers ", "I prefer "),
        ("values ", "I value "),
        ("needs to ", "I need to "),
        ("needs ", "I need "),
        ("responds to ", "I respond to "),
        ("uses ", "I use "),
    ]
    for source, target in replacements:
        if lowered.startswith(source):
            return target + cleaned[len(source):]
    return "I " + lowered


def sentence_fragment(text: str) -> str:
    cleaned = text.strip().rstrip(".")
    if not cleaned:
        return cleaned
    return cleaned[0].lower() + cleaned[1:]


def q7_purpose(profile: dict, rng: random.Random) -> str:
    life_stage = profile["attributes"]["life_stage"].lower()
    household = profile["demographics"]["household"].lower()
    if "honeymoon" in life_stage or "newlywed" in life_stage:
        return "a honeymoon-style couple trip"
    if "anniversary" in life_stage or "birthday" in life_stage or "graduation" in life_stage or "celebration" in life_stage:
        return "a milestone celebration trip"
    if "solo" in life_stage:
        return "a solo leisure trip"
    if "family" in life_stage or "children" in household or "parent" in life_stage:
        return "a family vacation"
    return rng.choice(["a leisure vacation", "a couple trip", "a high-priority getaway"])


def prior_visit_text(archetype: str, rng: random.Random) -> str:
    if archetype == "Supported First-Time Discoverers":
        return rng.choice(["I have never been to Paris before.", "I went once before, but it was so brief that it still feels new to me."])
    if archetype == "Occasion-Led Memory Makers":
        return rng.choice(["I have not been before, which makes the trip feel even bigger.", "I went once before, but this trip feels completely different because of the occasion."])
    if archetype == "Self-Directed Value Maximizers":
        return rng.choice(["I have either not been before or only been once, so I still do a lot of comparison shopping.", "I have enough familiarity to research efficiently, but not enough to skip planning."])
    return rng.choice(["I have been before, so I know the basics, but I still want a better version of the experience.", "I have some familiarity with Paris, which makes me more focused on quality and convenience this time."])


def planning_style_text(archetype: str) -> str:
    mapping = {
        "Supported First-Time Discoverers": "I like having a clear expert point of view because I do not want to make avoidable mistakes.",
        "Occasion-Led Memory Makers": "I want a strong recommended structure, but I still want the trip to feel personal.",
        "Self-Directed Value Maximizers": "I usually prefer to do the research myself and only pay for support if it clearly adds value.",
        "Premium Seamless Indulgers": "I am happy to delegate most of the planning if I trust the service and the taste level.",
    }
    return mapping[archetype]


def trust_text(channels: list[str], archetype: str) -> str:
    source_text = ", ".join(channels[:3]) if channels else "search and reviews"
    if archetype == "Premium Seamless Indulgers":
        return (
            f"I usually start with {source_text}, but what really moves me is whether the company feels credible, polished, and responsive. "
            "I want signs that they know Paris deeply and can deliver premium service, not just glossy marketing."
        )
    if archetype == "Self-Directed Value Maximizers":
        return (
            f"I use {source_text} to compare options, and I trust providers more when pricing is transparent and the recommendations feel specific. "
            "If the offer is vague or full of hidden tradeoffs, I would rather plan it myself."
        )
    if archetype == "Occasion-Led Memory Makers":
        return (
            f"I look at {source_text}, but I also pay attention to whether the examples feel emotionally right for the kind of trip I want. "
            "I trust companies more when I can picture how the trip would feel and when reviews sound like people like me."
        )
    return (
        f"I usually start with {source_text}, and I need a provider to show clear expertise before I feel comfortable. "
        "Neighborhood guidance, sample itineraries, and reviews from similar travelers would all make a big difference."
    )


def offer_text(archetype: str, motivations: list[str], constraints: list[str]) -> str:
    motivation_text = to_first_person(motivations[0]) if motivations else "I want the trip to feel right"
    constraint_text = constraints[0].rstrip(".") if constraints else "avoid unnecessary friction"
    if archetype == "Supported First-Time Discoverers":
        return (
            f"The kind of offer that would appeal to me is something curated and confidence-building. I want help that reflects what matters most to me. {motivation_text} "
            f"but I do not want to feel lost trying to decode everything on my own. If the company helped me with things like {constraint_text.lower()}, that would feel genuinely useful."
        )
    if archetype == "Occasion-Led Memory Makers":
        return (
            f"I would respond to an offer that feels thoughtful and occasion-aware. I am not just buying logistics, I am buying the feeling that {sentence_fragment(motivation_text)}. "
            "If it felt generic, I would lose interest quickly."
        )
    if archetype == "Self-Directed Value Maximizers":
        return (
            f"I would be interested if the company clearly improved the process without taking away control. I still want to make the core choices myself, "
            f"but if the offer supported me in a way that matched how I travel, I would pay attention. {motivation_text} and I want that value to stay transparent."
        )
    return (
        f"I would want the offer to feel premium, deliberate, and easy. If I am paying more, I expect the service to help me in a way that matches my priorities. {motivation_text} "
        "without me having to manage the details personally."
    )


def booking_trigger_text(archetype: str, profile: dict) -> str:
    location = profile["demographics"]["location"]
    if archetype == "Supported First-Time Discoverers":
        return (
            f"I would move from browsing to booking once I felt that someone had simplified the Paris decisions for me. "
            "Clear pricing, a believable itinerary structure, and evidence that the company understands travelers like me would be the trigger."
        )
    if archetype == "Occasion-Led Memory Makers":
        return (
            "I would book when I could see a version of the trip that felt worth remembering. "
            "Strong examples, responsive help, and confidence that the experience would not feel generic would matter more than just a discount."
        )
    if archetype == "Self-Directed Value Maximizers":
        return (
            f"I would book when the value equation became obvious. From {location}, I am already comparing options, so I need the company to prove it saves time, "
            "improves choices, or beats piecing things together myself."
        )
    return (
        "I would book when the company showed me that the experience would be seamless and high quality end to end. "
        "Fast answers, premium recommendations, and confidence in execution would matter more than a small price difference."
    )


def dialogue_for_profile(profile: dict) -> list[tuple[str, str]]:
    rng = stable_rng(profile["full_name"])
    archetype = profile["attributes"]["archetype"]
    motivations = profile["attributes"].get("motivations", [])
    constraints = profile["attributes"].get("constraints", [])
    channels = profile["attributes"].get("channels", [])
    trip_purpose = q7_purpose(profile, rng)

    q1 = (
        "Tell me about the Paris trip you have in mind and what is motivating it."
    )
    a1 = (
        f"I am thinking about {trip_purpose}. {prior_visit_text(archetype, rng)} "
        f"What is pulling me toward Paris is that {to_first_person(motivations[0]) if motivations else 'I want the trip to feel meaningful'}. "
        f"The trip feels important because {to_first_person(motivations[1]) if len(motivations) > 1 else 'I want to feel confident I am making the right choice'}."
    )

    q2 = (
        "Walk me through the hardest part of planning a Paris trip for someone like you."
    )
    a2 = (
        f"The hardest part is usually sorting through too much information and turning it into a real plan. {planning_style_text(archetype)} "
        f"For me the friction shows up around things like {sentence_fragment(constraints[0]) if constraints else 'unclear logistics'} and "
        f"{sentence_fragment(constraints[1]) if len(constraints) > 1 else 'making sure the experience fits what I want'}."
    )

    q3 = (
        "What makes a travel company feel trustworthy enough for you to book a Paris trip through them?"
    )
    a3 = trust_text(channels, archetype)

    q4 = (
        "If a company offered to help US travelers plan and book Paris trips, what kind of offer would feel genuinely valuable to you?"
    )
    a4 = offer_text(archetype, motivations, constraints)

    q5 = (
        "What would finally push you to book, and what would make you walk away?"
    )
    a5 = (
        f"{booking_trigger_text(archetype, profile)} What would make me walk away is anything that feels vague, overly generic, or not worth the price. "
        "If I cannot tell exactly why the company is better than me doing it myself or using another provider, I would keep looking."
    )

    return [(q1, a1), (q2, a2), (q3, a3), (q4, a4), (q5, a5)]


def render_dialogue_markdown(profile: dict) -> str:
    pid = participant_id(profile["full_name"])
    archetype = profile["attributes"]["archetype"]
    lines = [
        f"# Simulated Qual Dialogue: {profile['full_name']}",
        "",
        "## Metadata",
        "",
        f"- Participant ID: `{pid}`",
        f"- Archetype: `{archetype}`",
        f"- Location: {profile['demographics']['location']}",
        f"- Occupation: {profile['demographics']['occupation']}",
        f"- Household: {profile['demographics']['household']}",
        "- Status: Synthetic digividual interview simulation",
        "- Limitation: This is not fieldwork evidence and must not be presented as a real interview transcript.",
        "",
        "## Dialogue",
        "",
    ]

    for index, (question, answer) in enumerate(dialogue_for_profile(profile), start=1):
        lines.extend(
            [
                f"### Interaction {index}",
                "",
                f"**Moderator:** {question}",
                "",
                f"**Participant:** {answer}",
                "",
            ]
        )

    return "\n".join(lines)


def run_simulation(study_slug: str) -> tuple[Path, Path, Path]:
    study_root = ROOT / "studies" / study_slug
    profiles_path = study_root / "design" / "digividual-profiles.yaml"
    if not profiles_path.exists():
        raise RepoValidationError(f"Missing digividual profiles file: {profiles_path}")

    document = load_yaml_file(profiles_path)
    profiles = document.get("digividual_profiles")
    if not isinstance(profiles, list) or not profiles:
        raise RepoValidationError(f"No digividual profiles found in: {profiles_path}")

    logs_dir = study_root / "logs"
    dialogue_dir = logs_dir / OUTPUT_DIR
    dialogue_dir.mkdir(parents=True, exist_ok=True)

    index_rows: list[dict[str, str]] = []
    for profile in profiles:
        pid = participant_id(profile["full_name"])
        file_path = dialogue_dir / f"{pid}.md"
        file_path.write_text(render_dialogue_markdown(profile) + "\n", encoding="utf-8")
        index_rows.append(
            {
                "participant_id": pid,
                "digividual_name": profile["full_name"],
                "archetype": profile["attributes"]["archetype"],
                "dialogue_file": str(file_path.relative_to(study_root)),
                "interaction_count": "5",
                "status": "synthetic",
            }
        )

    index_path = logs_dir / OUTPUT_INDEX
    with index_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(index_rows[0].keys()))
        writer.writeheader()
        writer.writerows(index_rows)

    notes_path = logs_dir / OUTPUT_NOTES
    notes_path.write_text(
        "# Simulated Qual Dialogue Notes\n\n"
        "This directory contains synthetic qualitative interview dialogues generated from the study's digividual profiles.\n\n"
        f"- Source: `design/digividual-profiles.yaml`\n"
        f"- Output directory: `logs/{OUTPUT_DIR}/`\n"
        f"- Index: `logs/{OUTPUT_INDEX}`\n"
        "- Structure: Five moderator-participant interactions per digividual\n"
        "- Status: Synthetic and simulated\n"
        "- Interpretation: Use for AI-based scenario modeling, pattern testing, and internal synthesis only.\n"
        "- Limitation: These dialogues are not fieldwork evidence and must not be presented as real interview transcripts.\n",
        encoding="utf-8",
    )

    return dialogue_dir, index_path, notes_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate synthetic five-interaction qualitative dialogues from digividual profiles."
    )
    parser.add_argument("study_slug", help="Study slug to simulate.")
    args = parser.parse_args()

    dialogue_dir, index_path, notes_path = run_simulation(args.study_slug)
    print(dialogue_dir)
    print(index_path)
    print(notes_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
