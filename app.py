import importlib
import streamlit as st
from dashboard.styles import LOGO_SVG, inject_custom_css

st.set_page_config(
    page_title="Sierra Leone Rice & Agricultural Intelligence",
    page_icon="SL",
    layout="wide",
    initial_sidebar_state="auto",
)

PAGES = {
    "1. Overview": ("dashboard.pages.overview", "render_overview_page"),
    "2. Rice Production Analytics": ("dashboard.pages.production", "render_production_page"),
    "3. Climate Intelligence": ("dashboard.pages.climate", "render_climate_page"),
    "4. Statistical Insights": ("dashboard.pages.statistics", "render_statistics_page"),
    "5. Predictive Analytics": ("dashboard.pages.predictive", "render_predictive_page"),
    "6. Research & Methodology": ("dashboard.pages.methodology", "render_methodology_page"),
}

WALKTHROUGH_STEPS = [
    ("1. Problem & SDG 2 Context", "1. Overview"),
    ("2. Data Sources & Scope", "6. Research & Methodology"),
    ("3. Rice Production & Area vs. Yield", "2. Rice Production Analytics"),
    ("4. Climate Patterns & Source Audit", "3. Climate Intelligence"),
    ("5. Statistical Tests & Confounding", "4. Statistical Insights"),
    ("6. Experimental ML Evaluation", "5. Predictive Analytics"),
    ("7. Limitations & Policy Takeaways", "6. Research & Methodology"),
]

page_keys = list(PAGES.keys())
qp_page = st.query_params.get("page", "")
default_idx = next((i for i, k in enumerate(page_keys) if k.startswith(qp_page)), 0) if qp_page else 0

with st.sidebar:
    st.markdown(
        f'<div class="brand-lockup">{LOGO_SVG}<div><div class="brand-title">Sierra Leone Rice &amp; Agricultural Intelligence</div><div class="brand-sub">COMP211 Research Platform • SDG 2</div></div></div>',
        unsafe_allow_html=True,
    )

    st.markdown("#### Research Sections")
    selected_page = st.radio(
        "Select Section",
        page_keys,
        index=default_idx,
        label_visibility="collapsed",
    )

    st.markdown("---")
    presentation_mode = st.toggle("Presentation Mode", value=False, help="Expands layout width for classroom or projector demonstration.")

    with st.expander("Guided Walkthrough (7 Steps)"):
        st.caption("Suggested sequence for academic demonstration:")
        for step_label, target_page in WALKTHROUGH_STEPS:
            marker = "▸ " if selected_page == target_page else "• "
            st.markdown(f"<div style='font-size:0.78rem;margin-bottom:0.2rem;'>{marker}{step_label}</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.caption(
        "**Audited Data Coverage**\n\n"
        "• Primary: `1981–2024` (`n = 44`)\n\n"
        "• Extended Solar: `1984–2024` (`n = 41`)\n\n"
        "• Sources: FAOSTAT QCL, CHIRPS v3.0, NASA POWER"
    )

inject_custom_css(presentation_mode=presentation_mode)
mod_name, fn_name = PAGES[selected_page]
getattr(importlib.import_module(mod_name), fn_name)()
