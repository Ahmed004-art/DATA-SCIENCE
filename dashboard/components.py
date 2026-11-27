import plotly.graph_objects as go
import streamlit as st
from dashboard.styles import (
    BORDER_SUBTLE,
    CARD_BG,
    SURFACE_ELEVATED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def render_page_header(kicker: str, title: str, description: str) -> None:
    st.markdown(
        f'<div class="page-banner"><div class="page-kicker">{kicker}</div><div class="page-title">{title}</div><p class="page-desc">{description}</p></div>',
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, note: str) -> None:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def render_story_panel(what_shows: str, why_matters: str, finding: str, source: str = "") -> None:
    src_html = (
        f'<div style="margin-top:0.5rem;font-size:0.78rem;color:{TEXT_SECONDARY};"><strong>Source:</strong> {source}</div>'
        if source
        else ""
    )
    st.markdown(
        f'<div class="story-card"><div class="story-grid"><div><div class="story-label">What the chart shows</div><div>{what_shows}</div></div><div><div class="story-label">Why it matters</div><div>{why_matters}</div></div><div><div class="story-label">Research finding</div><div>{finding}</div></div></div>{src_html}</div>',
        unsafe_allow_html=True,
    )


def render_finding_card(title: str, body: str) -> None:
    st.markdown(
        f'<div class="finding-card"><div class="finding-title">{title}</div><div class="finding-body">{body}</div></div>',
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, height: int = 360, show_legend: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=TEXT_PRIMARY),
        title_font=dict(size=13.5, color=TEXT_PRIMARY),
        title=dict(y=0.96, x=0.01, xanchor="left"),
        height=height,
        margin=dict(l=24, r=24, t=58, b=56),
        showlegend=show_legend,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="left",
            x=0,
            font=dict(color=TEXT_PRIMARY, size=11),
            bgcolor="rgba(25,39,32,0.85)",
        ),
        hoverlabel=dict(
            bgcolor=SURFACE_ELEVATED,
            bordercolor=BORDER_SUBTLE,
            font=dict(color=TEXT_PRIMARY, size=12),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER_SUBTLE,
        zeroline=False,
        tickfont=dict(color=TEXT_SECONDARY),
        title_font=dict(color=TEXT_PRIMARY),
    )
    fig.update_yaxes(
        gridcolor="#25382E",
        linecolor=BORDER_SUBTLE,
        zeroline=False,
        tickfont=dict(color=TEXT_SECONDARY),
        title_font=dict(color=TEXT_PRIMARY),
    )
    return fig
