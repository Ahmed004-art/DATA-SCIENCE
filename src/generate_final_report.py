from pathlib import Path
import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
TAB_DIR = BASE_DIR / "outputs" / "tables"
FIG_DIR = BASE_DIR / "outputs" / "figures"
SHOT_DIR = FIG_DIR / "dashboard_screenshots"
DOCS_DIR = BASE_DIR / "docs"
OUT_DOCX = DOCS_DIR / "Sierra_Leone_Rice_Production_Research_Report.docx"


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="4A5568"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="14452F"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number_to_footer(section) -> None:
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_pre = p.add_run("Page ")
    run_pre.font.name = "Tahoma"
    run_pre.font.size = Pt(10)

    fld1 = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld1)

    run_mid = p.add_run(" of ")
    run_mid.font.name = "Tahoma"
    run_mid.font.size = Pt(10)

    fld2 = parse_xml(r'<w:fldSimple %s w:instr="NUMPAGES"/>' % nsdecls("w"))
    p._p.append(fld2)


def add_toc_field(doc: Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run()
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin" w:dirty="true"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    hint = p.add_run("Right-click and select 'Update Field' in Microsoft Word to refresh page numbers.")
    hint.font.name = "Tahoma"
    hint.font.size = Pt(10)
    hint.font.italic = True
    hint.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    run2 = p.add_run()
    run2._r.append(fldChar3)

    # Enable automatic field update on open in Word
    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Tahoma"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0x1A, 0x20, 0x2C)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.space_after = Pt(6)

    for lvl, sz, sb, sa in [("Heading 1", 14, 12, 6), ("Heading 2", 12, 8, 4)]:
        st = doc.styles[lvl]
        st.font.name = "Tahoma"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0x14, 0x45, 0x2F)
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text)
    p.style = doc.styles["Normal"]


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    for r in p.runs:
        r.font.name = "Tahoma"
        r.font.size = Pt(12)


def add_table_block(doc: Document, caption: str, headers: list[str], rows: list[list[str]]) -> None:
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.keep_with_next = True
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    rc = cap.add_run(caption)
    rc.font.name = "Tahoma"
    rc.font.size = Pt(10.5)
    rc.font.bold = True
    rc.font.color.rgb = RGBColor(0x14, 0x45, 0x2F)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.autofit = True
    set_table_borders(tbl)

    for j, h in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        set_cell_shading(cell, "14452F")
        p = cell.paragraphs[0]
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.font.name = "Tahoma"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row_vals in enumerate(rows):
        for j, val in enumerate(row_vals):
            cell = tbl.rows[i + 1].cells[j]
            if i % 2 == 1:
                set_cell_shading(cell, "F4F7F5")
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            r.font.name = "Tahoma"
            r.font.size = Pt(9.5)


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 5.4) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.space_after = Pt(6)
    r = p_cap.add_run(caption)
    r.font.name = "Tahoma"
    r.font.size = Pt(10)
    r.font.italic = True
    r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)


def build_report() -> Path:
    # Load authoritative datasets & tables
    prim = pd.read_csv(PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv").sort_values("year")
    ext = pd.read_csv(PROC_DIR / "sierra_leone_rice_climate_extended_1984_2024.csv").sort_values("year")
    trends = pd.read_csv(TAB_DIR / "trend_tests_results.csv").set_index("variable")
    decomp = pd.read_csv(TAB_DIR / "production_decomposition_periods.csv")
    corr = pd.read_csv(TAB_DIR / "correlation_analysis_results.csv")
    ml_comp = pd.read_csv(TAB_DIR / "model_comparison.csv")
    base_audit = pd.read_csv(TAB_DIR / "baseline_comparison_audit.csv")
    bt_audit = pd.read_csv(TAB_DIR / "rolling_origin_backtest.csv")

    p1981 = float(prim.loc[prim["year"] == 1981, "rice_production_tonnes"].iloc[0])
    p2024 = float(prim.loc[prim["year"] == 2024, "rice_production_tonnes"].iloc[0])
    p2021 = float(prim.loc[prim["year"] == 2021, "rice_production_tonnes"].iloc[0])
    a1981 = float(prim.loc[prim["year"] == 1981, "rice_harvested_area_ha"].iloc[0])
    a2024 = float(prim.loc[prim["year"] == 2024, "rice_harvested_area_ha"].iloc[0])
    y1981 = float(prim.loc[prim["year"] == 1981, "rice_yield_tonnes_per_ha"].iloc[0])
    y2024 = float(prim.loc[prim["year"] == 2024, "rice_yield_tonnes_per_ha"].iloc[0])
    rain_mean = float(prim["annual_rainfall_mm"].mean())
    wet_share = float(prim["chirps_wet_season_share_pct"].mean())

    prod_tr = trends.loc["rice_production_tonnes"]
    area_tr = trends.loc["rice_harvested_area_ha"]
    yld_tr = trends.loc["rice_yield_tonnes_per_ha"]
    rain_tr = trends.loc["annual_rainfall_mm"]
    temp_tr = trends.loc["annual_mean_temperature_c"]

    full_dec = decomp[decomp["period"] == "1981-2024 (Full Research Period)"].iloc[0]

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    add_page_number_to_footer(sec)
    configure_styles(doc)

    # ================= PAGE 1: TITLE PAGE =================
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_uni.paragraph_format.space_before = Pt(36)
    r_u = p_uni.add_run("LIMKOKWING UNIVERSITY OF CREATIVE TECHNOLOGY\nSIERRA LEONE")
    r_u.font.name = "Tahoma"
    r_u.font.size = Pt(14)
    r_u.font.bold = True
    r_u.font.color.rgb = RGBColor(0x14, 0x45, 0x2F)

    p_fac = doc.add_paragraph()
    p_fac.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fac.paragraph_format.space_after = Pt(48)
    r_f = p_fac.add_run("Faculty of Information and Communication Technology\nCOMP211 – Data Science Fundamentals (Final Project)")
    r_f.font.name = "Tahoma"
    r_f.font.size = Pt(12)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(24)
    p_title.paragraph_format.space_after = Pt(24)
    r_t = p_title.add_run("Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone (1981–2024)")
    r_t.font.name = "Tahoma"
    r_t.font.size = Pt(18)
    r_t.font.bold = True
    r_t.font.color.rgb = RGBColor(0x14, 0x45, 0x2F)

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(60)
    r_m = p_meta.add_run(
        "Academic Project Designation: COMP211 Final Project (SDG 2 – Zero Hunger)\n"
        "Module Examiner: Mr Augustine Foday Ngobie\n"
        "Academic Term: Semester 5 (September 2026 – February 2027)"
    )
    r_m.font.name = "Tahoma"
    r_m.font.size = Pt(11.5)

    doc.add_page_break()

    # ================= PAGE 2: ABSTRACT =================
    doc.add_heading("ABSTRACT", level=1)
    add_body(
        doc,
        "Rice is the primary dietary staple and pillar of food security in Sierra Leone, yet national agricultural "
        "planning has often lacked integrated, multi-decade quantitative evidence linking crop output to climate variability. "
        "This study investigates historical rice production, harvested area, per-hectare yield, rainfall, and surface "
        "temperature across Sierra Leone from 1981 to 2024, aligned with United Nations Sustainable Development Goal 2 (Zero Hunger). "
        "Using verified records from FAOSTAT (QCL), CHIRPS version 3.0 (country-masked at 0.05° resolution), and NASA POWER "
        "(five-point national average), a 44-year primary dataset and a 41-year extended solar-radiation dataset (1984–2024) were "
        "constructed and validated. Analytical methods included Ordinary Least Squares and Mann–Kendall trend testing, exact "
        "Shapley-Sun production decomposition, Benjamini–Hochberg false discovery rate (FDR) correlation analysis, and chronological "
        "machine-learning evaluation against naive persistence baselines. Results show that national rice production rose significantly "
        f"from {p1981:,.0f} tonnes in 1981 to {p2024:,.0f} tonnes in 2024 (peaking at {p2021:,.0f} tonnes in 2021), with "
        f"{full_dec['area_share_pct']:.2f}% of net growth attributable to harvested-area expansion and {full_dec['yield_share_pct']:.2f}% "
        f"to yield improvement. While temperature warmed significantly (+{temp_tr['ols_slope_per_yr']*10:.2f} °C/decade, p = {temp_tr['ols_p_value']:.2e}), "
        "annual CHIRPS rainfall (~2,930.3 mm/year) showed no significant trend, and no annual climate indicator correlated significantly "
        "with rice yield after FDR adjustment. Predictive experiments confirmed that climate-only yield models do not outperform naive "
        "persistence, and that Ridge production forecasting remains an experimental demonstration rather than an operational forecast. "
        "The study concludes that sustainable food security requires shifting from land expansion toward yield-enhancing interventions "
        "supported by district-level agricultural data."
    )
    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(8)
    r_k1 = p_kw.add_run("Keywords: ")
    r_k1.font.name = "Tahoma"; r_k1.font.size = Pt(12); r_k1.font.bold = True
    r_k2 = p_kw.add_run("Sierra Leone, Rice Production, Agricultural Productivity, CHIRPS, NASA POWER, FAOSTAT, SDG 2, Time-Series Analysis.")
    r_k2.font.name = "Tahoma"; r_k2.font.size = Pt(12)

    doc.add_page_break()

    # ================= PAGE 3: TABLE OF CONTENTS =================
    doc.add_heading("TABLE OF CONTENTS", level=1)
    add_toc_field(doc)
    doc.add_page_break()

    # ================= CHAPTER 1: INTRODUCTION =================
    doc.add_heading("CHAPTER ONE — INTRODUCTION", level=1)
    doc.add_heading("1.1 Background of the Study", level=2)
    add_body(
        doc,
        "Rice is the cornerstone of Sierra Leone's agricultural economy and household nutrition, providing the primary "
        "source of daily caloric intake across urban and rural communities. Despite favourable agro-ecological endowments, "
        "domestic rice supply has historically fluctuated due to civil conflict (1991–2002), post-war reconstruction, "
        "public-health shocks, and reliance on rainfed smallholder cultivation. Data-driven analysis of long-term national "
        "records enables policymakers and researchers to separate genuine productivity gains from simple land expansion."
    )
    doc.add_heading("1.2 Problem Statement", level=2)
    add_body(
        doc,
        "Total rice output in Sierra Leone has grown substantially since 2000, yet it remains unclear whether this growth "
        "reflects higher agricultural productivity per hectare or primarily the cultivation of additional land. Furthermore, "
        "while climate variability is widely cited as a risk to rainfed farming, empirical evidence quantifying the statistical "
        "and predictive relationship between national rainfall, temperature, and rice yield over multi-decade horizons remains limited."
    )
    doc.add_heading("1.3 Aim and Objectives", level=2)
    add_body(doc, "The aim of this project is to conduct an empirical, reproducible analysis of Sierra Leone's rice production, productivity, and climate relationships from 1981 to 2024. Specifically, the study seeks to:")
    add_bullet(doc, "Acquire, clean, and integrate verified agricultural (FAOSTAT) and climate (CHIRPS v3.0, NASA POWER) datasets.")
    add_bullet(doc, "Quantify long-term trends and decompose production growth into harvested-area and yield contributions.")
    add_bullet(doc, "Evaluate statistical associations between annual/seasonal climate indicators and rice yield.")
    add_bullet(doc, "Assess the feasibility and limitations of machine-learning models for yield and production prediction.")
    add_bullet(doc, "Deliver an interactive dark-mode research dashboard communicating verified findings.")

    doc.add_heading("1.4 Research Questions", level=2)
    add_bullet(doc, "RQ1: How has national rice production in Sierra Leone changed between 1981 and 2024?")
    add_bullet(doc, "RQ2: How have harvested area and rice yield contributed to changes in total rice production?")
    add_bullet(doc, "RQ3: What long-term rainfall and temperature patterns occurred during 1981–2024?")
    add_bullet(doc, "RQ4: What statistical relationships exist between national climate indicators and rice yield?")
    add_bullet(doc, "RQ5: Can parsimonious machine-learning models reliably predict rice yield or production beyond simple baselines?")

    doc.add_heading("1.5 Significance of the Study", level=2)
    add_body(
        doc,
        "The study directly supports United Nations Sustainable Development Goal 2 (Zero Hunger)—specifically Targets 2.1 "
        "(universal access to sufficient food), 2.3 (doubling smallholder agricultural productivity), and 2.4 (building resilient "
        "food production systems). By distinguishing land-driven output growth from genuine yield improvement and auditing "
        "predictive model limits honestly, the findings provide an evidence base for agricultural planning in Sierra Leone."
    )
    doc.add_heading("1.6 Scope of the Study", level=2)
    add_body(
        doc,
        "The geographic scope covers Sierra Leone at the national level across 1981–2024 (44 annual observations in the primary "
        "dataset and 41 observations in the 1984–2024 extended solar-radiation dataset). District-level household analysis was "
        "excluded because Statistics Sierra Leone's microdata portal remained inaccessible during feasibility and acquisition audits."
    )

    # ================= CHAPTER 2: DATA AND METHODOLOGY =================
    doc.add_heading("CHAPTER TWO — DATA AND RESEARCH METHODOLOGY", level=1)
    doc.add_heading("2.1 Research Design", level=2)
    add_body(
        doc,
        "This study adopts a quantitative, historical time-series research design integrating open-access agricultural and "
        "meteorological datasets. Rather than relying on a single climate product, cross-source validation was embedded "
        "into the pipeline before statistical testing or predictive modelling."
    )
    doc.add_heading("2.2 Data Sources", level=2)
    add_body(
        doc,
        "Three verified international data sources were acquired (Table 1). Statistics Sierra Leone's microdata portal "
        "(microdata.statistics.sl) timed out during Milestones 1 and 2 and was excluded as a project dependency."
    )
    add_table_block(
        doc,
        "Table 1: Authoritative Data Sources Used in the Study (1981–2024)",
        ["Source", "Dataset & Resolution", "Key Variables & Units", "Coverage & License"],
        [
            ["FAOSTAT (QCL)", "Production: Crops & Livestock (National)", "Production (t), Area harvested (ha), Yield (kg/ha)", "1961–2024 (aligned 1981–2024); CC BY 4.0"],
            ["CHIRPS v3.0", "Africa GeoTIFFs (0.05° × 0.05°, 2,393 pixels)", "Annual & monthly rainfall (mm)", "1981–2024 (44 annual, 528 monthly); Public Domain"],
            ["NASA POWER", "Agroclimatology AG API (5-point mean)", "Mean/Max/Min Temp (°C), RH (%), Solar Rad (MJ/m²/d)", "1981–2024 (Solar: 1984–2024); Public Domain"],
        ],
    )

    doc.add_heading("2.3 Study Variables", level=2)
    add_body(
        doc,
        "Agricultural variables comprise annual paddy rice production (tonnes), harvested area (hectares), and standardized "
        "rice yield (tonnes/ha, converted from FAOSTAT's kg/ha). Climate variables comprise CHIRPS annual rainfall (mm/year), "
        "CHIRPS May–November wet-season rainfall (mm/season) and share (%), and NASA POWER five-point national averages for "
        "surface air temperature (annual mean, annual maximum, annual minimum, and wet-season mean in °C), relative humidity (%), "
        "and solar irradiance (MJ/m²/day, available 1984–2024)."
    )

    doc.add_heading("2.4 Data Collection and Preparation", level=2)
    add_body(
        doc,
        "All raw archives were preserved untouched. FAOSTAT wide columns (Y1961–Y2024) were reshaped to tidy long format and "
        "checked for internal consistency (Production = Yield × Area; maximum discrepancy 0.00382% due to yield rounding). "
        "CHIRPS v3.0 annual and monthly rasters were masked to the geoBoundaries Sierra Leone boundary (Runfola et al., 2020), "
        "excluding NoData pixels. NASA POWER missing-value sentinels (-999) in 1981–1983 solar radiation were converted to NaN "
        "without fabrication, producing a 44-year Primary dataset (1981–2024, zero missing) and a 41-year Extended dataset "
        "(1984–2024). Because NASA POWER precipitation diverged sharply from CHIRPS (r = 0.0093, MAD = 788.07 mm), CHIRPS v3.0 "
        "was retained as the sole primary rainfall source."
    )

    doc.add_heading("2.5 Exploratory Data Analysis", level=2)
    add_body(
        doc,
        "Exploratory analysis computed means, medians, standard deviations, interquartile ranges, and coefficients of variation "
        "across all core variables, alongside decadal averages (1981–1990 through 2021–2024) and non-destructive 1.5×IQR "
        "outlier flagging. Thirteen extreme annual observations—including the 2021 production peak and 1991 dry anomaly—were "
        "retained without deletion."
    )

    doc.add_heading("2.6 Statistical Analysis", level=2)
    add_body(
        doc,
        "Long-term linear trends were estimated via Ordinary Least Squares (OLS) regression and cross-checked with the "
        "non-parametric Mann–Kendall test and Sen's slope (Kendall, 1975). Net production changes were partitioned using exact "
        "Shapley-Sun additive decomposition into harvested-area and yield effects. Bivariate climate–yield relationships were "
        "evaluated using Pearson and Spearman correlations, with Benjamini–Hochberg false discovery rate (FDR) correction "
        "(Benjamini & Hochberg, 1995) applied across 27 simultaneous tests."
    )

    doc.add_heading("2.7 Machine Learning", level=2)
    add_body(
        doc,
        "Two predictive tasks were formulated using scikit-learn (Pedregosa et al., 2011). Task A evaluated climate-only rice "
        "yield prediction (Linear, Ridge, Lasso, and constrained Random Forest) excluding same-year production and area to "
        "prevent target leakage. Task B evaluated rice production forecasting using Ridge AR1 + Trend (alpha = 5.0, features: "
        "year and prior-year production) against Naive Lag-1, Linear Trend, and Historical Mean baselines."
    )

    doc.add_heading("2.8 Evaluation Approach", level=2)
    add_body(
        doc,
        "Strict chronological ordering was enforced throughout: StandardScaler preprocessing was fit only inside training folds, "
        "using expanding-window cross-validation (1996–2019, n = 24) and an untouched final holdout (2020–2024, n = 5). "
        "Critically, rolling one-step-ahead evaluation (using actual prior-year production) was separated from recursive "
        "five-year-ahead forecasting from the 2019 origin."
    )

    # ================= CHAPTER 3: RESULTS AND FINDINGS =================
    doc.add_heading("CHAPTER THREE — RESULTS AND FINDINGS", level=1)
    doc.add_heading("3.1 Historical Rice Production, Area and Yield", level=2)
    add_body(
        doc,
        f"National rice production rose from {p1981:,.0f} tonnes in 1981 to {p2024:,.0f} tonnes in 2024, following a civil-war "
        f"trough of 199,134 tonnes in 2000 and an all-time peak of {p2021:,.2f} tonnes in 2021 (Figure 1). OLS regression estimates "
        f"a statistically significant increase of +{prod_tr['ols_slope_per_yr']:,.1f} tonnes/year (R² = {prod_tr['ols_r_squared']:.3f}, "
        f"p = {prod_tr['ols_p_value']:.2e}; Mann–Kendall p = {prod_tr['mk_p_value']:.2e}). Over the same period, harvested area expanded "
        f"from {a1981:,.0f} ha to {a2024:,.0f} ha (+{area_tr['ols_slope_per_yr']:,.1f} ha/year, p = {area_tr['ols_p_value']:.2e}), "
        f"whereas rice yield grew modestly from {y1981:.3f} t/ha to {y2024:.3f} t/ha (+{yld_tr['ols_slope_per_yr']:.4f} t/ha/year, p = {yld_tr['ols_p_value']:.4f})."
    )
    add_figure(doc, FIG_DIR / "fig01_rice_production_trend.png", "Figure 1: Sierra Leone National Rice Production Trend (1981–2024, FAOSTAT QCL)", 5.2)

    doc.add_heading("3.2 Production Decomposition: Area Expansion vs. Yield Improvement", level=2)
    add_body(
        doc,
        "Exact Shapley-Sun decomposition demonstrates that Sierra Leone's net rice growth was overwhelmingly driven by land expansion "
        "rather than higher per-hectare productivity (Table 2; Figure 2). Across 1981–2024, harvested-area expansion accounted for "
        f"{full_dec['area_share_pct']:.2f}% (+{full_dec['area_contribution_t']:,.0f} tonnes) of net production growth, while yield "
        f"improvement contributed {full_dec['yield_share_pct']:.2f}% (+{full_dec['yield_contribution_t']:,.0f} tonnes). In practical "
        "terms, national output rose primarily because farmers cultivated more land, not because each hectare became substantially more productive."
    )
    add_table_block(
        doc,
        "Table 2: Shapley-Sun Additive Decomposition of Net Rice Production Change",
        ["Period", "Net Change (t)", "Area Contribution (t)", "Yield Contribution (t)", "Area Share", "Yield Share"],
        [
            [
                r["period"],
                f"{r['delta_prod_t']:+,.0f}",
                f"{r['area_contribution_t']:+,.0f}",
                f"{r['yield_contribution_t']:+,.0f}",
                f"{r['area_share_pct']:.2f}%",
                f"{r['yield_share_pct']:.2f}%",
            ]
            for _, r in decomp.iterrows()
        ],
    )
    add_figure(doc, FIG_DIR / "fig04_production_vs_yield_comparison.png", "Figure 2: Indexed Growth of Production, Harvested Area, and Yield (1981 = 100)", 5.1)

    doc.add_heading("3.3 Rainfall and Temperature Patterns", level=2)
    add_body(
        doc,
        f"CHIRPS v3.0 national rainfall averaged {rain_mean:,.1f} mm/year (SD = 177.3 mm), with {wet_share:.1f}% concentrated in the "
        f"May–November wet season and peaking in August (Figure 3). Neither annual rainfall (OLS p = {rain_tr['ols_p_value']:.3f}; "
        f"Mann–Kendall p = {rain_tr['mk_p_value']:.3f}) nor wet-season rainfall showed a statistically significant long-term trend. "
        f"In contrast, NASA POWER surface temperature warmed significantly at +{temp_tr['ols_slope_per_yr']:.4f} °C/year "
        f"(+{temp_tr['ols_slope_per_yr']*10:.2f} °C/decade; OLS p = {temp_tr['ols_p_value']:.2e}; Mann–Kendall p = {temp_tr['mk_p_value']:.2e}; Figure 4)."
    )
    add_figure(doc, FIG_DIR / "fig12_chirps_monthly_climatology.png", "Figure 3: Monthly Rainfall Climatology in Sierra Leone (CHIRPS v3.0, 1981–2024)", 5.0)
    add_figure(doc, FIG_DIR / "fig06_temperature_trends.png", "Figure 4: Surface Air Temperature Trends in Sierra Leone (NASA POWER, 1981–2024)", 5.0)

    doc.add_heading("3.4 Climate and Rice Yield Relationships", level=2)
    add_body(
        doc,
        "Across all 27 tested pairs, no annual or wet-season climate indicator exhibited a statistically significant association with "
        "rice yield after Benjamini–Hochberg FDR correction (Table 3). Total rice production showed a positive Spearman correlation "
        "with temperature (ρ = 0.448, FDR p = 0.020), but this reflects shared upward time trends (post-war expansion coinciding with "
        "warming) rather than causal climate impact. Null bivariate results at national scale do not prove climate has no local agricultural effect."
    )
    sel_corr = corr[
        ((corr["target"] == "rice_yield_tonnes_per_ha") & (corr["predictor"].isin(["annual_rainfall_mm", "chirps_wet_season_mm", "annual_mean_temperature_c", "nasa_wet_rel_humidity_pct"])))
        | ((corr["target"] == "rice_production_tonnes") & (corr["predictor"].isin(["rice_harvested_area_ha", "nasa_wet_mean_temp_c"])))
    ]
    add_table_block(
        doc,
        "Table 3: Selected Correlation Results with Benjamini–Hochberg FDR Adjustment (n = 44)",
        ["Target", "Predictor", "Pearson r", "Pearson FDR p", "Spearman ρ", "Spearman FDR p"],
        [
            [r["target"], r["predictor"], f"{r['pearson_r']:.3f}", f"{r['pearson_fdr_p']:.3f}", f"{r['spearman_rho']:.3f}", f"{r['spearman_fdr_p']:.3f}"]
            for _, r in sel_corr.iterrows()
        ],
    )

    doc.add_heading("3.7 Key Research Findings", level=2)
    add_body(
        doc,
        "Synthesizing RQ1–RQ4: (1) rice production grew significantly over 1981–2024 (+23,275 t/yr); (2) harvested-area "
        "expansion contributed 87.65% of net growth compared to 12.35% from yield; (3) national rainfall remained stable "
        "(~2,930.3 mm/yr, 92.4% in May–Nov) while surface temperature warmed (+0.26 °C/decade); and (4) no annual climate "
        "indicator showed a statistically significant adjusted association with rice yield."
    )

    # ================= CHAPTER 4: PREDICTIVE MODELLING =================
    doc.add_heading("CHAPTER FOUR — PREDICTIVE MODELLING AND EVALUATION", level=1)
    doc.add_heading("4.1 Climate-Based Rice Yield Prediction", level=2)
    add_body(
        doc,
        "For Task A (climate-only yield prediction), Linear Regression, Ridge (alpha = 10.0), Lasso (alpha = 0.05), and a "
        "constrained Random Forest were trained strictly on climate and lagged-rainfall features (1982–2024, n = 43) without "
        "same-year production or area. None of the evaluated climate models outperformed the naive previous-year baseline on "
        "1996–2019 expanding-window cross-validation (Naive RMSE = 0.240 t/ha, R² = 0.391 vs. Ridge Climate RMSE = 0.307 t/ha, "
        "R² = 0.002) or on the 2020–2024 holdout (Naive RMSE = 0.325 t/ha vs. Ridge RMSE = 0.595 t/ha). Consequently, no "
        "climate-only yield model was retained for deployment."
    )
    doc.add_heading("4.2 Rice Production Prediction", level=2)
    add_body(
        doc,
        "For Task B (rice production prediction), Ridge AR1 + Trend (alpha = 5.0) was trained on chronological year and "
        "prior-year production (1982–2019, n = 38) and benchmarked against Naive Lag-1 persistence, Linear Trend, and "
        "Historical Mean baselines."
    )
    doc.add_heading("4.3 Model Evaluation", level=2)
    r_cv = ml_comp[(ml_comp["task"] == "TaskB_Production") & (ml_comp["split"] == "CV_1996_2019") & (ml_comp["model"] == "Ridge_AR1_Trend")].iloc[0]
    n_cv = ml_comp[(ml_comp["task"] == "TaskB_Production") & (ml_comp["split"] == "CV_1996_2019") & (ml_comp["model"] == "Naive_Lag1_Baseline")].iloc[0]
    r_h1 = base_audit[base_audit["model_and_mode"] == "Ridge_AR1_Trend_1step_t"].iloc[0]
    n_h1 = base_audit[base_audit["model_and_mode"] == "Naive_Lag1_1step_t"].iloc[0]
    r_rec = base_audit[base_audit["model_and_mode"] == "Ridge_AR1_Trend_Recursive5yr_t"].iloc[0]
    lt_rec = base_audit[base_audit["model_and_mode"] == "LinearTrend_t"].iloc[0]

    add_table_block(
        doc,
        "Table 4: Task B Rice Production Model Evaluation Summary",
        ["Evaluation Setting", "Model", "n", "MAE (t)", "RMSE (t)", "R²", "MAPE (%)"],
        [
            ["CV (1996–2019, 1-step)", "Naive Lag-1 Baseline", "24", f"{n_cv['mae']:,.0f}", f"{n_cv['rmse']:,.0f}", f"{n_cv['r2']:.3f}", f"{n_cv['mape_pct']:.2f}"],
            ["CV (1996–2019, 1-step)", "Ridge AR1 + Trend", "24", f"{r_cv['mae']:,.0f}", f"{r_cv['rmse']:,.0f}", f"{r_cv['r2']:.3f}", f"{r_cv['mape_pct']:.2f}"],
            ["Holdout (2020–2024, 1-step)", "Ridge AR1 + Trend", "5", f"{r_h1['mae']:,.0f}", f"{r_h1['rmse']:,.0f}", f"{r_h1['r2']:.3f}", f"{r_h1['mape_pct']:.2f}"],
            ["Holdout (2020–2024, 1-step)", "Naive Lag-1 Baseline", "5", f"{n_h1['mae']:,.0f}", f"{n_h1['rmse']:,.0f}", f"{n_h1['r2']:.3f}", f"{n_h1['mape_pct']:.2f}"],
            ["Holdout (Recursive from 2019)", "Linear Trend", "5", f"{lt_rec['mae']:,.0f}", f"{lt_rec['rmse']:,.0f}", f"{lt_rec['r2']:.3f}", f"{lt_rec['mape_pct']:.2f}"],
            ["Holdout (Recursive from 2019)", "Ridge AR1 + Trend", "5", f"{r_rec['mae']:,.0f}", f"{r_rec['rmse']:,.0f}", f"{r_rec['r2']:.3f}", f"{r_rec['mape_pct']:.2f}"],
        ],
    )
    add_figure(doc, FIG_DIR / "forecast_validation_audit.png", "Figure 5: Holdout 1-Step-Ahead vs. Recursive 5-Year Evaluation and Regime Backtest", 5.2)

    doc.add_heading("4.4 Interpretation", level=2)
    add_body(
        doc,
        "A critical methodological distinction emerged during independent validation: the 2020–2024 Ridge evaluation (RMSE = 442,763 t) "
        "is a rolling one-step-ahead procedure using each prior year's actual FAOSTAT output, not a five-year forecast made in 2019. "
        "When evaluated recursively from 2019, Ridge error worsened to 520,270 t—performing worse than a simple Linear Trend (494,920 t). "
        "Accordingly, Ridge AR1 + Trend is presented strictly as an experimental research demonstration, not an operational forecasting system."
    )
    doc.add_heading("4.5 Predictive Modelling Limitations", level=2)
    add_body(
        doc,
        "Five constraints govern predictive interpretation: (1) small annual sample size (n = 43 with lags); (2) a five-year "
        "holdout heavily influenced by the 2021 spike (1,978,905 t), yielding negative R²; (3) Naive Lag-1 outperforming Ridge "
        "across 1996–2019 CV (162,089 t vs. 200,680 t); (4) weak climate-only yield predictability; and (5) split-conformal "
        "intervals under-covering on 2020–2024 (60% and 80%), precluding calibrated prediction intervals."
    )

    # ================= CHAPTER 5: DASHBOARD, DISCUSSION & RECOMMENDATIONS =================
    doc.add_heading("CHAPTER FIVE — DASHBOARD, DISCUSSION AND RECOMMENDATIONS", level=1)
    doc.add_heading("5.1 Interactive Dark-Mode Research Dashboard", level=2)
    add_body(
        doc,
        "To translate the project's findings into an accessible decision-support interface, a six-page dark-mode Streamlit and Plotly "
        "application (Sierra Leone Rice & Agricultural Intelligence) was developed and verified (Figures 6–11): (1) Executive Overview, "
        "(2) Rice Production Analytics, (3) Climate Intelligence, (4) Statistical Insights, (5) Predictive Analytics, and (6) Research & Methodology."
    )
    add_figure(doc, SHOT_DIR / "01_overview.png", "Figure 6: Dashboard Overview (Dark-Mode Hero, Core KPIs, and Production Trend)", 4.6)
    add_figure(doc, SHOT_DIR / "02_rice_production_analytics.png", "Figure 7: Rice Production Analytics (Interactive Filters and Decomposition)", 4.6)
    add_figure(doc, SHOT_DIR / "03_climate_intelligence.png", "Figure 8: Climate Intelligence (CHIRPS Rainfall Seasonality and Temperature)", 4.6)
    add_figure(doc, SHOT_DIR / "04_statistical_insights.png", "Figure 9: Statistical Insights (Plain-Language Findings and Scatter Analysis)", 4.6)
    add_figure(doc, SHOT_DIR / "05_predictive_analytics.png", "Figure 10: Predictive Analytics (Audited Experimental Model Comparison)", 4.6)
    add_figure(doc, SHOT_DIR / "06_research_and_methodology.png", "Figure 11: Research and Methodology Information Centre", 4.6)

    doc.add_heading("5.2 Discussion of Findings and Research Limitations", level=2)
    add_body(
        doc,
        "The dominance of harvested-area expansion (87.65%) over yield improvement (12.35%) indicates that Sierra Leone's rice growth "
        "has relied primarily on extensive cultivation rather than agricultural intensification. Meanwhile, the absence of significant "
        "bivariate correlations between national climate aggregates and annual rice yield highlights the masking effect of national aggregation "
        "and the strong role of non-climatic shocks. Key limitations include: (1) small annual sample size (n = 44); (2) inaccessible Statistics "
        "Sierra Leone district/household microdata; (3) missing 1981–1983 NASA POWER solar radiation; (4) CHIRPS vs. NASA POWER rainfall "
        "divergence (r = 0.0093); (5) national aggregation concealing local dry spells; and (6) weak climate-only yield prediction with only "
        "a five-year holdout for production evaluation."
    )

    doc.add_heading("5.3 Recommendations", level=2)
    add_bullet(doc, "Prioritize yield-enhancing investments (improved seed varieties, soil fertility, and inland valley swamp management) rather than relying primarily on land expansion.")
    add_bullet(doc, "Strengthen open agricultural data infrastructure by restoring public access to Statistics Sierra Leone Annual Agricultural Survey microdata.")
    add_bullet(doc, "Conduct future climate–agriculture studies at district and seasonal resolution using CHIRPS v3.0 rather than coarse reanalysis precipitation.")
    add_bullet(doc, "Collect longer sub-national panel datasets before deploying machine-learning models for operational agricultural forecasting.")

    # ================= CHAPTER 6: CONCLUSION & REFERENCES =================
    doc.add_heading("CHAPTER SIX — CONCLUSION", level=1)
    add_body(
        doc,
        "This study fulfilled its aim of analyzing Sierra Leone's rice production, productivity, and climate dynamics across 1981–2024 "
        "using verified open-source datasets. Total rice output grew substantially (+890,800 tonnes net), yet 87.65% of that growth came "
        "from expanding cultivated area rather than raising per-hectare yield (12.35%). Although surface temperature warmed significantly "
        "(+0.26 °C/decade), national annual rainfall showed no long-term trend and climate indicators did not exhibit significant adjusted "
        "associations with national rice yield. Predictive experiments demonstrated that national annual data cannot support reliable "
        "multi-year forecasting or climate-only yield prediction beyond simple persistence baselines. By combining rigorous statistical auditing "
        "with a transparent six-page research dashboard, the project provides an honest empirical foundation for SDG 2 planning in Sierra Leone."
    )

    doc.add_heading("REFERENCES", level=1)
    refs = [
        "Food and Agriculture Organization of the United Nations (FAO). (2025). FAOSTAT: Production: Crops and livestock products (QCL) [Dataset]. https://www.fao.org/faostat/en/#data/QCL",
        "Funk, C., Peterson, P., Landsfeld, M., Pedreros, D., Verdin, J., Shukla, S., Husak, G., Rowland, J., Harrison, L., Hoell, A., & Michaelsen, J. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. Scientific Data, 2, 150066. https://www.chc.ucsb.edu/data/chirps",
        "NASA Langley Research Center. (2025). Prediction Of Worldwide Energy Resources (POWER) Project: Agroclimatology (AG) Monthly API [Dataset]. https://power.larc.nasa.gov/",
        "Runfola, D., Anderson, A., Baier, H., Crittenden, M., Dowker, E., Fuhrig, S., Goodman, S., Grimsley, G., Layko, R., Melville, G., Mulder, M., Oberman, R., Panganiban, J., Peck, A., Seitz, L., Shea, S., Slevin, H., Youngerman, R., & Hobbs, L. (2020). geoBoundaries: A global database of political administrative boundaries. PLOS ONE, 15(4), e0231866. https://www.geoboundaries.org/",
        "Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. Journal of the Royal Statistical Society: Series B, 57(1), 289–300.",
        "Kendall, M. G. (1975). Rank correlation methods (4th ed.). Charles Griffin.",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)
        p.paragraph_format.space_after = Pt(4)
        for r in p.runs:
            r.font.name = "Tahoma"
            r.font.size = Pt(11)

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Saved Word report: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")
    return OUT_DOCX


if __name__ == "__main__":
    build_report()
