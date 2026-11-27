from textwrap import dedent
import streamlit as st
from dashboard.components import render_page_header
from dashboard.data_loader import load_table


def render_methodology_page() -> None:
    render_page_header(
        "Section 06 • How the Research Was Conducted",
        "Research & Methodology",
        "A concise guide to the project's objectives, data sources, analytical methods, and key limitations.",
    )

    st.markdown(
        dedent(
            """
            ### 1. Research Objective & Study Period
            This project examines how Sierra Leone's national rice production, harvested area, and yield per hectare
            changed between **1981 and 2024**, and whether national rainfall and temperature patterns relate to rice
            productivity—aligned with **SDG 2 (Zero Hunger)**.

            ### 2. Data Sources & Main Variables
            - **FAOSTAT QCL (CC BY 4.0):** Annual national rice production (tonnes), harvested area (hectares), and yield (tonnes/ha). URL: https://www.fao.org/faostat/en/#data/QCL
            - **CHIRPS v3.0 (Public Domain):** High-resolution satellite-and-station rainfall (mm) masked to Sierra Leone's national boundary. URL: https://www.chc.ucsb.edu/data/chirps
            - **NASA POWER (Public Domain):** Surface air temperature (°C), relative humidity (%), and solar radiation (1984–2024) averaged across five representative locations. URL: https://power.larc.nasa.gov/

            ### 3. Data Preparation & Analytical Methods
            - **Data Cleaning:** Agricultural and climate records were aligned by calendar year (`1981–2024`), missing-value codes (`-999`) were converted to missing without inventing values, and units were standardized.
            - **Statistical Analysis:** Long-term trends were evaluated using linear regression and the non-parametric Mann–Kendall test; production growth was decomposed into area vs. yield shares; climate–yield links were tested using Pearson and Spearman correlations with false-discovery adjustment.
            - **Machine Learning:** Models were tested chronologically (training only on past years) against simple previous-year and linear-trend baselines.

            ### 4. Key Limitations
            1. **Small Sample Size:** Only **44 annual observations** (`1981–2024`) are available for the main study.
            2. **Inaccessible Microdata:** Statistics Sierra Leone household/district survey microdata was not accessible, restricting analysis to national totals.
            3. **Missing Early Solar Data:** NASA POWER solar radiation is unavailable for `1981–1983` (`41` complete years `1984–2024`).
            4. **Rainfall Source Differences:** CHIRPS and NASA POWER rainfall differ substantially in resolution and estimation method (`r = 0.0093`) and should not be treated as interchangeable.
            5. **Weak Climate-Only Yield Prediction:** National annual climate indicators did not reliably predict annual rice yield.
            6. **Experimental Production Model:** The production model is experimental, evaluated on only a five-year holdout (`2020–2024`), and does not provide dependable multi-year forecasts.
            """
        )
    )

    with st.expander("View Data Quality Summary (38 Integrated Variables)"):
        st.dataframe(load_table("data_quality_summary.csv"), use_container_width=True, hide_index=True)
