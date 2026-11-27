import plotly.graph_objects as go
import streamlit as st
from dashboard.components import render_finding_card, render_kpi_card, render_page_header, render_story_panel, style_plotly_fig
from dashboard.data_loader import load_ridge_model, load_table
from dashboard.styles import ACCENT_AMBER, ACCENT_BLUE, PRIMARY_GREEN, TEXT_PRIMARY


def render_predictive_page() -> None:
    render_page_header(
        "Section 05 • Experimental Forecasting Evaluation",
        "Predictive Analytics",
        "Honest out-of-sample evaluation of experimental machine-learning models against simple baselines.",
    )

    st.markdown(
        '<div class="disclaimer-box"><strong>Experimental Research Demonstration:</strong> These models are for academic evaluation only and are <strong>not</strong> reliable operational or official government forecasts. Reported error metrics (RMSE, MAE) measure historical accuracy and are <strong>not</strong> calibrated prediction intervals.</div>',
        unsafe_allow_html=True,
    )

    try:
        load_ridge_model()
    except Exception as exc:
        st.error(f"Saved model artifact unavailable: {exc}")
        return

    holdout_df = load_table("final_holdout_predictions_audit.csv")
    base_comp = load_table("baseline_comparison_audit.csv")
    backtest_df = load_table("rolling_origin_backtest.csv")
    cv_preds = load_table("prediction_results.csv")

    st.markdown("### Task A: Climate-Based Rice Yield Prediction")
    render_finding_card(
        "Result: Climate-only models did not beat a simple baseline",
        "The climate-only model did not reliably predict annual rice yield (cross-validation R² ≤ 0.002). A simple previous-year baseline performed better (RMSE 0.240 t/ha vs. 0.307 t/ha for Ridge Climate), so no climate-only yield model is deployed.",
    )

    st.markdown("### Task B: Rice Production Prediction (`Ridge AR1 + Trend` vs. `Naive Previous-Year`)")
    eval_mode = st.radio(
        "Select Audited Evaluation Period",
        ["Expanding-Window CV (1996–2019, n=24)", "Untouched Holdout (2020–2024, n=5)"],
        horizontal=True,
    )

    if eval_mode.startswith("Expanding-Window"):
        sub_bt = backtest_df[backtest_df["regime"] == "1996-2019 (Full CV)"]
        r_row = sub_bt[sub_bt["model"] == "Ridge_AR1_Trend_1step"].iloc[0]
        n_row = sub_bt[sub_bt["model"] == "Naive_Lag1_1step"].iloc[0]

        c1, c2 = st.columns(2)
        with c1:
            render_kpi_card("Ridge AR1 + Trend (1-Year-Ahead)", f"RMSE: {r_row['rmse']:,.0f} t", f"MAE: {r_row['mae']:,.0f} t • MAPE: {r_row['mape_pct']:.1f}% (24 years)")
        with c2:
            render_kpi_card("Naive Previous-Year Baseline", f"RMSE: {n_row['rmse']:,.0f} t", f"MAE: {n_row['mae']:,.0f} t • MAPE: {n_row['mape_pct']:.1f}% (Outperformed Ridge)")

        cv_tb = cv_preds[(cv_preds["task"] == "TaskB_Production") & (cv_preds["split"] == "CV_1996_2019")]
        obs_s = cv_tb[cv_tb["model"] == "Naive_Lag1_Baseline"].sort_values("year")
        ridge_s = cv_tb[cv_tb["model"] == "Ridge_AR1_Trend"].sort_values("year")

        fig_cv = go.Figure()
        fig_cv.add_trace(go.Scatter(x=obs_s["year"], y=obs_s["observed"], name="Actual Production", mode="lines+markers", line=dict(color=TEXT_PRIMARY, width=2.4)))
        fig_cv.add_trace(go.Scatter(x=ridge_s["year"], y=ridge_s["predicted"], name="Ridge AR1 + Trend (1-year-ahead)", mode="lines+markers", line=dict(color=ACCENT_BLUE, dash="dash")))
        fig_cv.add_trace(go.Scatter(x=obs_s["year"], y=obs_s["predicted"], name="Naive Previous-Year", mode="lines+markers", line=dict(color=PRIMARY_GREEN, dash="dot")))
        fig_cv.update_layout(title="1996–2019 Rolling One-Year-Ahead Validation (24 Years)", xaxis_title="Year", yaxis_title="Production (tonnes)")
        style_plotly_fig(fig_cv, height=360)
        st.plotly_chart(fig_cv, use_container_width=True)

        render_story_panel(
            what_shows="Across 24 historical test years (1996–2019), simply predicting last year's production (Naive) had lower error (162,089 t) than the Ridge model (200,680 t).",
            why_matters="A complex model is only useful if it clearly beats a simple baseline across historical periods.",
            finding="Because Naive outperformed Ridge on 1996–2019, the Ridge model should be viewed strictly as an experimental demonstration.",
            source="Audited expanding-window cross-validation (1996–2019).",
        )
    else:
        r_h = base_comp[base_comp["model_and_mode"] == "Ridge_AR1_Trend_1step_t"].iloc[0]
        n_h = base_comp[base_comp["model_and_mode"] == "Naive_Lag1_1step_t"].iloc[0]
        r_rec = base_comp[base_comp["model_and_mode"] == "Ridge_AR1_Trend_Recursive5yr_t"].iloc[0]

        c1, c2, c3 = st.columns(3)
        with c1:
            render_kpi_card("Ridge (Rolling 1-Year-Ahead)", f"RMSE: {r_h['rmse']:,.0f} t", f"MAE: {r_h['mae']:,.0f} t • 5 holdout years")
        with c2:
            render_kpi_card("Naive Previous-Year (1-Year-Ahead)", f"RMSE: {n_h['rmse']:,.0f} t", f"MAE: {n_h['mae']:,.0f} t • 5 holdout years")
        with c3:
            render_kpi_card("Ridge Recursive 5-Year (From 2019)", f"RMSE: {r_rec['rmse']:,.0f} t", "Worse than simple Linear Trend (494,920 t)")

        fig_h = go.Figure()
        fig_h.add_trace(go.Scatter(x=holdout_df["year"], y=holdout_df["observed_t"], name="Actual Production", mode="lines+markers", line=dict(color=TEXT_PRIMARY, width=2.6)))
        fig_h.add_trace(go.Scatter(x=holdout_df["year"], y=holdout_df["Ridge_AR1_Trend_1step_t"], name="Ridge (1-year-ahead)", mode="lines+markers", line=dict(color=ACCENT_BLUE, dash="dash")))
        fig_h.add_trace(go.Scatter(x=holdout_df["year"], y=holdout_df["Naive_Lag1_1step_t"], name="Naive Previous-Year", mode="lines+markers", line=dict(color=PRIMARY_GREEN, dash="dot")))
        fig_h.add_trace(go.Scatter(x=holdout_df["year"], y=holdout_df["Ridge_AR1_Trend_Recursive5yr_t"], name="Ridge Recursive 5-Year", mode="lines+markers", line=dict(color=ACCENT_AMBER, dash="dashdot")))
        fig_h.update_layout(title="2020–2024 Holdout: Rolling 1-Year-Ahead vs. Recursive 5-Year (5 Years)", xaxis_title="Year", yaxis_title="Production (tonnes)")
        style_plotly_fig(fig_h, height=360)
        st.plotly_chart(fig_h, use_container_width=True)

        render_story_panel(
            what_shows="The 2020–2024 rolling one-year-ahead evaluation uses each prior year's actual production—it is not a five-year forecast made in 2019. True recursive 5-year predictions degraded (520,270 t), performing worse than a simple linear trend.",
            why_matters="Five holdout years (including the sharp 2021 spike) is too small a sample to declare reliable forecasting performance, and empirical intervals under-covered on 2020–2024.",
            finding="Neither model provides dependable multi-year forecasting; both are presented transparently to document what the data can and cannot support.",
            source="Milestone 4.1 Model Validation Audit (2020–2024, n = 5).",
        )

    with st.expander("View Audited Holdout Comparison Tables"):
        st.dataframe(holdout_df.round(1), use_container_width=True, hide_index=True)
        st.dataframe(base_comp.round(2), use_container_width=True, hide_index=True)
