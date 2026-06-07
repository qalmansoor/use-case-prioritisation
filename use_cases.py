SUGGESTED_USE_CASES = [
    "Predictive maintenance on wellheads and rotating equipment",
    "Energy demand forecasting for grid and load management",
    "ESG reporting and emissions monitoring automation",
    "Turnaround (TAR) planning and scheduling optimisation",
    "Flare gas reduction and combustion efficiency AI",
    "Crew rostering and workforce optimisation",
    "Contract risk analysis and review automation",
    "Corrosion and anomaly detection via computer vision",
    "Pipeline integrity and leak detection monitoring",
    "Refinery yield optimisation and blending AI",
    "Production anomaly detection and early warning",
    "AI-assisted drilling parameter optimisation",
    "Digital twin for facility performance management",
    "Procurement spend analysis and supplier risk scoring",
    "Safety incident prediction and near-miss analysis",
    "Carbon capture and emissions reduction optimisation",
    "Power grid load forecasting and demand response",
    "Internal knowledge management and document search (NLP)",
    "Regulatory compliance monitoring and reporting",
    "Water injection and reservoir management optimisation",
]

DIMENSIONS = [
    {
        "id": "business_value",
        "name": "Business Value",
        "description": "What is the operational or financial impact potential for a GCC energy organisation?",
        "anchors": {
            1: "Marginal efficiency gain with no measurable KPI impact",
            2: "Moderate savings or productivity improvement in one function",
            3: "Clear KPI impact in a core operational area (e.g. uptime, yield, cost)",
            4: "Significant financial return or operational transformation potential",
            5: "Transformational impact on core business — production, safety, or revenue",
        },
    },
    {
        "id": "national_alignment",
        "name": "Vision 2030 / National Priority Alignment",
        "description": "How directly does this use case support Vision 2030, IKTVA, or national AI strategy goals?",
        "anchors": {
            1: "No direct link to national priorities",
            2: "Weak alignment — supports peripheral national goals",
            3: "Supports Vision 2030 goals (localisation, diversification, sustainability)",
            4: "Strong alignment — advances IKTVA, national capability, or energy transition",
            5: "Core national priority — directly supports the organisation's role in Vision 2030 delivery",
        },
    },
    {
        "id": "data_readiness",
        "name": "Data Readiness",
        "description": "Is the data infrastructure in place to execute this use case today?",
        "anchors": {
            1: "No relevant data exists or is accessible",
            2: "Data exists but is siloed, unstructured, or requires significant preparation",
            3: "Data is accessible and mostly clean; some integration work needed",
            4: "Data pipeline is mature; can feed a model with limited preparation",
            5: "Production-quality data infrastructure in place; ready to deploy",
        },
    },
    {
        "id": "feasibility",
        "name": "Implementation Feasibility",
        "description": "How realistic is delivery within 12 months given current technical and organisational capacity?",
        "anchors": {
            1: "Requires 2+ years, major infrastructure, or capabilities not yet present",
            2: "18–24 month horizon; significant change management required",
            3: "12–18 months with a dedicated team and some external support",
            4: "6–12 months with available resources and moderate coordination",
            5: "Initial version deliverable within 90 days with current team",
        },
    },
    {
        "id": "internal_ownership",
        "name": "Internal Ownership Potential",
        "description": "Can your team own, sustain, and iterate on this use case without ongoing external dependency?",
        "anchors": {
            1: "Entirely dependent on external vendor or global consulting firm long-term",
            2: "Internal team can operate but not maintain or improve without external support",
            3: "Partial internal ownership; some capabilities need to be built over 12–18 months",
            4: "Team can own delivery; a clear capability-building path exists",
            5: "Full internal ownership achievable; builds lasting capability within the organisation",
        },
    },
]

DIMENSION_IDS = [d["id"] for d in DIMENSIONS]

SECTORS = [
    "Oil & Gas Upstream",
    "Oil & Gas Downstream / Refining",
    "Power Generation",
    "Transmission & Distribution",
    "Renewables",
    "Water & Desalination",
    "Petrochemicals",
    "LNG & Gas Processing",
    "Energy Holding / Integrated",
]
