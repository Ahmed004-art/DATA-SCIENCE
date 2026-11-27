import streamlit as st

# Central Dark Theme Design Tokens
BG_MAIN = "#101A17"
BG_SIDEBAR = "#121E19"
CARD_BG = "#192720"
SURFACE_ELEVATED = "#21342A"
TEXT_PRIMARY = "#F0F5F1"
TEXT_SECONDARY = "#B8C8BD"
TEXT_MUTED = "#91A397"
PRIMARY_GREEN = "#55B985"
SECONDARY_GREEN = "#A3C98B"
ACCENT_AMBER = "#FBBF24"
ACCENT_BLUE = "#60A5FA"
ACCENT_CRIMSON = "#F87171"
BORDER_SUBTLE = "#304438"

# Backward-compatible aliases
BG_WARM = BG_MAIN
TEXT_CHARCOAL = TEXT_PRIMARY
MINT_GREEN = PRIMARY_GREEN

LOGO_SVG = '<svg width="38" height="38" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg"><rect width="40" height="40" rx="8" fill="#192720" stroke="#304438" stroke-width="1.5"/><path d="M20 8C15.5 13 14.5 19.5 20 26C25.5 19.5 24.5 13 20 8Z" fill="#55B985"/><path d="M20 26V32" stroke="#F0F5F1" stroke-width="2.2" stroke-linecap="round"/><path d="M11 29H29" stroke="#A3C98B" stroke-width="1.6" stroke-linecap="round"/><circle cx="20" cy="17" r="2.2" fill="#F0F5F1"/></svg>'


def inject_custom_css(presentation_mode: bool = False) -> None:
    max_w = "1380px" if presentation_mode else "1260px"
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {BG_MAIN};
            color: {TEXT_PRIMARY};
            font-family: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        .block-container {{
            padding-top: 1.25rem;
            padding-bottom: 2.5rem;
            max-width: {max_w};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {BG_SIDEBAR};
            border-right: 1px solid {BORDER_SUBTLE};
        }}
        section[data-testid="stSidebar"] * {{
            color: {TEXT_PRIMARY};
        }}
        section[data-testid="stSidebar"] .stCaption,
        section[data-testid="stSidebar"] small {{
            color: {TEXT_SECONDARY} !important;
        }}
        .brand-lockup {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            padding-bottom: 0.75rem;
            border-bottom: 1px solid {BORDER_SUBTLE};
            margin-bottom: 0.85rem;
        }}
        .brand-title {{
            font-size: 0.96rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            line-height: 1.2;
        }}
        .brand-sub {{
            font-size: 0.73rem;
            color: {SECONDARY_GREEN};
            margin-top: 0.14rem;
        }}
        .page-banner {{
            background: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-left: 5px solid {PRIMARY_GREEN};
            border-radius: 8px;
            padding: 1rem 1.3rem;
            margin-bottom: 1.1rem;
        }}
        .page-kicker {{
            font-size: 0.73rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {PRIMARY_GREEN};
        }}
        .page-title {{
            font-size: 1.45rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin: 0.15rem 0 0.25rem 0;
            line-height: 1.25;
        }}
        .page-desc {{
            font-size: 0.92rem;
            color: {TEXT_SECONDARY};
            margin: 0;
            line-height: 1.45;
        }}
        .hero-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-top: 4px solid {PRIMARY_GREEN};
            border-radius: 10px;
            padding: 1.35rem 1.5rem;
            margin-bottom: 1.15rem;
        }}
        .hero-headline {{
            font-size: 1.55rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin: 0.25rem 0 0.45rem 0;
            line-height: 1.25;
        }}
        .pill-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 0.75rem;
        }}
        .pill {{
            background: {SURFACE_ELEVATED};
            color: {SECONDARY_GREEN};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 999px;
            padding: 0.22rem 0.7rem;
            font-size: 0.77rem;
            font-weight: 600;
        }}
        .kpi-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-left: 4px solid {PRIMARY_GREEN};
            border-radius: 8px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.6rem;
            height: 100%;
        }}
        .kpi-label {{
            font-size: 0.74rem;
            color: {TEXT_SECONDARY};
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        .kpi-value {{
            font-size: 1.42rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin: 0.22rem 0 0.18rem 0;
        }}
        .kpi-note {{
            font-size: 0.78rem;
            color: {TEXT_SECONDARY};
            line-height: 1.38;
        }}
        .story-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-left: 4px solid {PRIMARY_GREEN};
            border-radius: 8px;
            padding: 0.95rem 1.15rem;
            margin: 0.55rem 0 1.05rem 0;
            font-size: 0.89rem;
            color: {TEXT_PRIMARY};
            line-height: 1.5;
        }}
        .story-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 0.9rem;
        }}
        .story-label {{
            font-size: 0.73rem;
            font-weight: 700;
            text-transform: uppercase;
            color: {PRIMARY_GREEN};
            letter-spacing: 0.05em;
            margin-bottom: 0.22rem;
        }}
        .disclaimer-box {{
            background: #272011;
            border: 1px solid #6B4F1D;
            border-left: 5px solid {ACCENT_AMBER};
            border-radius: 8px;
            padding: 0.9rem 1.15rem;
            margin-bottom: 1rem;
            color: #FEF3C7;
            font-size: 0.9rem;
            line-height: 1.48;
        }}
        .finding-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 8px;
            padding: 0.95rem 1.1rem;
            margin-bottom: 0.65rem;
        }}
        .finding-title {{
            font-size: 0.88rem;
            font-weight: 700;
            color: {PRIMARY_GREEN};
            margin-bottom: 0.25rem;
        }}
        .finding-body {{
            font-size: 0.85rem;
            color: {TEXT_PRIMARY};
            line-height: 1.45;
        }}
        div[data-testid="stExpander"] {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 8px;
        }}
        div.stDownloadButton > button, div.stButton > button {{
            background-color: {SURFACE_ELEVATED};
            color: {TEXT_PRIMARY};
            border: 1px solid {BORDER_SUBTLE};
        }}
        div.stDownloadButton > button:hover, div.stButton > button:hover {{
            border-color: {PRIMARY_GREEN};
            color: {PRIMARY_GREEN};
        }}
        @media (max-width: 768px) {{
            .hero-headline {{ font-size: 1.25rem; }}
            .page-title {{ font-size: 1.2rem; }}
            .kpi-value {{ font-size: 1.2rem; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
