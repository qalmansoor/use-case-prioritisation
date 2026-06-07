from use_cases import DIMENSIONS

QUADRANT_THRESHOLD = 3.0

QUADRANT_META = {
    "Activate Now": {
        "color": "#003366",
        "bg": "rgba(0,51,102,0.07)",
        "description": "High value, high readiness. Launch within 90 days.",
    },
    "Build Toward": {
        "color": "#0077B6",
        "bg": "rgba(0,119,182,0.07)",
        "description": "High value, lower readiness. Invest in capability to execute.",
    },
    "Consider Later": {
        "color": "#6B7280",
        "bg": "rgba(107,114,128,0.07)",
        "description": "Lower value, high readiness. Easy wins but not the priority.",
    },
    "Defer": {
        "color": "#9CA3AF",
        "bg": "rgba(156,163,175,0.07)",
        "description": "Low value, low readiness. Not worth pursuing now.",
    },
}

QUADRANT_ORDER = ["Activate Now", "Build Toward", "Consider Later", "Defer"]

DIM_DISPLAY = {d["id"]: d["name"] for d in DIMENSIONS}


def compute_scores(use_cases: list) -> list:
    scored = []
    for uc in use_cases:
        scores = uc.get("scores", {})

        bv = scores.get("business_value", 0)
        na = scores.get("national_alignment", 0)
        dr = scores.get("data_readiness", 0)
        fe = scores.get("feasibility", 0)
        io = scores.get("internal_ownership", 0)

        value_score = round((bv + na) / 2, 2)
        readiness_score = round((dr + fe + io) / 3, 2)
        composite_score = round((bv + na + dr + fe + io) / 5, 2)

        quadrant = assign_quadrant(value_score, readiness_score)

        top_dim = max(scores, key=scores.get) if scores else None
        bottom_dim = min(scores, key=scores.get) if scores else None

        scored.append({
            **uc,
            "value_score": value_score,
            "readiness_score": readiness_score,
            "composite_score": composite_score,
            "quadrant": quadrant,
            "top_dimension": DIM_DISPLAY.get(top_dim, top_dim),
            "bottom_dimension": DIM_DISPLAY.get(bottom_dim, bottom_dim),
        })

    return scored


def assign_quadrant(value_score: float, readiness_score: float) -> str:
    high_value = value_score >= QUADRANT_THRESHOLD
    high_readiness = readiness_score >= QUADRANT_THRESHOLD
    if high_value and high_readiness:
        return "Activate Now"
    elif high_value and not high_readiness:
        return "Build Toward"
    elif not high_value and high_readiness:
        return "Consider Later"
    else:
        return "Defer"


def rank_use_cases(scored: list) -> list:
    quadrant_priority = {q: i for i, q in enumerate(QUADRANT_ORDER)}
    return sorted(
        scored,
        key=lambda x: (quadrant_priority.get(x["quadrant"], 99), -x["composite_score"]),
    )
