import plotly.express as px
import streamlit as st
from dashboard.components import render_finding_card, render_page_header, render_story_panel, style_plotly_fig
from dashboard.data_loader import load_primary_dataset, load_table


def render_statistics_page() -> None:
    render_page_header(
        "Section 04 • Key Statistical Findings",
        "Statistical Insights (1981–2024)",
        "Plain-language answers to the project's core statistical questions, distinguishing real trends from coincidence.",
    )

    trend_df = load_table("trend_tests_results.csv")
    corr_df = load_table("correlation_analysis_results.csv")
    decomp_df = load_table("production_decomposition_periods.csv")
    primary_df = load_primary_dataset()

    c1, c2 = st.columns(2)
    with c1:
        render_finding_card(
            "1. Rice production increased significantly",
            "National rice output rose strongly over 1981–2024 (+23,275 tonnes/year on average), driven primarily by post-war land expansion.",
        )
        render_finding_card(
            "2. Annual rainfall showed no long-term trend",
            "CHIRPS rainfall fluctuated year to year around 2,930 mm/year, with no statistically significant upward or downward trend.",
        )
        render_finding_card(
            "3. Surface temperature warmed steadily",
            "NASA POWER temperature data indicates a statistically significant warming trend of about +0.26 °C per decade.",
        )
    with c2:
        render_finding_card(
            "4. Climate indicators did not explain rice yield",
            "Although temperature increased over the study period, the analysis did not find statistically significant evidence that annual rainfall or temperature were associated with rice yield.",
        )
        render_finding_card(
            "5. Why production and temperature correlate",
            "Total production and temperature have a positive association only because both trended upward over the same 44 years—not because warmer weather caused higher rice output.",
        )
        render_finding_card(
            "6. Area expansion drove 87.65% of growth",
            "Exact decomposition attributes 87.65% of net production growth to cultivating more land and 12.35% to higher yield per hectare.",
        )

    fig_sc = px.scatter(
        primary_df,
        x="chirps_wet_season_mm",
        y="rice_yield_tonnes_per_ha",
        color="year",
        title="Rice Yield vs. Wet-Season Rainfall (No Significant Association)",
        labels={"chirps_wet_season_mm": "Wet-Season Rainfall (mm, May–Nov)", "rice_yield_tonnes_per_ha": "Rice Yield (tonnes/ha)"},
    )
    style_plotly_fig(fig_sc, height=360, show_legend=False)
    st.plotly_chart(fig_sc, use_container_width=True)

    render_story_panel(
        what_shows="Years with higher wet-season rainfall do not consistently produce higher national rice yields.",
        why_matters="Non-climatic factors—such as the 1991–2002 civil war, seed access, and farming practices—likely outweigh national annual rainfall averages.",
        finding="This null result is scientifically important: national climate totals alone do not explain year-to-year yield changes.",
        source="FAOSTAT QCL & CHIRPS v3.0 (1981–2024, n = 44).",
    )

    with st.expander("Technical Statistical Details (Trend Tests, FDR-Adjusted Correlations & Decomposition)"):
        st.caption("Exact p-values and Benjamini–Hochberg false discovery rate (FDR) adjustments from Milestone 3.")
        st.markdown("**Trend Tests (OLS & Mann–Kendall)**")
        st.dataframe(trend_df[["variable", "n", "ols_slope_per_yr", "ols_p_value", "mk_tau", "mk_p_value"]].round(4), use_container_width=True, hide_index=True)
        st.markdown("**Key Correlations (Pearson r, Spearman ρ & FDR-Adjusted p-values)**")
        st.dataframe(corr_df[["target", "predictor", "n", "pearson_r", "pearson_fdr_p", "spearman_rho", "spearman_fdr_p"]].round(4), use_container_width=True, hide_index=True)
        st.markdown("**Production Decomposition by Period**")
        st.dataframe(decomp_df.round(2), use_container_width=True, hide_index=True)
