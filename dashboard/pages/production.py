import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dashboard.components import render_kpi_card, render_page_header, render_story_panel, style_plotly_fig
from dashboard.data_loader import dataframe_to_csv_bytes, filter_by_year_range, load_primary_dataset, load_table
from dashboard.styles import ACCENT_AMBER, ACCENT_BLUE, PRIMARY_GREEN


def render_production_page() -> None:
    render_page_header(
        "Section 02 • Agricultural Output",
        "Rice Production Analytics (1981–2024)",
        "Track how total rice production, harvested area, and yield per hectare changed over time.",
    )

    df = load_primary_dataset()
    dec_df = load_table("decadal_summary.csv")
    decomp_df = load_table("production_decomposition_periods.csv")

    if "prod_years" not in st.session_state:
        st.session_state["prod_years"] = (1981, 2024)

    fc1, fc2, fc3 = st.columns([2.8, 1.7, 0.9])
    with fc1:
        yr_range = st.slider("Filter Study Years", 1981, 2024, key="prod_years")
    with fc2:
        metric_choice = st.selectbox(
            "Select Primary Indicator",
            ["rice_production_tonnes", "rice_harvested_area_ha", "rice_yield_tonnes_per_ha"],
            format_func=lambda x: {
                "rice_production_tonnes": "Rice Production (tonnes)",
                "rice_harvested_area_ha": "Harvested Area (hectares)",
                "rice_yield_tonnes_per_ha": "Rice Yield (tonnes/ha)",
            }[x],
        )
    with fc3:
        st.write("")
        st.write("")
        if st.button("Reset Filters", key="reset_prod", use_container_width=True):
            st.session_state["prod_years"] = (1981, 2024)
            st.rerun()

    fdf = filter_by_year_range(df, yr_range[0], yr_range[1])

    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi_card("Average Production", f"{fdf['rice_production_tonnes'].mean():,.0f} t", f"{yr_range[0]}–{yr_range[1]} ({len(fdf)} years)")
    with k2:
        peak_row = fdf.loc[fdf["rice_production_tonnes"].idxmax()]
        render_kpi_card("Peak Production", f"{peak_row['rice_production_tonnes']:,.0f} t", f"Recorded in {int(peak_row['year'])}")
    with k3:
        render_kpi_card("Average Rice Yield", f"{fdf['rice_yield_tonnes_per_ha'].mean():.3f} t/ha", f"Range: {fdf['rice_yield_tonnes_per_ha'].min():.3f}–{fdf['rice_yield_tonnes_per_ha'].max():.3f} t/ha")

    fig_main = go.Figure()
    fig_main.add_trace(
        go.Scatter(
            x=fdf["year"], y=fdf[metric_choice], mode="lines+markers",
            line=dict(color=PRIMARY_GREEN, width=2.6), marker=dict(size=6),
            hovertemplate="Year %{x}<br>Value: %{y:,.3f}<extra></extra>",
        )
    )
    fig_main.update_layout(title=f"Selected Indicator ({yr_range[0]}–{yr_range[1]})", xaxis_title="Year", yaxis_title=metric_choice.replace("_", " ").title())
    style_plotly_fig(fig_main, height=340, show_legend=False)
    st.plotly_chart(fig_main, use_container_width=True)

    c_l, c_r = st.columns(2)
    with c_l:
        fig_a = px.line(fdf, x="year", y="rice_harvested_area_ha", markers=True, title="Harvested Area (Hectares)", color_discrete_sequence=[ACCENT_AMBER])
        style_plotly_fig(fig_a, height=300, show_legend=False)
        st.plotly_chart(fig_a, use_container_width=True)
    with c_r:
        fig_y = px.line(fdf, x="year", y="rice_yield_tonnes_per_ha", markers=True, title="Rice Yield (Tonnes per Hectare)", color_discrete_sequence=[ACCENT_BLUE])
        style_plotly_fig(fig_y, height=300, show_legend=False)
        st.plotly_chart(fig_y, use_container_width=True)

    c_dec, c_dcomp = st.columns(2)
    with c_dec:
        fig_dec = px.bar(
            dec_df, x="decade", y="rice_production_tonnes_mean",
            title="Average Rice Production by Decade (tonnes)",
            labels={"decade": "Decade", "rice_production_tonnes_mean": "Mean Production (t)"},
            color_discrete_sequence=[PRIMARY_GREEN],
        )
        style_plotly_fig(fig_dec, height=320, show_legend=False)
        st.plotly_chart(fig_dec, use_container_width=True)

    with c_dcomp:
        fig_decomp = go.Figure()
        fig_decomp.add_trace(go.Bar(name="Area Expansion (%)", x=decomp_df["period"], y=decomp_df["area_share_pct"], marker_color=ACCENT_AMBER, text=decomp_df["area_share_pct"].round(2).astype(str) + "%", textposition="auto"))
        fig_decomp.add_trace(go.Bar(name="Yield Improvement (%)", x=decomp_df["period"], y=decomp_df["yield_share_pct"], marker_color=ACCENT_BLUE, text=decomp_df["yield_share_pct"].round(2).astype(str) + "%", textposition="auto"))
        fig_decomp.update_layout(barmode="stack", title="Share of Net Production Change: Area vs. Yield (%)", yaxis_title="Share (%)", xaxis_title="")
        style_plotly_fig(fig_decomp, height=320)
        st.plotly_chart(fig_decomp, use_container_width=True)

    render_story_panel(
        what_shows="Harvested-area expansion accounted for 87.65% (+780,758 t) of the 1981–2024 net production increase, while yield improvement accounted for 12.35% (+110,016 t).",
        why_matters="Most of Sierra Leone's increase in rice production came from cultivating more land rather than substantially increasing the amount of rice harvested per hectare.",
        finding="This breakdown is an accounting decomposition of Production = Yield × Area, not proof of causation. Raising per-hectare yield remains a key priority for sustainable food security.",
        source="FAOSTAT QCL (1981–2024).",
    )

    with st.expander("View & Download Filtered Annual Records (CSV)"):
        cols_show = ["year", "rice_production_tonnes", "rice_yield_tonnes_per_ha", "rice_harvested_area_ha"]
        st.dataframe(fdf[cols_show], use_container_width=True, hide_index=True)
        st.download_button(
            "Download Filtered Agricultural Data (CSV)",
            data=dataframe_to_csv_bytes(fdf[cols_show]),
            file_name=f"sierra_leone_rice_{yr_range[0]}_{yr_range[1]}.csv",
            mime="text/csv",
        )
