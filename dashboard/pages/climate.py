import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dashboard.components import render_kpi_card, render_page_header, render_story_panel, style_plotly_fig
from dashboard.data_loader import dataframe_to_csv_bytes, filter_by_year_range, load_chirps_monthly, load_primary_dataset
from dashboard.styles import ACCENT_BLUE, ACCENT_CRIMSON, PRIMARY_GREEN, SECONDARY_GREEN


def render_climate_page() -> None:
    render_page_header(
        "Section 03 • Rainfall & Temperature Patterns",
        "Climate Intelligence (1981–2024)",
        "Examine national rainfall seasonality and long-term surface temperature trends across Sierra Leone.",
    )

    primary = load_primary_dataset()
    chirps_m = load_chirps_monthly()

    yr_range = st.slider("Filter Climate Years", 1981, 2024, (1981, 2024), key="clim_years")
    f_prim = filter_by_year_range(primary, yr_range[0], yr_range[1])

    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi_card("Average Annual Rainfall", f"{f_prim['annual_rainfall_mm'].mean():,.1f} mm", f"CHIRPS v3.0 ({yr_range[0]}–{yr_range[1]})")
    with k2:
        render_kpi_card("Wet-Season Share (May–Nov)", f"{f_prim['chirps_wet_season_share_pct'].mean():.1f} %", f"Mean wet-season total: {f_prim['chirps_wet_season_mm'].mean():,.1f} mm")
    with k3:
        render_kpi_card("Mean Surface Temperature", f"{f_prim['annual_mean_temperature_c'].mean():.2f} °C", f"NASA POWER ({yr_range[0]}–{yr_range[1]})")

    c1, c2 = st.columns(2)
    with c1:
        fig_r = go.Figure()
        fig_r.add_trace(go.Scatter(x=f_prim["year"], y=f_prim["annual_rainfall_mm"], name="Annual Total (mm)", mode="lines+markers", line=dict(color=ACCENT_BLUE, width=2.2)))
        fig_r.add_trace(go.Scatter(x=f_prim["year"], y=f_prim["chirps_wet_season_mm"], name="Wet Season May–Nov (mm)", mode="lines+markers", line=dict(color=SECONDARY_GREEN, width=2, dash="dash")))
        fig_r.update_layout(title="Annual and Wet-Season Rainfall (mm)", xaxis_title="Year", yaxis_title="Precipitation (mm)")
        style_plotly_fig(fig_r, height=340)
        st.plotly_chart(fig_r, use_container_width=True)

    with c2:
        clim_m = chirps_m[chirps_m["year"].between(yr_range[0], yr_range[1])].groupby("month")["mean_mm"].mean().reset_index()
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        clim_m["month_name"] = [month_names[m - 1] for m in clim_m["month"]]
        clim_m["season"] = ["Wet (May–Nov)" if 5 <= m <= 11 else "Dry (Dec–Apr)" for m in clim_m["month"]]
        fig_m = px.bar(
            clim_m, x="month_name", y="mean_mm", color="season",
            title="Average Monthly Rainfall Distribution (mm/month)",
            labels={"month_name": "Month", "mean_mm": "Rainfall (mm)", "season": "Season"},
            color_discrete_map={"Wet (May–Nov)": PRIMARY_GREEN, "Dry (Dec–Apr)": "#64748B"},
        )
        style_plotly_fig(fig_m, height=340)
        st.plotly_chart(fig_m, use_container_width=True)

    fig_t = go.Figure()
    fig_t.add_trace(go.Scatter(x=f_prim["year"], y=f_prim["annual_mean_temperature_c"], name="Annual Mean Temperature (°C)", mode="lines+markers", line=dict(color=ACCENT_CRIMSON, width=2.2)))
    fig_t.add_trace(go.Scatter(x=f_prim["year"], y=f_prim["nasa_wet_mean_temp_c"], name="Wet-Season Mean Temperature (°C)", mode="lines+markers", line=dict(color=PRIMARY_GREEN, width=2, dash="dash")))
    fig_t.update_layout(title="Surface Air Temperature Trend (°C)", xaxis_title="Year", yaxis_title="Temperature (°C)")
    style_plotly_fig(fig_t, height=330)
    st.plotly_chart(fig_t, use_container_width=True)

    render_story_panel(
        what_shows="Rainfall is heavily concentrated in May–November (92.4% of annual total) with no significant long-term upward or downward trend. Surface temperature shows a steady warming trend (+0.26 °C per decade).",
        why_matters="Stable national rainfall totals can still mask local dry spells, while rising temperatures increase crop heat and evaporation stress.",
        finding="CHIRPS v3.0 is used for rainfall and NASA POWER for temperature. NASA POWER precipitation was excluded as a primary predictor because it diverges sharply from CHIRPS (r = 0.0093).",
        source="CHIRPS v3.0 (UCSB) & NASA POWER (1981–2024).",
    )

    st.download_button(
        "Download Filtered Climate Data (CSV)",
        data=dataframe_to_csv_bytes(f_prim[["year", "annual_rainfall_mm", "chirps_wet_season_mm", "annual_mean_temperature_c", "nasa_wet_mean_temp_c"]]),
        file_name=f"sierra_leone_climate_{yr_range[0]}_{yr_range[1]}.csv",
        mime="text/csv",
    )
