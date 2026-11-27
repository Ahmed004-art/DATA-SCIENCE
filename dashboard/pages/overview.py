import plotly.graph_objects as go
import streamlit as st
from dashboard.components import render_kpi_card, render_story_panel, style_plotly_fig
from dashboard.data_loader import compute_overview_kpis, load_primary_dataset, load_table
from dashboard.styles import LOGO_SVG, PRIMARY_GREEN


def render_overview_page() -> None:
    df = load_primary_dataset()
    trend_df = load_table("trend_tests_results.csv")
    kpis = compute_overview_kpis(df, trend_df)

    st.markdown(
        f'<div class="hero-card"><div style="display:flex;align-items:center;gap:0.75rem;">{LOGO_SVG}<div class="page-kicker" style="margin:0;">Executive Overview</div></div><div class="hero-headline">Sierra Leone Rice Production, Productivity &amp; Climate (1981–2024)</div><p class="page-desc">This dashboard investigates how national rice production, cultivated land, and yield per hectare have evolved alongside rainfall and temperature in Sierra Leone, supporting Sustainable Development Goal 2 (Zero Hunger).</p><div class="pill-row"><span class="pill">Sierra Leone</span><span class="pill">Study Period: 1981–2024</span><span class="pill">SDG 2: Zero Hunger</span></div></div>',
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Rice Production (2024)", f"{kpis['latest_production_t']:,.0f} t", "Latest FAOSTAT annual total")
    with k2:
        render_kpi_card("Rice Yield (2024)", f"{kpis['latest_yield_t_ha']:.3f} t/ha", "Latest FAOSTAT yield per hectare")
    with k3:
        render_kpi_card("Harvested Area (2024)", f"{kpis['latest_area_ha']:,.0f} ha", "Latest FAOSTAT cultivated area")
    with k4:
        render_kpi_card("Avg Annual Rainfall", f"{kpis['avg_annual_rainfall_mm']:,.0f} mm", "CHIRPS mean (1981–2024)")

    fig_prod = go.Figure()
    fig_prod.add_trace(
        go.Scatter(
            x=df["year"],
            y=df["rice_production_tonnes"] / 1e3,
            mode="lines+markers",
            name="Rice Production (Thousand Tonnes)",
            line=dict(color=PRIMARY_GREEN, width=2.8),
            marker=dict(size=5.5, color=PRIMARY_GREEN),
            hovertemplate="Year %{x}<br>Production: %{y:,.1f} thousand tonnes<extra></extra>",
        )
    )
    fig_prod.add_vrect(
        x0=1991, x1=2002, fillcolor="#FBBF24", opacity=0.14, line_width=0,
        annotation_text="Civil War (1991–2002)", annotation_position="top left",
        annotation_font=dict(color="#FDE68A", size=11),
    )
    fig_prod.add_annotation(
        x=2021, y=1978.9, text="2021 Peak: 1,978.9 kt", showarrow=True, arrowhead=2,
        arrowcolor="#A3C98B", ay=-30, font=dict(size=11, color="#A3C98B"),
    )
    fig_prod.update_layout(
        title="National Rice Production in Sierra Leone (1981–2024)",
        xaxis_title="Year",
        yaxis_title="Production (Thousand Tonnes)",
    )
    style_plotly_fig(fig_prod, height=380, show_legend=False)
    st.plotly_chart(fig_prod, use_container_width=True)

    render_story_panel(
        what_shows="Rice output fell during the 1991–2002 civil war (199.1 kt in 2000) and then expanded strongly, peaking at 1,978.9 kt in 2021 and reaching 1,390.8 kt in 2024.",
        why_matters="Knowing whether growth came from planting more land or improving yield per hectare is essential for sustainable food security.",
        finding="About 87.65% of the 1981–2024 net production increase came from expanding harvested land, while yield improvement contributed 12.35%. Use the sidebar to explore production, climate, statistical tests, and experimental forecasting.",
        source="FAOSTAT QCL & CHIRPS v3.0 (1981–2024).",
    )
