#!/usr/bin/env python3
"""Generate deterministic simulated survey responses from digividual profiles.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Produce a synthetic respondent dataset and notes for scenario testing.

Inputs:
    A study slug and the canonical digividual profile file.

Outputs:
    A simulated survey CSV and notes markdown under the study logs area.

Side effects:
    Writes synthetic survey artefacts to disk.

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


OUTPUT_CSV = "simulated-survey-responses.csv"
OUTPUT_NOTES = "simulated-survey-notes.md"


def stable_rng(seed_text: str) -> random.Random:
    seed = int(hashlib.sha256(seed_text.encode("utf-8")).hexdigest()[:16], 16)
    return random.Random(seed)


def region_from_location(location: str) -> str:
    northeast = {"Massachusetts", "New York", "New Jersey", "Connecticut", "Pennsylvania"}
    midwest = {"Illinois", "Ohio", "Michigan", "Minnesota", "Missouri"}
    south = {"Texas", "Georgia", "Florida", "North Carolina", "Tennessee", "Virginia", "Arizona"}
    west = {"California", "Washington", "Oregon", "Colorado", "Utah"}
    state = location.split(",")[-1].strip()
    if state in northeast:
        return "Northeast"
    if state in midwest:
        return "Midwest"
    if state in south:
        return "South"
    if state in west:
        return "West"
    return "Other"


def channels_to_survey_choices(channels: list[str]) -> list[str]:
    mapping = {
        "Instagram": "Instagram",
        "TikTok": "TikTok",
        "YouTube": "YouTube",
        "Google Search": "Google Search",
        "Search": "Google Search",
        "Google Flights": "Google Search",
        "Google Maps": "Google Search",
        "Travel newsletters": "Travel blogs",
        "Boutique travel blogs": "Travel blogs",
        "Budget travel blogs": "Travel blogs",
        "Travel blogs": "Travel blogs",
        "Creator blogs": "Travel blogs",
        "Niche blogs": "Travel blogs",
        "Travel newsletters": "Travel blogs",
        "Substack": "Travel blogs",
        "Reddit": "Reddit or forums",
        "Trip forums": "Reddit or forums",
        "Travel forums": "Reddit or forums",
        "Facebook groups": "Friends or family",
        "Referral from friends": "Friends or family",
        "Friend referrals": "Friends or family",
        "Referral networks": "Friends or family",
        "Advisor referrals": "Travel advisors",
        "Travel advisors": "Travel advisors",
        "Premium card concierge": "Credit card or loyalty travel portals",
        "Premium card services": "Credit card or loyalty travel portals",
        "Private banking and card networks": "Credit card or loyalty travel portals",
        "Review sites": "Review sites",
        "Review platforms": "Review sites",
        "Long-form review sites": "Review sites",
        "Comparison engines": "Review sites",
        "Comparison sites": "Review sites",
        "Price alerts": "Review sites",
    }
    normalized: list[str] = []
    for channel in channels:
        mapped = mapping.get(channel)
        if mapped and mapped not in normalized:
            normalized.append(mapped)
    return normalized[:4]


def income_band(occupation: str, archetype: str) -> str:
    high_income_keywords = {
        "attorney", "director", "vp", "founder", "wealth", "investment", "partner",
        "orthodontist", "advisor", "executive", "owner", "consultant", "law firm"
    }
    mid_income_keywords = {
        "manager", "designer", "strategist", "specialist", "product", "analyst",
        "communications", "planner", "sales", "broker", "nurse", "architect", "hr"
    }
    text = occupation.lower()
    if archetype == "Premium Seamless Indulgers":
        return random.choice(["$150,000 to $249,999", "$250,000+"])
    if any(keyword in text for keyword in high_income_keywords):
        return "$150,000 to $249,999"
    if any(keyword in text for keyword in mid_income_keywords):
        return "$100,000 to $149,999"
    return "$50,000 to $99,999"


def budget_band(archetype: str, income: str, rng: random.Random) -> str:
    if archetype == "Premium Seamless Indulgers":
        return rng.choice(["$10,000 to $14,999", "$15,000+"])
    if archetype == "Occasion-Led Memory Makers":
        return rng.choice(["$5,000 to $7,499", "$7,500 to $9,999", "$10,000 to $14,999"])
    if archetype == "Self-Directed Value Maximizers":
        return rng.choice(["$2,500 to $4,999", "$5,000 to $7,499"])
    return rng.choice(["$2,500 to $4,999", "$5,000 to $7,499", "$7,500 to $9,999"])


def q7_purpose(profile: dict, archetype: str, rng: random.Random) -> str:
    life_stage = profile["attributes"]["life_stage"].lower()
    if "honeymoon" in life_stage or "newlywed" in life_stage:
        return "Honeymoon or romantic celebration"
    if "anniversary" in life_stage or "birthday" in life_stage or "graduation" in life_stage or "celebration" in life_stage:
        return rng.choice(["Anniversary or milestone celebration", "General leisure vacation"])
    if "family" in life_stage or "parent" in life_stage or "children" in profile["demographics"]["household"].lower():
        return "Family vacation"
    if "solo" in life_stage:
        return "Solo leisure trip"
    return "General leisure vacation"


def q8_travel_party(profile: dict) -> str:
    household = profile["demographics"]["household"].lower()
    life_stage = profile["attributes"]["life_stage"].lower()
    if "solo" in life_stage:
        return "Solo"
    if "children" in household or "family" in life_stage:
        return "Family with children"
    if "friends" in household:
        return "Friends"
    return "Partner or spouse"


def prior_visits(archetype: str, rng: random.Random) -> str:
    if archetype == "Supported First-Time Discoverers":
        return rng.choice(["Never", "Never", "Once"])
    if archetype == "Occasion-Led Memory Makers":
        return rng.choice(["Never", "Once", "Once"])
    if archetype == "Self-Directed Value Maximizers":
        return rng.choice(["Never", "Once", "Two to three times"])
    return rng.choice(["Once", "Two to three times", "Four or more times"])


def planning_style(archetype: str) -> str:
    mapping = {
        "Supported First-Time Discoverers": "I want step-by-step guidance and reassurance",
        "Occasion-Led Memory Makers": "I want a recommended structure but still want control",
        "Self-Directed Value Maximizers": "I prefer to research and build the trip myself",
        "Premium Seamless Indulgers": "I prefer to delegate most of the planning to an expert",
    }
    return mapping[archetype]


def archetype_offer(archetype: str) -> str:
    mapping = {
        "Supported First-Time Discoverers": "Curated itinerary with optional support",
        "Occasion-Led Memory Makers": "Curated itinerary with optional support",
        "Self-Directed Value Maximizers": "Modular trip builder",
        "Premium Seamless Indulgers": "Premium concierge service",
    }
    return mapping[archetype]


def archetype_statement(archetype: str) -> str:
    mapping = {
        "Supported First-Time Discoverers": "I want clear support because I do not want to get Paris wrong.",
        "Occasion-Led Memory Makers": "I want the trip to feel special because it marks an important moment.",
        "Self-Directed Value Maximizers": "I want flexibility and strong value without paying for unnecessary extras.",
        "Premium Seamless Indulgers": "I want the trip to feel effortless and premium from start to finish.",
    }
    return mapping[archetype]


def rate_range(rng: random.Random, low: int, high: int) -> int:
    return rng.randint(low, high)


def matrix_values(archetype: str, rng: random.Random) -> dict[str, int]:
    if archetype == "Supported First-Time Discoverers":
        return {
            "q13_stay": rate_range(rng, 4, 5),
            "q13_neighborhoods": rate_range(rng, 4, 5),
            "q13_prebook": rate_range(rng, 3, 5),
            "q13_cost": rate_range(rng, 3, 4),
            "q13_experiences": rate_range(rng, 4, 5),
            "q13_trust": rate_range(rng, 3, 5),
            "q13_coordination": rate_range(rng, 4, 5),
        }
    if archetype == "Occasion-Led Memory Makers":
        return {
            "q13_stay": rate_range(rng, 3, 4),
            "q13_neighborhoods": rate_range(rng, 3, 4),
            "q13_prebook": rate_range(rng, 3, 4),
            "q13_cost": rate_range(rng, 2, 4),
            "q13_experiences": rate_range(rng, 4, 5),
            "q13_trust": rate_range(rng, 3, 4),
            "q13_coordination": rate_range(rng, 3, 5),
        }
    if archetype == "Self-Directed Value Maximizers":
        return {
            "q13_stay": rate_range(rng, 2, 4),
            "q13_neighborhoods": rate_range(rng, 2, 4),
            "q13_prebook": rate_range(rng, 2, 3),
            "q13_cost": rate_range(rng, 4, 5),
            "q13_experiences": rate_range(rng, 2, 4),
            "q13_trust": rate_range(rng, 3, 4),
            "q13_coordination": rate_range(rng, 2, 3),
        }
    return {
        "q13_stay": rate_range(rng, 2, 3),
        "q13_neighborhoods": rate_range(rng, 2, 3),
        "q13_prebook": rate_range(rng, 2, 3),
        "q13_cost": rate_range(rng, 1, 3),
        "q13_experiences": rate_range(rng, 2, 3),
        "q13_trust": rate_range(rng, 3, 5),
        "q13_coordination": rate_range(rng, 3, 4),
    }


def q15_barriers(archetype: str) -> list[str]:
    mapping = {
        "Supported First-Time Discoverers": [
            "It feels overwhelming to plan",
            "I am unsure where to stay",
            "I do not know which provider to trust",
        ],
        "Occasion-Led Memory Makers": [
            "I do not know which provider to trust",
            "It feels overwhelming to plan",
            "Total cost feels too high",
        ],
        "Self-Directed Value Maximizers": [
            "Total cost feels too high",
            "I want more flexible options",
            "I would rather choose another destination",
        ],
        "Premium Seamless Indulgers": [
            "I do not know which provider to trust",
            "I worry the experience will feel too touristy",
            "Travel timing is difficult",
        ],
    }
    return mapping[archetype]


def q16_values(archetype: str, rng: random.Random) -> dict[str, int]:
    if archetype == "Supported First-Time Discoverers":
        return {
            "q16_guidance": rate_range(rng, 4, 5),
            "q16_diy": rate_range(rng, 1, 3),
            "q16_special": rate_range(rng, 3, 4),
            "q16_hidden_fees": rate_range(rng, 3, 4),
            "q16_premium": rate_range(rng, 2, 3),
            "q16_proof": rate_range(rng, 4, 5),
        }
    if archetype == "Occasion-Led Memory Makers":
        return {
            "q16_guidance": rate_range(rng, 3, 4),
            "q16_diy": rate_range(rng, 2, 3),
            "q16_special": rate_range(rng, 5, 5),
            "q16_hidden_fees": rate_range(rng, 3, 4),
            "q16_premium": rate_range(rng, 3, 5),
            "q16_proof": rate_range(rng, 4, 5),
        }
    if archetype == "Self-Directed Value Maximizers":
        return {
            "q16_guidance": rate_range(rng, 2, 3),
            "q16_diy": rate_range(rng, 4, 5),
            "q16_special": rate_range(rng, 2, 4),
            "q16_hidden_fees": rate_range(rng, 4, 5),
            "q16_premium": rate_range(rng, 1, 2),
            "q16_proof": rate_range(rng, 3, 4),
        }
    return {
        "q16_guidance": rate_range(rng, 3, 4),
        "q16_diy": rate_range(rng, 1, 2),
        "q16_special": rate_range(rng, 3, 4),
        "q16_hidden_fees": rate_range(rng, 2, 3),
        "q16_premium": rate_range(rng, 5, 5),
        "q16_proof": rate_range(rng, 4, 5),
    }


def q17_appeal(archetype: str, rng: random.Random) -> dict[str, int]:
    best = archetype_offer(archetype)
    options = {
        "q17_fixed_package": 2,
        "q17_modular": 2,
        "q17_curated_support": 2,
        "q17_concierge": 2,
        "q17_self_service": 2,
    }
    if best == "Fixed package":
        options["q17_fixed_package"] = 5
    if best == "Modular trip builder":
        options["q17_modular"] = 5
    if best == "Curated itinerary with optional support":
        options["q17_curated_support"] = 5
    if best == "Premium concierge service":
        options["q17_concierge"] = 5
    if best == "Self-service tools":
        options["q17_self_service"] = 5
    if archetype == "Supported First-Time Discoverers":
        options["q17_fixed_package"] = 3
        options["q17_modular"] = 2
        options["q17_self_service"] = 2
    elif archetype == "Occasion-Led Memory Makers":
        options["q17_concierge"] = 4
        options["q17_fixed_package"] = 2
    elif archetype == "Self-Directed Value Maximizers":
        options["q17_self_service"] = 4
        options["q17_curated_support"] = 3
        options["q17_concierge"] = 1
    elif archetype == "Premium Seamless Indulgers":
        options["q17_curated_support"] = 4
        options["q17_fixed_package"] = 2
        options["q17_self_service"] = 1
    return {key: max(1, min(5, value + rng.choice([0, 0, 0, 1, -1]))) for key, value in options.items()}


def q19_top3(archetype: str) -> list[str]:
    mapping = {
        "Supported First-Time Discoverers": [
            "Clear neighborhood guidance",
            "Sample itineraries",
            "Reviews from similar travelers",
        ],
        "Occasion-Led Memory Makers": [
            "Reviews from similar travelers",
            "Sample itineraries",
            "Access to human support",
        ],
        "Self-Directed Value Maximizers": [
            "Transparent total pricing",
            "Clear neighborhood guidance",
            "Flexible cancellation terms",
        ],
        "Premium Seamless Indulgers": [
            "Access to human support",
            "Premium partner brands",
            "Exclusive local experiences",
        ],
    }
    return mapping[archetype]


def q20_support(archetype: str) -> list[str]:
    mapping = {
        "Supported First-Time Discoverers": [
            "Personalized itinerary planning",
            "Hotel and neighborhood matching",
            "Restaurant and experience recommendations",
        ],
        "Occasion-Led Memory Makers": [
            "Personalized itinerary planning",
            "Restaurant and experience recommendations",
            "On-trip support",
        ],
        "Self-Directed Value Maximizers": [
            "Hotel and neighborhood matching",
            "Restaurant and experience recommendations",
        ],
        "Premium Seamless Indulgers": [
            "Personalized itinerary planning",
            "Airport transfer and logistics coordination",
            "Priority booking access",
            "On-trip support",
        ],
    }
    return mapping[archetype]


def q22_spend(archetype: str) -> list[str]:
    mapping = {
        "Supported First-Time Discoverers": ["Hotel location", "Special experiences", "Convenience and planning support"],
        "Occasion-Led Memory Makers": ["Hotel quality", "Dining", "Special experiences"],
        "Self-Directed Value Maximizers": ["Hotel location", "Special experiences", "Flights"],
        "Premium Seamless Indulgers": ["Hotel quality", "Special experiences", "Convenience and planning support"],
    }
    return mapping[archetype]


def q23_attitude(archetype: str) -> str:
    mapping = {
        "Supported First-Time Discoverers": "I want the best overall value",
        "Occasion-Led Memory Makers": "I will spend more for memorable moments",
        "Self-Directed Value Maximizers": "I want the best overall value",
        "Premium Seamless Indulgers": "I will spend more for seamless premium quality",
    }
    return mapping[archetype]


def q25_values(archetype: str, rng: random.Random) -> dict[str, int]:
    if archetype == "Supported First-Time Discoverers":
        return {
            "q25_expertise": rate_range(rng, 4, 5),
            "q25_emotional": rate_range(rng, 3, 4),
            "q25_control": rate_range(rng, 2, 3),
            "q25_hassle": rate_range(rng, 3, 4),
        }
    if archetype == "Occasion-Led Memory Makers":
        return {
            "q25_expertise": rate_range(rng, 3, 4),
            "q25_emotional": rate_range(rng, 5, 5),
            "q25_control": rate_range(rng, 2, 3),
            "q25_hassle": rate_range(rng, 3, 5),
        }
    if archetype == "Self-Directed Value Maximizers":
        return {
            "q25_expertise": rate_range(rng, 2, 3),
            "q25_emotional": rate_range(rng, 2, 3),
            "q25_control": rate_range(rng, 4, 5),
            "q25_hassle": rate_range(rng, 1, 3),
        }
    return {
        "q25_expertise": rate_range(rng, 3, 4),
        "q25_emotional": rate_range(rng, 3, 4),
        "q25_control": rate_range(rng, 1, 2),
        "q25_hassle": rate_range(rng, 5, 5),
    }


def q26_likelihood(archetype: str, rng: random.Random) -> int:
    if archetype == "Supported First-Time Discoverers":
        return rate_range(rng, 7, 9)
    if archetype == "Occasion-Led Memory Makers":
        return rate_range(rng, 7, 9)
    if archetype == "Self-Directed Value Maximizers":
        return rate_range(rng, 5, 8)
    return rate_range(rng, 7, 10)


def open_texts(archetype: str, rng: random.Random) -> tuple[str, str]:
    positives = {
        "Supported First-Time Discoverers": [
            "A clear Paris itinerary with neighborhood guidance and transparent pricing would make me more likely to book.",
            "I would respond to strong reviews from similar US travelers and concrete examples of what is included.",
        ],
        "Occasion-Led Memory Makers": [
            "I would be more likely to book if the trip felt tailored to the occasion and not like a generic package.",
            "Examples of memorable experiences and responsive support would increase my likelihood to book.",
        ],
        "Self-Directed Value Maximizers": [
            "I would book if the company clearly saved me time while still giving me control and transparent pricing.",
            "A modular offer with visible value versus booking separately would increase my likelihood.",
        ],
        "Premium Seamless Indulgers": [
            "I would be more likely to book if the company demonstrated premium service, local expertise, and seamless execution.",
            "High-touch support and premium partner quality would make me more likely to commit.",
        ],
    }
    negatives = {
        "Supported First-Time Discoverers": [
            "Vague inclusions or generic recommendations would reduce my likelihood to book.",
            "If I could not tell whether the company really knew Paris, I would hesitate.",
        ],
        "Occasion-Led Memory Makers": [
            "A package that feels generic or not tailored to the moment would reduce my interest.",
            "If the experience felt touristy or impersonal, I would not book.",
        ],
        "Self-Directed Value Maximizers": [
            "Hidden fees or limited flexibility would reduce my likelihood to book.",
            "If the company tried to lock me into rigid packages, I would rather plan it myself.",
        ],
        "Premium Seamless Indulgers": [
            "Slow response, unclear service standards, or ordinary recommendations would reduce my likelihood.",
            "If the premium price was not matched by quality and support, I would not book.",
        ],
    }
    return rng.choice(positives[archetype]), rng.choice(negatives[archetype])


def q6_trip_stage(archetype: str, rng: random.Random) -> str:
    choices = {
        "Supported First-Time Discoverers": ["Seriously considering", "Actively planning", "Just browsing ideas"],
        "Occasion-Led Memory Makers": ["Actively planning", "Seriously considering", "Already booked"],
        "Self-Directed Value Maximizers": ["Seriously considering", "Just browsing ideas", "Actively planning"],
        "Premium Seamless Indulgers": ["Actively planning", "Already booked", "Seriously considering"],
    }
    return rng.choice(choices[archetype])


def q5_international_trips(archetype: str, rng: random.Random) -> str:
    if archetype == "Supported First-Time Discoverers":
        return rng.choice(["1", "2", "3"])
    if archetype == "Occasion-Led Memory Makers":
        return rng.choice(["1", "2", "3", "4 or more"])
    if archetype == "Self-Directed Value Maximizers":
        return rng.choice(["2", "3", "4 or more"])
    return rng.choice(["3", "4 or more"])


def q11_timeline(archetype: str, rng: random.Random) -> str:
    if archetype == "Supported First-Time Discoverers":
        return rng.choice(["3 to 5 months", "6 to 8 months"])
    if archetype == "Occasion-Led Memory Makers":
        return rng.choice(["3 to 5 months", "6 to 8 months", "More than 8 months"])
    if archetype == "Self-Directed Value Maximizers":
        return rng.choice(["1 to 2 months", "3 to 5 months"])
    return rng.choice(["3 to 5 months", "6 to 8 months"])


def survey_row(profile: dict) -> dict[str, str]:
    name = profile["full_name"]
    archetype = profile["attributes"]["archetype"]
    rng = stable_rng(name)
    channels = channels_to_survey_choices(profile["attributes"]["channels"])
    income = income_band(profile["demographics"]["occupation"], archetype)
    budget = budget_band(archetype, income, rng)
    q13 = matrix_values(archetype, rng)
    q16 = q16_values(archetype, rng)
    q17 = q17_appeal(archetype, rng)
    q25 = q25_values(archetype, rng)
    q27, q28 = open_texts(archetype, rng)

    return {
        "respondent_id": name.lower().replace(" ", "-"),
        "digividual_name": name,
        "archetype": archetype,
        "q1_country": "United States",
        "q2_age_21_plus": "Yes",
        "q3_planning_role": rng.choice(["I make most of the travel decisions", "I share travel decisions with someone else"]),
        "q4_eligibility": "|".join(["I would consider a Paris trip in the next 24 months"] + (["I have visited Paris before"] if prior_visits(archetype, rng) != "Never" else [])),
        "q5_international_leisure_trips": q5_international_trips(archetype, rng),
        "q6_trip_stage": q6_trip_stage(archetype, rng),
        "q7_trip_purpose": q7_purpose(profile, archetype, rng),
        "q8_travel_party": q8_travel_party(profile),
        "q9_prior_paris_visits": prior_visits(archetype, rng),
        "q10_planning_style": planning_style(archetype),
        "q11_planning_timeline": q11_timeline(archetype, rng),
        "q12_channels": "|".join(channels),
        "q13_choosing_where_to_stay": str(q13["q13_stay"]),
        "q13_understanding_neighborhoods": str(q13["q13_neighborhoods"]),
        "q13_knowing_what_to_prebook": str(q13["q13_prebook"]),
        "q13_estimating_total_cost": str(q13["q13_cost"]),
        "q13_deciding_worth_it_experiences": str(q13["q13_experiences"]),
        "q13_trusting_a_provider": str(q13["q13_trust"]),
        "q13_coordinating_trip_parts": str(q13["q13_coordination"]),
        "q14_iconic_landmarks": str(rate_range(rng, 3, 5)),
        "q14_romance_or_celebration": str(5 if archetype == "Occasion-Led Memory Makers" else rate_range(rng, 2, 4)),
        "q14_food_and_culture": str(rate_range(rng, 4, 5)),
        "q14_status_or_bucket_list": str(rate_range(rng, 2, 4)),
        "q14_ease_of_planning": str(4 if archetype == "Supported First-Time Discoverers" else rate_range(rng, 1, 3)),
        "q14_shopping_or_luxury": str(5 if archetype == "Premium Seamless Indulgers" else rate_range(rng, 1, 3)),
        "q14_art_history_museums": str(rate_range(rng, 3, 5)),
        "q15_top_barriers": "|".join(q15_barriers(archetype)),
        "q16_pay_for_guidance": str(q16["q16_guidance"]),
        "q16_enjoy_diy_planning": str(q16["q16_diy"]),
        "q16_trip_feels_special": str(q16["q16_special"]),
        "q16_sensitive_to_hidden_fees": str(q16["q16_hidden_fees"]),
        "q16_pay_for_premium": str(q16["q16_premium"]),
        "q16_need_reviews_or_proof": str(q16["q16_proof"]),
        "q17_fixed_package_appeal": str(q17["q17_fixed_package"]),
        "q17_modular_builder_appeal": str(q17["q17_modular"]),
        "q17_curated_support_appeal": str(q17["q17_curated_support"]),
        "q17_concierge_appeal": str(q17["q17_concierge"]),
        "q17_self_service_appeal": str(q17["q17_self_service"]),
        "q18_best_offer_fit": archetype_offer(archetype),
        "q19_top_confidence_factors": "|".join(q19_top3(archetype)),
        "q20_support_would_pay_for": "|".join(q20_support(archetype)),
        "q21_total_trip_budget": budget,
        "q22_spend_more_on": "|".join(q22_spend(archetype)),
        "q23_price_value_attitude": q23_attitude(archetype),
        "q24_self_description": archetype_statement(archetype),
        "q25_need_expertise": str(q25["q25_expertise"]),
        "q25_emotional_significance": str(q25["q25_emotional"]),
        "q25_want_control": str(q25["q25_control"]),
        "q25_pay_to_avoid_hassle": str(q25["q25_hassle"]),
        "q26_booking_likelihood": str(q26_likelihood(archetype, rng)),
        "q27_open_text_more_likely": q27,
        "q28_open_text_less_likely": q28,
        "q29_age_range": profile["demographics"]["age_range"],
        "q30_us_region": region_from_location(profile["demographics"]["location"]),
        "q31_household_income": income,
    }


def run_simulation(study_slug: str) -> tuple[Path, Path]:
    study_root = ROOT / "studies" / study_slug
    profiles_path = study_root / "design" / "digividual-profiles.yaml"
    if not profiles_path.exists():
        raise RepoValidationError(f"Missing digividual profiles file: {profiles_path}")

    document = load_yaml_file(profiles_path)
    profiles = document.get("digividual_profiles")
    if not isinstance(profiles, list) or not profiles:
        raise RepoValidationError(f"No digividual profiles found in: {profiles_path}")

    rows = [survey_row(profile) for profile in profiles]
    logs_dir = study_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    csv_path = logs_dir / OUTPUT_CSV
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    notes_path = logs_dir / OUTPUT_NOTES
    notes_path.write_text(
        "# Simulated Survey Notes\n\n"
        "This file documents a synthetic survey run generated from the study's digividual profiles.\n\n"
        "- Source: `design/digividual-profiles.yaml`\n"
        "- Output: `logs/simulated-survey-responses.csv`\n"
        "- Status: Synthetic and simulated\n"
        "- Interpretation: Use for AI-based scenario modeling and internal concept testing only.\n"
        "- Limitation: These responses are not fieldwork evidence and must not be presented as real respondent data.\n",
        encoding="utf-8",
    )

    return csv_path, notes_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a synthetic survey response set from digividual profiles."
    )
    parser.add_argument("study_slug", help="Study slug to simulate.")
    args = parser.parse_args()

    csv_path, notes_path = run_simulation(args.study_slug)
    print(csv_path)
    print(notes_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
