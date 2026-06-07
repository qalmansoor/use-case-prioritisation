import io
import streamlit as st
import plotly.graph_objects as go
from use_cases import DIMENSIONS, SUGGESTED_USE_CASES, SECTORS
from scorer import compute_scores, rank_use_cases, QUADRANT_META, QUADRANT_ORDER
from report_generator import generate_report

st.set_page_config(
    page_title="AI Use Case Prioritisation | GCC Energy",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; background-color: #F5F7FA; color: #0D1B2A; }
    .stApp { background: #F5F7FA; }

    .hero-container {
        background: linear-gradient(135deg, #003366 0%, #004080 60%, #005599 100%);
        border-radius: 16px; padding: 52px 60px; margin-bottom: 36px;
        position: relative; overflow: hidden;
    }
    .hero-container::after {
        content: '⚡'; position: absolute; right: 60px; top: 50%;
        transform: translateY(-50%); font-size: 100px; opacity: 0.10;
    }
    .hero-tag {
        display: inline-block; background: rgba(255,255,255,0.15);
        border: 1px solid rgba(255,255,255,0.3); color: #A8D5FF;
        font-size: 11px; font-weight: 600; letter-spacing: 2.5px;
        text-transform: uppercase; padding: 6px 14px; border-radius: 4px; margin-bottom: 20px;
    }
    .hero-title { font-size: 42px; font-weight: 700; color: #FFF; line-height: 1.15; margin: 0 0 16px 0; }
    .hero-title span { color: #4FC3F7; }
    .hero-subtitle { font-size: 16px; color: rgba(255,255,255,0.75); line-height: 1.7; max-width: 620px; margin: 0 0 20px 0; }
    .methodology-note { font-size: 12px; color: rgba(255,255,255,0.45); font-style: italic; border-left: 2px solid rgba(79,195,247,0.5); padding-left: 12px; }

    .section-header { font-size: 22px; font-weight: 700; color: #003366; margin: 36px 0 6px 0; }
    .section-sub { font-size: 14px; color: #6B7280; margin-bottom: 24px; }

    .card { background: #FFFFFF; border: 1px solid #E5E9F0; border-radius: 12px; padding: 28px 32px; margin-bottom: 20px; box-shadow: 0 1px 4px rgba(0,51,102,0.05); }
    .card-accent { border-left: 4px solid #003366; }
    .card-cyan   { border-left: 4px solid #4FC3F7; }
    .card-warning { border-left: 4px solid #F59E0B; background: #FFFBEB; }

    .dim-number { font-size: 11px; font-weight: 600; color: #4FC3F7; letter-spacing: 2px; text-transform: uppercase; }
    .dim-title  { font-size: 17px; font-weight: 700; color: #003366; margin: 4px 0 4px 0; }
    .dim-desc   { font-size: 13px; color: #6B7280; font-style: italic; margin-bottom: 14px; padding-bottom: 14px; border-bottom: 1px solid #F0F2F5; }

    .uc-badge {
        display: inline-flex; align-items: center; gap: 8px;
        background: #EEF4FF; border: 1px solid #C7D9F5; border-radius: 8px;
        padding: 8px 14px; margin-bottom: 8px; width: 100%;
        font-size: 14px; font-weight: 500; color: #003366;
    }

    .progress-bar-bg { background: #EEF0F5; border-radius: 4px; height: 6px; width: 100%; margin: 8px 0 20px 0; }
    .progress-bar-fill { height: 6px; border-radius: 4px; background: linear-gradient(90deg, #003366, #4FC3F7); }

    .report-wrapper {
        background: #FFFFFF; border: 1px solid #E5E9F0;
        border-top: 4px solid #003366; border-radius: 12px;
        padding: 40px 48px; margin-top: 24px;
        box-shadow: 0 2px 12px rgba(0,51,102,0.08);
        color: #0D1B2A; line-height: 1.75;
    }
    .report-wrapper h2 { font-size: 20px; font-weight: 700; color: #003366; margin-top: 32px; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 2px solid #EEF4FF; }
    .report-wrapper h3 { font-size: 16px; font-weight: 600; color: #003366; margin-top: 22px; margin-bottom: 6px; }
    .report-wrapper p  { font-size: 15px; color: #1A2B3C; margin-bottom: 14px; }
    .report-wrapper strong { color: #003366; }
    .report-wrapper ul, .report-wrapper ol { padding-left: 20px; margin-bottom: 14px; }
    .report-wrapper li { font-size: 15px; color: #1A2B3C; margin-bottom: 6px; }
    .report-wrapper hr { border: none; border-top: 1px solid #EEF0F5; margin: 24px 0; }

    .stButton > button {
        background: linear-gradient(135deg, #003366, #0055A4);
        color: white; border: none; border-radius: 8px;
        font-family: 'IBM Plex Sans', sans-serif; font-weight: 600;
        font-size: 15px; padding: 14px 36px; width: 100%;
        transition: opacity 0.2s; box-shadow: 0 2px 8px rgba(0,51,102,0.3);
    }
    .stButton > button:hover { opacity: 0.88; }
    .stButton > button:disabled { background: #D1D5DB; color: #9CA3AF; box-shadow: none; }

    .stTextInput input { border: 1px solid #E5E9F0 !important; border-radius: 8px !important; background: #FFF !important; color: #0D1B2A !important; }
    .stSelectbox > div > div { border: 1px solid #E5E9F0 !important; border-radius: 8px !important; background: #FFF !important; }

    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ──
_defaults = {
    "stage": 1,
    "org_name": "",
    "org_sector": "Oil & Gas Upstream",
    "use_cases": [],
    "current_uc_index": 0,
    "add_counter": 0,
    "results": None,
    "report_text": None,
}
for _k, _v in _defaults.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


# ── HELPERS ──
def collect_scores_for_uc(idx: int) -> dict:
    scores = {}
    for dim in DIMENSIONS:
        val = st.session_state.get(f"score_{idx}_{dim['id']}")
        if val:
            try:
                scores[dim["id"]] = int(val.split(" — ")[0])
            except (ValueError, IndexError):
                pass
    return scores


def uc_fully_scored(idx: int) -> bool:
    return all(
        st.session_state.get(f"score_{idx}_{dim['id']}") is not None
        for dim in DIMENSIONS
    )


def clear_scoring_state():
    for key in list(st.session_state.keys()):
        if key.startswith("score_"):
            del st.session_state[key]
    st.session_state.current_uc_index = 0


def build_priority_matrix(results: list) -> go.Figure:
    fig = go.Figure()

    quadrant_shading = [
        (3, 3, 5, 5, "rgba(0,51,102,0.05)"),
        (0, 3, 3, 5, "rgba(0,119,182,0.05)"),
        (3, 0, 5, 3, "rgba(107,114,128,0.04)"),
        (0, 0, 3, 3, "rgba(229,233,240,0.12)"),
    ]
    for x0, y0, x1, y1, color in quadrant_shading:
        fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1,
                      fillcolor=color, line=dict(width=0), layer="below")

    fig.add_shape(type="line", x0=3, y0=0.5, x1=3, y1=5.5,
                  line=dict(color="#CBD5E1", width=1.5, dash="dot"))
    fig.add_shape(type="line", x0=0.5, y0=3, x1=5.5, y1=3,
                  line=dict(color="#CBD5E1", width=1.5, dash="dot"))

    for text, x, y, color in [
        ("ACTIVATE NOW",   4.25, 5.3, "#003366"),
        ("BUILD TOWARD",   1.75, 5.3, "#0077B6"),
        ("CONSIDER LATER", 4.25, 0.7, "#6B7280"),
        ("DEFER",          1.75, 0.7, "#9CA3AF"),
    ]:
        fig.add_annotation(x=x, y=y, text=text, showarrow=False,
                           font=dict(size=9, color=color, family="IBM Plex Sans"),
                           opacity=0.65)

    for quadrant in QUADRANT_ORDER:
        uc_q = [uc for uc in results if uc["quadrant"] == quadrant]
        if not uc_q:
            continue
        color = QUADRANT_META[quadrant]["color"]
        labels = [
            (uc["name"][:22] + "…" if len(uc["name"]) > 25 else uc["name"])
            for uc in uc_q
        ]
        hover = [
            f"<b>{uc['name']}</b><br>"
            f"Quadrant: {uc['quadrant']}<br>"
            f"Value: {uc['value_score']}/5<br>"
            f"Readiness: {uc['readiness_score']}/5<br>"
            f"Composite: {uc['composite_score']}/5"
            for uc in uc_q
        ]
        fig.add_trace(go.Scatter(
            x=[uc["readiness_score"] for uc in uc_q],
            y=[uc["value_score"] for uc in uc_q],
            mode="markers+text",
            name=quadrant,
            text=labels,
            textposition="top center",
            textfont=dict(size=10, color="#0D1B2A", family="IBM Plex Sans"),
            hovertemplate="%{customdata}<extra></extra>",
            customdata=hover,
            marker=dict(size=14, color=color, line=dict(color="white", width=2)),
        ))

    fig.update_layout(
        xaxis=dict(
            title="Internal Delivery Readiness →",
            range=[0.5, 5.5], tickvals=[1, 2, 3, 4, 5],
            gridcolor="#F0F2F5", zeroline=False,
            titlefont=dict(size=13, color="#003366", family="IBM Plex Sans"),
        ),
        yaxis=dict(
            title="Strategic & Business Value →",
            range=[0.5, 5.5], tickvals=[1, 2, 3, 4, 5],
            gridcolor="#F0F2F5", zeroline=False,
            titlefont=dict(size=13, color="#003366", family="IBM Plex Sans"),
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        legend=dict(
            orientation="h", yanchor="bottom", y=-0.22,
            xanchor="center", x=0.5,
            font=dict(size=11, family="IBM Plex Sans"),
        ),
        margin=dict(l=60, r=40, t=20, b=90),
        height=540,
        font=dict(family="IBM Plex Sans"),
    )
    return fig


def render_ranked_table(results: list) -> str:
    q_style = {
        "Activate Now":   ("#003366", "#EEF4FF"),
        "Build Toward":   ("#0077B6", "#EFF8FF"),
        "Consider Later": ("#6B7280", "#F3F4F6"),
        "Defer":          ("#9CA3AF", "#F9FAFB"),
    }
    rows = ""
    for i, uc in enumerate(results):
        tc, bc = q_style.get(uc["quadrant"], ("#6B7280", "#F9FAFB"))
        ownership = uc.get("scores", {}).get("internal_ownership", "—")
        bg = "#FFFFFF" if i % 2 == 0 else "#FAFBFC"
        rows += f"""
        <tr style="background:{bg}; border-bottom:1px solid #F0F2F5;">
          <td style="padding:11px 14px; font-size:12px; color:#9CA3AF; font-family:'IBM Plex Mono',monospace;">{i+1}</td>
          <td style="padding:11px 14px; font-size:14px; color:#0D1B2A; font-weight:500;">{uc['name']}</td>
          <td style="padding:11px 14px;">
            <span style="background:{bc}; color:{tc}; padding:3px 10px; border-radius:4px; font-size:10px; font-weight:700; letter-spacing:0.5px;">{uc['quadrant'].upper()}</span>
          </td>
          <td style="padding:11px 14px; text-align:center; font-family:'IBM Plex Mono',monospace; font-size:13px;">{uc['value_score']}</td>
          <td style="padding:11px 14px; text-align:center; font-family:'IBM Plex Mono',monospace; font-size:13px;">{uc['readiness_score']}</td>
          <td style="padding:11px 14px; text-align:center; font-family:'IBM Plex Mono',monospace; font-size:13px;">{ownership}</td>
          <td style="padding:11px 14px; text-align:center; font-family:'IBM Plex Mono',monospace; font-size:15px; font-weight:700; color:#003366;">{uc['composite_score']}</td>
        </tr>"""
    return f"""
    <div style="overflow-x:auto; margin-top:8px;">
    <table style="width:100%; border-collapse:collapse; font-family:'IBM Plex Sans',sans-serif;">
      <thead>
        <tr style="background:#003366; color:white;">
          <th style="padding:10px 14px; text-align:left; font-size:11px; font-weight:600; letter-spacing:1px; white-space:nowrap;">#</th>
          <th style="padding:10px 14px; text-align:left; font-size:11px; font-weight:600; letter-spacing:1px;">USE CASE</th>
          <th style="padding:10px 14px; text-align:left; font-size:11px; font-weight:600; letter-spacing:1px;">QUADRANT</th>
          <th style="padding:10px 14px; text-align:center; font-size:11px; font-weight:600; letter-spacing:1px; white-space:nowrap;">VALUE</th>
          <th style="padding:10px 14px; text-align:center; font-size:11px; font-weight:600; letter-spacing:1px; white-space:nowrap;">READINESS</th>
          <th style="padding:10px 14px; text-align:center; font-size:11px; font-weight:600; letter-spacing:1px; white-space:nowrap;">OWNERSHIP</th>
          <th style="padding:10px 14px; text-align:center; font-size:11px; font-weight:600; letter-spacing:1px; white-space:nowrap;">SCORE</th>
        </tr>
      </thead>
      <tbody>{rows}</tbody>
    </table>
    </div>"""


# ─────────────────────────────────────────────────────────────────────────────
# STAGE 1 — Organisation & Use Case Setup
# ─────────────────────────────────────────────────────────────────────────────
def show_stage_1():
    st.markdown("""
    <div class="hero-container">
        <div class="hero-tag">Aramco Digital · GCC Energy</div>
        <div class="hero-title">AI Use Case <span>Prioritisation</span></div>
        <div class="hero-subtitle">
            Most organisations have a long list of AI use cases and no disciplined way to sequence them.
            This tool cuts through it — scoring what actually matters in the Saudi energy context:
            business value, national alignment, data readiness, feasibility, and internal ownership.
        </div>
        <div class="methodology-note">
            5 dimensions · Up to 10 use cases · Saudi-calibrated scoring anchors · Consulting-grade output
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown('<div class="card card-accent">', unsafe_allow_html=True)
        st.markdown('<div class="section-header" style="margin-top:0;">Organisation</div>', unsafe_allow_html=True)

        org_name = st.text_input(
            "Organisation name",
            value=st.session_state.org_name,
            placeholder="e.g. Saudi Aramco, ADNOC, SEC",
            key="input_org_name",
            label_visibility="visible",
        )
        st.session_state.org_name = org_name

        sector_options = SECTORS
        sector_idx = sector_options.index(st.session_state.org_sector) if st.session_state.org_sector in sector_options else 0
        sector = st.selectbox("Sector", sector_options, index=sector_idx, key="input_sector")
        st.session_state.org_sector = sector
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card card-cyan">', unsafe_allow_html=True)
        st.markdown("""
        <div class="section-header" style="margin-top:0;">How it works</div>
        <ol style="font-size:14px; color:#374151; line-height:2; padding-left:18px;">
            <li>Add up to 10 AI use cases you're considering</li>
            <li>Score each across 5 GCC-calibrated dimensions</li>
            <li>See your prioritisation matrix and ranked list</li>
            <li>Generate a consulting-grade sequencing report</li>
        </ol>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Your AI Use Cases</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Add 1–10 use cases your organisation is considering. Start with suggested GCC energy use cases or enter your own.</div>', unsafe_allow_html=True)

    use_cases = st.session_state.use_cases

    for i, uc in enumerate(use_cases):
        c1, c2 = st.columns([10, 1])
        with c1:
            st.markdown(f'<div class="uc-badge"><span style="color:#4FC3F7; font-weight:700; font-family:\'IBM Plex Mono\',monospace; font-size:12px;">{i+1:02d}</span> {uc["name"]}</div>', unsafe_allow_html=True)
        with c2:
            if st.button("✕", key=f"remove_{i}_{st.session_state.add_counter}", help="Remove"):
                st.session_state.use_cases.pop(i)
                st.rerun()

    if len(use_cases) < 10:
        st.markdown('<div class="card" style="margin-top:16px;">', unsafe_allow_html=True)
        selector_options = (
            ["— select a suggested use case —"]
            + [uc for uc in SUGGESTED_USE_CASES if uc not in [u["name"] for u in use_cases]]
            + ["✎  Enter a custom use case..."]
        )
        selected_suggestion = st.selectbox(
            "Select or search",
            selector_options,
            index=0,
            key=f"uc_selector_{st.session_state.add_counter}",
            label_visibility="collapsed",
        )

        custom_name = ""
        if selected_suggestion == "✎  Enter a custom use case...":
            custom_name = st.text_input(
                "Custom use case name",
                placeholder="Describe your use case in plain terms",
                key=f"custom_uc_{st.session_state.add_counter}",
                label_visibility="collapsed",
            )

        add_disabled = (
            selected_suggestion == "— select a suggested use case —"
            or (selected_suggestion == "✎  Enter a custom use case..." and not custom_name.strip())
        )

        if st.button("＋  Add to list", disabled=add_disabled, key=f"add_btn_{st.session_state.add_counter}"):
            name = custom_name.strip() if selected_suggestion == "✎  Enter a custom use case..." else selected_suggestion
            uc_id = f"uc_{len(st.session_state.use_cases)}_{st.session_state.add_counter}"
            st.session_state.use_cases.append({"id": uc_id, "name": name, "scores": {}})
            st.session_state.add_counter += 1
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="card card-warning"><b>Maximum reached.</b> Remove a use case to add another.</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    can_start = bool(st.session_state.org_name.strip()) and len(use_cases) >= 1
    if st.button("Start Scoring →", disabled=not can_start):
        clear_scoring_state()
        st.session_state.stage = 2
        st.rerun()

    if not st.session_state.org_name.strip():
        st.caption("Enter your organisation name above to continue.")
    elif len(use_cases) == 0:
        st.caption("Add at least one use case to continue.")


# ─────────────────────────────────────────────────────────────────────────────
# STAGE 2 — Scoring Wizard
# ─────────────────────────────────────────────────────────────────────────────
def show_stage_2():
    use_cases = st.session_state.use_cases
    idx = st.session_state.current_uc_index
    total = len(use_cases)

    progress_pct = idx / total
    progress_bar = f'<div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{int(progress_pct*100)}%"></div></div>'

    st.markdown(f"""
    <div class="hero-container" style="padding:36px 52px;">
        <div class="hero-tag">Scoring {idx + 1} of {total}</div>
        <div class="hero-title" style="font-size:32px; margin-bottom:12px;">
            {st.session_state.org_name} · <span>AI Use Case Assessment</span>
        </div>
        {progress_bar}
        <div style="font-size:13px; color:rgba(255,255,255,0.5);">
            Score each dimension honestly. The tool is calibrated to Saudi energy context — not global averages.
        </div>
    </div>
    """, unsafe_allow_html=True)

    uc = use_cases[idx]

    st.markdown(f"""
    <div class="card card-accent">
        <div class="dim-number">Use Case {idx + 1} of {total}</div>
        <div class="dim-title" style="font-size:22px;">{uc['name']}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-sub">Score this use case across all 5 dimensions. Select the option that best reflects your current organisational reality.</div>', unsafe_allow_html=True)

    for d_idx, dim in enumerate(DIMENSIONS):
        options = [f"{score} — {anchor}" for score, anchor in dim["anchors"].items()]

        st.markdown(f"""
        <div class="card">
            <div class="dim-number">Dimension {d_idx + 1} of 5</div>
            <div class="dim-title">{dim['name']}</div>
            <div class="dim-desc">{dim['description']}</div>
        </div>
        """, unsafe_allow_html=True)

        st.radio(
            label=dim["name"],
            options=options,
            index=None,
            key=f"score_{idx}_{dim['id']}",
            label_visibility="collapsed",
        )

    all_scored = uc_fully_scored(idx)
    if not all_scored:
        st.markdown('<div class="card card-warning" style="margin-top:16px;"><b>Score all 5 dimensions</b> to continue.</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_back, col_next = st.columns([1, 1], gap="medium")

    with col_back:
        back_label = "← Edit Use Cases" if idx == 0 else "← Previous"
        if st.button(back_label, key="btn_back"):
            scores = collect_scores_for_uc(idx)
            st.session_state.use_cases[idx]["scores"] = scores
            if idx == 0:
                st.session_state.stage = 1
            else:
                st.session_state.current_uc_index -= 1
            st.rerun()

    with col_next:
        is_last = idx == total - 1
        next_label = "View Results →" if is_last else "Next Use Case →"
        if st.button(next_label, disabled=not all_scored, key="btn_next"):
            scores = collect_scores_for_uc(idx)
            st.session_state.use_cases[idx]["scores"] = scores
            if is_last:
                all_scored_ucs = compute_scores(st.session_state.use_cases)
                ranked = rank_use_cases(all_scored_ucs)
                st.session_state.results = ranked
                st.session_state.stage = 3
            else:
                st.session_state.current_uc_index += 1
            st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# STAGE 3 — Results
# ─────────────────────────────────────────────────────────────────────────────
def show_stage_3():
    results = st.session_state.results
    org_name = st.session_state.org_name
    org_sector = st.session_state.org_sector

    activate_count = sum(1 for uc in results if uc["quadrant"] == "Activate Now")
    build_count = sum(1 for uc in results if uc["quadrant"] == "Build Toward")

    st.markdown(f"""
    <div class="hero-container">
        <div class="hero-tag">Prioritisation Complete</div>
        <div class="hero-title">{org_name} · <span>AI Priority Matrix</span></div>
        <div class="hero-subtitle">
            {len(results)} use case{"s" if len(results) != 1 else ""} assessed across 5 dimensions.
            {activate_count} ready to activate now · {build_count} require capability investment first.
        </div>
        <div class="methodology-note">
            Axes: Strategic & Business Value (Y) · Internal Delivery Readiness (X) · Threshold: 3.0 on both axes
        </div>
    </div>
    """, unsafe_allow_html=True)

    fig = build_priority_matrix(results)
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "modeBarButtonsToRemove": [
                "zoom2d", "pan2d", "select2d", "lasso2d", "zoomIn2d", "zoomOut2d",
                "autoScale2d", "resetScale2d",
            ],
            "toImageButtonOptions": {
                "format": "png",
                "filename": f"{org_name.replace(' ', '_')}_priority_matrix",
                "width": 1400,
                "height": 700,
                "scale": 2,
            },
        },
    )
    st.caption("Use the camera icon ↗ in the chart toolbar to download the matrix as PNG.")

    st.markdown('<div class="section-header">Ranked Use Cases</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Sorted by quadrant priority, then composite score. Ownership = Internal Ownership Potential score (1–5).</div>', unsafe_allow_html=True)
    st.markdown(render_ranked_table(results), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Prioritisation Report</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">A consulting-grade sequencing report with a 90-day activation plan for the top use cases and a capability building roadmap.</div>', unsafe_allow_html=True)

    if st.session_state.report_text:
        st.markdown(f'<div class="report-wrapper">{st.session_state.report_text}</div>', unsafe_allow_html=True)
    else:
        if st.button("Generate Prioritisation Report"):
            with st.spinner("Generating report…"):
                try:
                    report = generate_report(org_name, org_sector, results)
                    st.session_state.report_text = report
                    st.rerun()
                except Exception as e:
                    st.error(f"Report generation failed: {e}")

    st.markdown("<br><br>", unsafe_allow_html=True)
    if st.button("← Start New Assessment"):
        for key in list(st.session_state.keys()):
            if key.startswith("score_") or key.startswith("uc_selector") or key.startswith("custom_uc") or key.startswith("add_btn"):
                del st.session_state[key]
        for k, v in _defaults.items():
            st.session_state[k] = v
        st.rerun()


# ── ROUTER ──
if st.session_state.stage == 1:
    show_stage_1()
elif st.session_state.stage == 2:
    show_stage_2()
elif st.session_state.stage == 3:
    show_stage_3()
