"""
Build updated synopsis Word document.
Preserves all original content; adds:
  - Research Hypotheses section (H0/H1 for each RQ)
  - Updated Data Dictionary (actual variables collected)
APA 7 formatting throughout.
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUT_PATH = os.path.join(os.path.dirname(__file__), "..",
                        "QM640_Synopsis_AirQuality_Updated.docx")

# ── Helpers ───────────────────────────────────────────────────────────────────

def set_font(run, bold=False, italic=False, size=12, name="Times New Roman"):
    run.bold   = bold
    run.italic = italic
    run.font.name = name
    run.font.size = Pt(size)

def heading(doc, text, level=1):
    """APA-style bold heading (not using Word heading styles to stay clean)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    run = p.add_run(text)
    set_font(run, bold=True)
    return p

def subheading(doc, text):
    """APA-style italic subheading."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    run = p.add_run(text)
    set_font(run, italic=True)
    return p

def body(doc, text, indent=True):
    """Double-spaced body paragraph with first-line indent."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before    = Pt(0)
    p.paragraph_format.space_after     = Pt(0)
    p.paragraph_format.line_spacing    = Pt(24)   # double spacing
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.5)
    run = p.add_run(text)
    set_font(run)
    return p

def bullet(doc, text, level=0):
    """Bullet point."""
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    p.paragraph_format.line_spacing = Pt(24)
    p.paragraph_format.left_indent  = Inches(0.5 + level * 0.25)
    run = p.add_run(text)
    set_font(run)
    return p

def blank(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    p.paragraph_format.line_spacing = Pt(24)
    return p

def page_break(doc):
    doc.add_page_break()

def add_table_row(table, cells, bold_first=False):
    row = table.add_row()
    for i, (cell, text) in enumerate(zip(row.cells, cells)):
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
        run = p.add_run(text)
        set_font(run, bold=(bold_first and i == 0), size=11)
    return row

def make_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    # Header row
    hdr = table.rows[0]
    for i, (cell, h) in enumerate(zip(hdr.cells, headers)):
        p = cell.paragraphs[0]
        run = p.add_run(h)
        set_font(run, bold=True, size=11)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
    for row_data in rows:
        add_table_row(table, row_data)
    if col_widths:
        for i, row in enumerate(table.rows):
            for j, cell in enumerate(row.cells):
                cell.width = Inches(col_widths[j])
    return table

def set_page_number(doc):
    """Add page number to header (right-aligned, APA7)."""
    section = doc.sections[0]
    header  = section.header
    p = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)

# ══════════════════════════════════════════════════════════════════════════════
# BUILD DOCUMENT
# ══════════════════════════════════════════════════════════════════════════════

def build():
    doc = Document()

    # Margins — 1 inch all sides (APA7)
    for section in doc.sections:
        section.top_margin    = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin   = Inches(1)
        section.right_margin  = Inches(1)

    # Default style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    set_page_number(doc)

    # ── TITLE PAGE ────────────────────────────────────────────────────────────
    for _ in range(5):
        blank(doc)

    for line in ["Data Analytics Capstone", ""]:
        p = doc.add_paragraph(line)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = Pt(24)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)
        for run in p.runs:
            set_font(run)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    run = p.add_run("Predictive Modeling and Early Warning System for Short-Term Air\nPollution Spikes in Indian Cities")
    set_font(run, bold=True)

    blank(doc)

    for line in ["", "Synopsis", "", "Anuj Agrawal", "", "Walsh College", "",
                 "QM640: Data Analytics Capstone", "", "Rishab Pandey", "", "Term 5", "", "",
                 "April 6, 2026"]:
        p = doc.add_paragraph(line)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = Pt(24)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)
        for run in p.runs:
            set_font(run)

    page_break(doc)

    # ── INTRODUCTION ──────────────────────────────────────────────────────────
    heading(doc, "Introduction")
    blank(doc)

    heading(doc, "Background and Context")
    blank(doc)

    body(doc, "Air pollution is one of the most critical environmental and public health "
         "challenges in India, particularly in urban regions. Cities such as Delhi, Mumbai, "
         "and Hyderabad frequently experience hazardous levels of particulate matter (PM2.5 "
         "and PM10) and gaseous pollutants such as nitrogen dioxide (NO\u2082), sulfur dioxide "
         "(SO\u2082), carbon monoxide (CO), and ozone (O\u2083). These pollutants are strongly "
         "associated with respiratory and cardiovascular diseases, leading to increased mortality "
         "and economic burden (World Health Organization [WHO], 2021).")
    blank(doc)

    body(doc, "Government agencies such as the Central Pollution Control Board provide "
         "real-time air quality monitoring across cities, while meteorological data from the "
         "India Meteorological Department captures environmental conditions influencing "
         "pollutant dispersion. Despite the availability of high-frequency data, current systems "
         "are largely descriptive and lack predictive capabilities (Kumar et al., 2020).")
    blank(doc)

    body(doc, "Air pollution is influenced by multiple interacting factors, including "
         "meteorological conditions, vehicular emissions, industrial activities, and seasonal "
         "effects such as crop burning and temperature inversions (Guttikunda & Gurjar, 2012). "
         "However, existing approaches do not integrate these variables into predictive "
         "frameworks that support proactive decision-making. Consequently, interventions such "
         "as traffic restrictions and construction bans are implemented reactively, limiting "
         "their effectiveness.")
    blank(doc)

    body(doc, "This study proposes a predictive and simulation-based early warning system "
         "integrating air quality and meteorological data to anticipate pollution spikes and "
         "support proactive environmental governance.")
    blank(doc)

    # Problem Statement
    heading(doc, "Problem Statement")
    blank(doc)

    body(doc, "Air pollution management in Indian cities is predominantly reactive, with "
         "interventions implemented only after pollution levels reach hazardous thresholds. "
         "Although high-frequency air quality and meteorological data are available, there is "
         "a lack of integrated analytical frameworks capable of predicting short-term pollution "
         "spikes and evaluating the impact of environmental factors. This limits the ability of "
         "policymakers and urban administrators to take timely preventive actions. This study "
         "addresses this gap by developing a predictive and simulation-based early warning "
         "system to enable proactive air quality management and reduce public health risks.")
    blank(doc)

    # Purpose
    heading(doc, "Purpose of the Study")
    blank(doc)

    body(doc, "The purpose of this study is to develop a data-driven early warning system "
         "for short-term air pollution spikes in Indian cities. The study aims to:")
    blank(doc)

    for b in ["Predict short-term air pollution spikes",
              "Identify key environmental drivers",
              "Simulate environmental impact scenarios",
              "Support proactive decision-making"]:
        bullet(doc, b)
    blank(doc)

    # Scope and Objectives
    heading(doc, "Scope and Objectives")
    blank(doc)

    rqs = [
        ("RQ1:", "What meteorological and pollutant factors significantly contribute to "
         "short-term air pollution spikes in Indian cities?"),
        ("RQ2:", "How accurately can short-term air pollution spikes (6\u201324 hours ahead) "
         "be predicted using time-series and machine learning models?"),
        ("RQ3:", "How do variations in environmental factors influence the likelihood and "
         "severity of pollution spikes?"),
        ("RQ4:", "What threshold-based early warning strategies can enable timely "
         "interventions and reduce health risks?"),
    ]
    for label, text in rqs:
        p = body(doc, f"{label} {text}")
        blank(doc)

    # ── RESEARCH HYPOTHESES (NEW SECTION) ─────────────────────────────────────
    heading(doc, "Research Hypotheses")
    blank(doc)

    body(doc, "Formal null and alternative hypotheses are specified for each research "
         "question to guide the statistical analysis and model evaluation. A significance "
         "level of \u03b1 = 0.05 is adopted throughout, consistent with the power analysis "
         "parameters established in the sample size determination.")
    blank(doc)

    # RQ1 hypotheses
    heading(doc, "Hypotheses for RQ1")
    blank(doc)

    body(doc, "H\u2080\u2081: No meteorological or pollutant variable has a statistically "
         "significant relationship with short-term air quality index (AQI) spikes in Indian "
         "cities. Formally, all regression coefficients are equal to zero "
         "(\u03b2\u2081 = \u03b2\u2082 = \u2026 = \u03b2k = 0), and all pairwise "
         "Pearson and Spearman correlations between the predictors and AQI spike occurrence "
         "are zero (r = 0, p \u2265 0.05).")
    blank(doc)

    body(doc, "H\u2081\u2081: At least one meteorological or pollutant variable has a "
         "statistically significant relationship with short-term AQI spikes in Indian cities "
         "(\u03b2i \u2260 0 for at least one i, p < 0.05). Based on established atmospheric "
         "science literature, PM2.5 concentration is expected to exert a significant positive "
         "influence on AQI spike occurrence, while wind speed is expected to exert a "
         "significant negative influence through enhanced pollutant dispersion "
         "(Guttikunda & Gurjar, 2012; Seinfeld & Pandis, 2016).")
    blank(doc)

    body(doc, "Supporting sub-hypotheses are specified as follows. First, PM2.5 concentration "
         "has no significant effect on AQI spike occurrence (H\u2080\u2081a: \u03b2PM2.5 = 0) "
         "versus PM2.5 has a significant positive effect (H\u2081\u2081a: \u03b2PM2.5 > 0). "
         "Second, wind speed has no significant effect on AQI spike probability "
         "(H\u2080\u2081b: \u03b2wind = 0) versus higher wind speed significantly reduces "
         "AQI spike probability (H\u2081\u2081b: \u03b2wind < 0). Third, seasonal industrial "
         "activity indicators, specifically the crop burning season and sugar crushing season "
         "flags, have no significant effect on AQI spikes (H\u2080\u2081c: \u03b2ind = 0) "
         "versus these indicators are significant positive predictors of elevated AQI "
         "(H\u2081\u2081c: \u03b2ind > 0).")
    blank(doc)

    # RQ2 hypotheses
    heading(doc, "Hypotheses for RQ2")
    blank(doc)

    body(doc, "H\u2080\u2082: Time-series and machine learning models, including ARIMA, "
         "Random Forest, XGBoost, and LSTM, do not predict short-term AQI spikes more "
         "accurately than a naive persistence baseline, which assumes the AQI at the next "
         "time step equals the current observed AQI. Formally, the root mean square error "
         "(RMSE) and area under the receiver operating characteristic curve (AUC) of each "
         "candidate model are not statistically different from those of the baseline "
         "(RMSE_model \u2265 RMSE_baseline; AUC_model \u2264 0.50).")
    blank(doc)

    body(doc, "H\u2081\u2082: At least one predictive model significantly outperforms the "
         "naive persistence baseline in forecasting AQI spikes 6\u201324 hours ahead, as "
         "evidenced by a lower RMSE, a higher F1-score for the spike class, and an AUC "
         "exceeding 0.70 (Chen & Guestrin, 2016; Kumar et al., 2020). It is further "
         "hypothesised that ensemble machine learning approaches will demonstrate superior "
         "performance relative to univariate ARIMA models, given their capacity to capture "
         "nonlinear interactions among meteorological, pollutant, and contextual features.")
    blank(doc)

    body(doc, "Two directional sub-hypotheses are additionally specified. H\u2080\u2082a "
         "posits that prediction accuracy does not differ significantly between ARIMA and "
         "ML models, while H\u2081\u2082a posits that ML models achieve statistically "
         "lower RMSE than ARIMA across all forecast horizons. H\u2080\u2082b posits that "
         "prediction accuracy does not degrade as the forecast horizon extends from 6 to "
         "24 hours, while H\u2081\u2082b posits that accuracy degrades significantly at "
         "longer horizons, reflecting the inherent uncertainty of atmospheric systems.")
    blank(doc)

    # RQ3 hypotheses
    heading(doc, "Hypotheses for RQ3")
    blank(doc)

    body(doc, "H\u2080\u2083: Controlled variations in environmental factors\u2014including "
         "wind speed, ambient temperature, rainfall, and PM2.5 concentration\u2014produce "
         "no statistically significant change in the predicted likelihood or severity of AQI "
         "spikes. Formally, the elasticity of predicted AQI with respect to each variable "
         "is zero (\u03b5 = %\u0394AQI / %\u0394Variable = 0 for all variables tested), "
         "and group comparisons between seasonal and event-based strata yield no significant "
         "differences (p \u2265 0.05).")
    blank(doc)

    body(doc, "H\u2081\u2083: Significant variation in at least one environmental factor "
         "produces a measurable and statistically significant change in AQI spike likelihood "
         "and severity (\u03b5 \u2260 0, p < 0.05). Specific directional expectations, "
         "informed by the literature and atmospheric dynamics, include: (a) a 20% increase "
         "in wind speed is expected to yield a statistically significant reduction in "
         "predicted AQI; (b) monsoon-season observations (June 15 to September 30) are "
         "expected to exhibit significantly lower AQI spike probability relative to winter "
         "months, attributable to wet deposition of particulate matter; (c) festival days, "
         "particularly Diwali, are expected to show significantly elevated AQI and spike "
         "probability relative to non-festival baseline periods; and (d) cities characterised "
         "by higher industrial proximity scores are expected to exhibit significantly higher "
         "baseline AQI levels (Guttikunda & Gurjar, 2012).")
    blank(doc)

    # RQ4 hypotheses
    heading(doc, "Hypotheses for RQ4")
    blank(doc)

    body(doc, "H\u2080\u2084: A threshold-based early warning system derived from the "
         "predictive model does not significantly reduce the false negative rate (FNR) "
         "relative to a no-warning baseline, and does not achieve a ROC-AUC that is "
         "meaningfully different from random classification "
         "(FNR_system \u2265 FNR_baseline; AUC \u2264 0.70).")
    blank(doc)

    body(doc, "H\u2081\u2084: The threshold-optimised early warning system achieves a "
         "false negative rate below 20%, a ROC-AUC exceeding 0.80, and a statistically "
         "significant improvement in spike detection relative to the baseline, thereby "
         "enabling actionable and timely public health alerts. The FNR criterion is "
         "designated as the primary evaluation metric, as a missed spike alert constitutes "
         "a direct public health risk. It is further hypothesised that a composite risk "
         "score incorporating AQI, PM2.5, and the inverse of wind speed will outperform "
         "a single-variable AQI threshold in terms of both recall and AUC "
         "(McNemar\u2019s test, p < 0.05).")
    blank(doc)

    body(doc, "Additionally, H\u2080\u2084a posits that optimising the classification "
         "threshold via the ROC curve does not improve recall significantly relative to "
         "the default 0.5 threshold, while H\u2081\u2084a posits that threshold "
         "optimisation yields a statistically significant improvement in recall without "
         "an unacceptable reduction in precision.")
    blank(doc)

    # ── SAMPLE SIZE ───────────────────────────────────────────────────────────
    heading(doc, "Sample Size Calculation")
    blank(doc)

    make_table(doc,
        headers=["Research Question", "Method Used", "Key Parameters", "Minimum Sample Size (N)"],
        rows=[
            ["RQ1", "Power Analysis", "\u03b1 = 0.05, Power = 0.8, Effect size = 0.15", "85"],
            ["RQ2", "Time Series",    "Train-test split",                                "\u2265 500"],
            ["RQ3", "Simulation",     "Scenario-based",                                  "\u2265 300"],
            ["RQ4", "Confidence Interval", "Z = 1.96, e = 0.05, p = 0.5",               "385"],
        ],
        col_widths=[1.3, 1.3, 2.5, 1.4]
    )
    blank(doc)

    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("Final sample size selected: ")
    set_font(run)
    run2 = p.add_run("\u2265 500 observations")
    set_font(run2, bold=True)
    blank(doc)

    page_break(doc)

    # ── DATA DESCRIPTION ──────────────────────────────────────────────────────
    heading(doc, "Data Description")
    blank(doc)

    heading(doc, "Data Sources")
    blank(doc)

    body(doc, "Air quality data were obtained from the Copernicus Atmosphere Monitoring "
         "Service (CAMS) global reanalysis, accessed through the Open-Meteo Air Quality "
         "API. CAMS provides hourly modelled concentrations of key pollutants grounded in "
         "assimilation of observational data from national monitoring networks, including "
         "those operated by the Central Pollution Control Board (CPCB) of India. "
         "Meteorological data were sourced from the ERA5 hourly reanalysis dataset produced "
         "by the European Centre for Medium-Range Weather Forecasts (ECMWF), accessed "
         "through the Open-Meteo Historical Weather API. ERA5 is the operational standard "
         "for atmospheric reanalysis in environmental research and aligns methodologically "
         "with data collected by the India Meteorological Department (IMD). Indian festival "
         "and public holiday dates were compiled from the official \u2018holidays\u2019 "
         "Python library (Government of India gazetted holidays) and peer-reviewed event "
         "calendars for the 2023\u20132025 study period.")
    blank(doc)

    body(doc, "The final dataset covers three cities\u2014Delhi, Mumbai, and "
         "Hyderabad\u2014at hourly resolution from January 1, 2023, to December 31, 2025, "
         "yielding 26,304 observations per city and 78,912 total observations across all "
         "cities, substantially exceeding the minimum sample size requirement of 500.")
    blank(doc)

    body(doc, "All data used in this study are drawn exclusively from publicly available, "
         "open-access sources operating under open-data licensing frameworks. The CAMS "
         "reanalysis and ERA5 datasets are freely accessible under the Copernicus Data "
         "Store licence, which permits unrestricted academic and research use. No data "
         "involving human subjects, personally identifiable information, or sensitive "
         "personal records are collected or processed at any stage of this study. "
         "Accordingly, the research does not require institutional ethics board review, "
         "and all data may be accessed, reproduced, and verified by any party involved "
         "in the evaluation or replication of this work.")
    blank(doc)

    body(doc, "The complete dataset, processing scripts, and model code are hosted in a "
         "publicly accessible GitHub repository at "
         "https://github.com/anujagrawal-analyst/air-quality-india-capstone. "
         "The repository includes raw data downloads, the feature engineering pipeline, "
         "all model training scripts, and a data dictionary, ensuring full reproducibility "
         "of results.")
    blank(doc)

    # Updated Data Dictionary
    heading(doc, "Data Dictionary")
    blank(doc)

    body(doc, "Feature engineering incorporates temporal, lag-based, meteorological, "
         "pollutant, and contextual variables to capture both immediate and delayed effects "
         "of pollution dynamics, as well as the influence of seasonal industrial activity "
         "and cultural events on air quality.")
    blank(doc)

    body(doc, "All 36 variables included in the analytical framework are operationally "
         "measurable and computationally verifiable. Continuous pollutant and "
         "meteorological variables are expressed in internationally recognised physical "
         "units (\u03bcg/m\u00b3, \u00b0C, m/s, hPa, mm, W/m\u00b2) and are retrieved "
         "directly from instrument-grounded reanalysis systems. Derived features, "
         "including lag variables, rolling averages, and binary flags, are computed "
         "deterministically from the primary variables using transparent, rule-based "
         "transformations with no subjective judgement required. The Indian AQI is "
         "calculated according to the CPCB sub-index methodology, an established "
         "national standard with published breakpoint tables. No latent, proxy-only, "
         "or subjectively scored variables are included in the dataset.")
    blank(doc)

    # Target variables
    subheading(doc, "Target Variables")
    blank(doc)
    make_table(doc,
        headers=["Variable", "Type", "Description", "Source"],
        rows=[
            ["Indian_AQI",  "Numeric", "Air Quality Index computed using CPCB sub-index method from pollutant 24-h/8-h rolling averages", "Derived (CAMS)"],
            ["AQI_Spike",   "Binary",  "1 if Indian_AQI > 200 or AQI increases by > 50 within a 6-hour window", "Derived"],
        ],
        col_widths=[1.3, 0.8, 3.2, 1.2]
    )
    blank(doc)

    # Pollutant variables
    subheading(doc, "Pollutant Variables (Core Drivers)")
    blank(doc)
    make_table(doc,
        headers=["Variable", "Type", "Description", "Source"],
        rows=[
            ["PM2.5",   "Numeric", "Fine particulate matter, diameter < 2.5 \u03bcm (\u03bcg/m\u00b3)",          "CAMS"],
            ["PM10",    "Numeric", "Coarse particulate matter, diameter < 10 \u03bcm (\u03bcg/m\u00b3)",         "CAMS"],
            ["NO\u2082","Numeric", "Nitrogen dioxide concentration (\u03bcg/m\u00b3)",                            "CAMS"],
            ["SO\u2082","Numeric", "Sulfur dioxide concentration (\u03bcg/m\u00b3)",                              "CAMS"],
            ["CO",      "Numeric", "Carbon monoxide concentration (\u03bcg/m\u00b3; converted to mg/m\u00b3 for AQI sub-index)", "CAMS"],
            ["O\u2083", "Numeric", "Ground-level ozone concentration (\u03bcg/m\u00b3)",                          "CAMS"],
            ["Dust",    "Numeric", "Atmospheric dust concentration (\u03bcg/m\u00b3)",                            "CAMS"],
            ["UV_Index","Numeric", "Ultraviolet radiation index; proxy for photochemical ozone formation",        "CAMS"],
        ],
        col_widths=[1.0, 0.8, 3.5, 1.2]
    )
    blank(doc)

    # AQI sub-indices
    subheading(doc, "AQI Sub-Index Variables (Computed)")
    blank(doc)
    body(doc, "Six pollutant-specific sub-indices are computed using the CPCB linear "
         "interpolation formula applied to rolling-average concentrations. The maximum "
         "sub-index across all pollutants determines the final Indian AQI value.", indent=False)
    blank(doc)
    make_table(doc,
        headers=["Variable", "Type", "Description", "Source"],
        rows=[
            ["AQI_Sub_PM25", "Numeric", "PM2.5 sub-index (24-h rolling average)",  "Derived"],
            ["AQI_Sub_PM10", "Numeric", "PM10 sub-index (24-h rolling average)",    "Derived"],
            ["AQI_Sub_NO2",  "Numeric", "NO\u2082 sub-index (24-h rolling average)","Derived"],
            ["AQI_Sub_SO2",  "Numeric", "SO\u2082 sub-index (24-h rolling average)","Derived"],
            ["AQI_Sub_CO",   "Numeric", "CO sub-index (8-h rolling average)",       "Derived"],
            ["AQI_Sub_O3",   "Numeric", "O\u2083 sub-index (8-h rolling average)",  "Derived"],
        ],
        col_widths=[1.3, 0.8, 3.2, 1.2]
    )
    blank(doc)

    # Meteorological variables
    subheading(doc, "Meteorological Variables (Critical Drivers)")
    blank(doc)
    make_table(doc,
        headers=["Variable", "Type", "Description", "Source"],
        rows=[
            ["Temperature",    "Numeric",     "Ambient temperature at 2 m height (\u00b0C)",       "ERA5"],
            ["Humidity",       "Numeric",     "Relative humidity at 2 m height (%)",                "ERA5"],
            ["Wind_Speed",     "Numeric",     "Wind speed at 10 m height (m/s)",                    "ERA5"],
            ["Wind_Direction", "Numeric",     "Wind direction at 10 m height (degrees, 0\u2013360)","ERA5"],
            ["Rainfall",       "Numeric",     "Total precipitation (mm/h)",                         "ERA5"],
            ["Pressure",       "Numeric",     "Surface atmospheric pressure (hPa)",                 "ERA5"],
            ["Solar_Radiation","Numeric",     "Shortwave solar radiation (W/m\u00b2)",               "ERA5"],
            ["Cloud_Cover",    "Numeric",     "Total cloud cover fraction (%); influences photochemical reactions", "ERA5"],
        ],
        col_widths=[1.3, 0.8, 3.2, 1.2]
    )
    blank(doc)

    # Time-based features
    subheading(doc, "Time-Based Features (Derived)")
    blank(doc)
    make_table(doc,
        headers=["Variable", "Type", "Description", "Source"],
        rows=[
            ["Hour",         "Numeric",     "Hour of day (0\u201323)",                          "Derived"],
            ["Day_of_Week",  "Categorical", "Day of the week (0 = Monday, 6 = Sunday)",         "Derived"],
            ["Month",        "Numeric",     "Calendar month (1\u201312)",                        "Derived"],
            ["Season",       "Categorical", "Winter / Summer / Monsoon / Post-Monsoon",          "Derived"],
            ["Is_Weekend",   "Binary",      "1 if Saturday or Sunday",                           "Derived"],
            ["Is_Rush_Hour", "Binary",      "1 on weekdays between 07:00\u201310:00 and 17:00\u201321:00; serves as traffic intensity proxy", "Derived"],
            ["Is_Night",     "Binary",      "1 between 22:00 and 05:59; captures nocturnal boundary layer effects", "Derived"],
        ],
        col_widths=[1.3, 0.9, 3.1, 1.2]
    )
    blank(doc)

    # Lag and rolling features
    subheading(doc, "Lag and Rolling Features (Time-Series Dynamics)")
    blank(doc)
    make_table(doc,
        headers=["Variable", "Type", "Description", "Source"],
        rows=[
            ["AQI_Lag_1",         "Numeric", "Indian AQI at previous hour (t \u2212 1)",            "Derived"],
            ["AQI_Lag_3",         "Numeric", "Indian AQI three hours prior (t \u2212 3)",            "Derived"],
            ["AQI_Lag_6",         "Numeric", "Indian AQI six hours prior (t \u2212 6)",              "Derived"],
            ["AQI_Lag_12",        "Numeric", "Indian AQI twelve hours prior (t \u2212 12)",          "Derived"],
            ["PM2.5_Lag_1",       "Numeric", "PM2.5 concentration at previous hour",                 "Derived"],
            ["PM2.5_Lag_3",       "Numeric", "PM2.5 concentration three hours prior",                "Derived"],
            ["AQI_Rolling_Mean_3","Numeric", "3-hour moving average of Indian AQI",                  "Derived"],
            ["AQI_Rolling_Mean_6","Numeric", "6-hour moving average of Indian AQI",                  "Derived"],
            ["AQI_Rolling_Mean_24","Numeric","24-hour moving average of Indian AQI",                 "Derived"],
            ["AQI_Delta_1h",      "Numeric", "Change in AQI from t\u22121 to t; captures rate of deterioration", "Derived"],
            ["AQI_Delta_6h",      "Numeric", "Change in AQI over prior 6 hours; used in spike flag definition",  "Derived"],
        ],
        col_widths=[1.5, 0.8, 3.0, 1.2]
    )
    blank(doc)

    # Event and external features
    subheading(doc, "Event and External Features (High Impact)")
    blank(doc)
    make_table(doc,
        headers=["Variable", "Type", "Description", "Source"],
        rows=[
            ["Festival_Flag",         "Binary",  "1 during major Indian festivals (e.g., Diwali, Holi, Dussehra) and one day prior and following; covers 18 distinct events across the study period", "Derived"],
            ["Crop_Burning_Season",   "Binary",  "1 from October 15 to November 30; corresponds to paddy stubble burning in Punjab and Haryana, the primary driver of winter pollution episodes in Delhi", "Derived"],
            ["Sugar_Crushing_Season", "Binary",  "1 during city-specific sugarcane crushing periods when mills combust bagasse: Delhi/UP (October\u2013March), Mumbai/Maharashtra (November\u2013April), Hyderabad/Karnataka (November\u2013March)", "Derived"],
            ["Brick_Kiln_Season",     "Binary",  "1 from February 1 to June 30; brick kilns operate during the dry season and are a significant source of PM10, PM2.5, and SO\u2082", "Derived"],
            ["Monsoon_Suppression",   "Binary",  "1 from June 15 to September 30; monsoon rainfall suppresses pollutant concentrations through wet deposition, acting as a negative risk indicator", "Derived"],
            ["Thermal_Plant_Proximity","Numeric","Ordinal score (0\u20132) reflecting proximity to coal and gas thermal power plants: Delhi = 2 (Badarpur, Rajghat, NTPC Dadri); Mumbai = 1 (Trombay, Uran); Hyderabad = 1 (Kothagudem, Ramagundam)", "Derived"],
            ["Industrial_Zone_Score", "Numeric", "Composite ordinal score (1\u20133) reflecting predominant industrial activity: Hyderabad = 3 (pharmaceutical manufacturing, granite mining); Mumbai = 2 (petrochemical, port); Delhi = 1 (automotive, light manufacturing)", "Derived"],
        ],
        col_widths=[1.6, 0.8, 3.5, 0.6]
    )
    blank(doc)

    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("Total variables: 36")
    set_font(run, bold=True)
    blank(doc)

    body(doc, "Complete data and code are made publicly available on GitHub to support "
         "reproducibility and open science.")
    blank(doc)

    page_break(doc)

    # ── ANALYTIC APPROACH ─────────────────────────────────────────────────────
    heading(doc, "Analytic Approach")
    blank(doc)

    body(doc, "This study adopts a hybrid analytical framework combining:")
    blank(doc)

    for item in [
        "Statistical modelling (interpretability)",
        "Time-series forecasting (temporal dynamics)",
        "Machine learning (non-linear patterns)",
        "Simulation (decision support)",
        "Large Language Model integration (contextual alert generation)",
    ]:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.line_spacing = Pt(24)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)
        p.paragraph_format.left_indent  = Inches(0.5)
        run = p.add_run(item)
        set_font(run)
    blank(doc)

    body(doc, "This ensures both prediction accuracy and explainability, which is critical "
         "for policy applications.")
    blank(doc)

    # ── SOLUTION TO RQ1-4 ─────────────────────────────────────────────────────
    heading(doc, "Solution to RQ1\u20134")
    blank(doc)

    heading(doc, "RQ1: Driver Identification (Causal and Statistical Analysis)")
    blank(doc)

    body(doc, "Identify key meteorological and pollutant factors influencing AQI spikes.", indent=False)
    blank(doc)

    subheading(doc, "Methods")
    blank(doc)

    body(doc, "1. Correlation Analysis", indent=False)
    bullet(doc, "Pearson/Spearman correlation")
    bullet(doc, "Detect linear and monotonic relationships")
    blank(doc)

    body(doc, "2. Multiple Linear Regression", indent=False)
    blank(doc)
    body(doc, "Model:", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("AQI\u209c = \u03b2\u2080 + \u03b2\u2081PM2.5\u209c + \u03b2\u2082Temp\u209c + \u03b2\u2083Wind\u209c + \u22ef + \u03b5\u209c")
    set_font(run, italic=True)
    blank(doc)

    body(doc, "3. Feature Importance (ML-based)", indent=False)
    bullet(doc, "Random Forest feature importance")
    bullet(doc, "XGBoost SHAP values")
    blank(doc)

    subheading(doc, "Output")
    blank(doc)
    bullet(doc, "Significant predictors")
    bullet(doc, "Direction of influence (positive/negative)")
    bullet(doc, "Relative importance ranking")
    blank(doc)

    subheading(doc, "Evaluation Metrics")
    blank(doc)
    body(doc, "R\u00b2 (Coefficient of Determination)", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("R\u00b2 = 1 \u2212 [\u03a3(y \u2212 \u0177)\u00b2 / \u03a3(y \u2212 \u0233)\u00b2]")
    set_font(run, italic=True)
    blank(doc)

    body(doc, "Adjusted R\u00b2", indent=False)
    bullet(doc, "Penalizes overfitting")
    blank(doc)
    body(doc, "p-values", indent=False)
    bullet(doc, "Statistical significance")
    blank(doc)

    # RQ2
    heading(doc, "RQ2: Prediction of AQI Spikes")
    blank(doc)
    subheading(doc, "Objective")
    blank(doc)
    body(doc, "Predict AQI or classify spikes (6\u201324 hours ahead).", indent=False)
    blank(doc)
    subheading(doc, "Methods")
    blank(doc)

    body(doc, "1. Time-Series Models", indent=False)
    blank(doc)
    body(doc, "ARIMA Model", indent=False)
    blank(doc)
    body(doc, "Captures:", indent=False)
    bullet(doc, "Trend")
    bullet(doc, "Seasonality")
    bullet(doc, "Autocorrelation")
    blank(doc)

    body(doc, "2. Machine Learning Models", indent=False)
    bullet(doc, "Logistic Regression (interpretable baseline classifier; odds ratios directly quantify predictor influence on spike probability)")
    bullet(doc, "Random Forest (ensemble classifier; Gini-based feature importance for RQ1 driver analysis)")
    bullet(doc, "XGBoost (gradient-boosted classifier; SHAP values for RQ1; primary prediction model for RQ2)")
    bullet(doc, "LSTM (Long Short-Term Memory network; captures sequential dependencies in hourly AQI time series)")
    blank(doc)

    body(doc, "3. Classification Setup", indent=False)
    blank(doc)
    body(doc, "Target:", indent=False)
    bullet(doc, "Binary classification (Spike / No Spike)")
    blank(doc)

    subheading(doc, "Evaluation Metrics")
    blank(doc)
    body(doc, "Regression Metrics (for AQI prediction)", indent=False)
    blank(doc)
    body(doc, "RMSE", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("RMSE = \u221a[(1/n) \u03a3(y \u2212 \u0177)\u00b2]")
    set_font(run, italic=True)
    blank(doc)

    body(doc, "MAE", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("MAE = (1/n) \u03a3 |y \u2212 \u0177|")
    set_font(run, italic=True)
    blank(doc)

    body(doc, "Classification Metrics (for spike detection)", indent=False)
    blank(doc)

    metrics = [
        ("Accuracy", "Accuracy = (TP + TN) / (TP + TN + FP + FN)"),
        ("Precision", "Precision = TP / (TP + FP)"),
        ("Recall",    "Recall = TP / (TP + FN)"),
        ("F1 Score",  "F1 = 2 \u00b7 (Precision \u00d7 Recall) / (Precision + Recall)"),
    ]
    for label, formula in metrics:
        body(doc, label, indent=False)
        blank(doc)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = Pt(24)
        run = p.add_run(formula)
        set_font(run, italic=True)
        blank(doc)

    body(doc, "Why Multiple Metrics?", indent=False)
    bullet(doc, "RMSE \u2192 penalizes large errors")
    bullet(doc, "MAE \u2192 robust to outliers")
    bullet(doc, "Recall \u2192 critical for health risk detection")
    blank(doc)

    # RQ3
    heading(doc, "RQ3: Scenario Simulation (Key Differentiator)")
    blank(doc)
    subheading(doc, "Objective")
    blank(doc)
    body(doc, "Understand how environmental changes impact AQI.", indent=False)
    blank(doc)
    subheading(doc, "Methods")
    blank(doc)

    body(doc, "1. Sensitivity Analysis", indent=False)
    blank(doc)
    body(doc, "Change one variable at a time:", indent=False)
    blank(doc)
    body(doc, "Example:", indent=False)
    bullet(doc, "Increase wind speed by 20%")
    bullet(doc, "Observe AQI change")
    blank(doc)

    body(doc, "2. What-if Simulation", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("AQI = f(PM2.5, Temp, Wind)")
    set_font(run, italic=True)
    blank(doc)

    body(doc, "Simulate:", indent=False)
    bullet(doc, "Reduced PM2.5")
    bullet(doc, "Increased wind dispersion")
    blank(doc)

    body(doc, "3. Partial Dependence Plots", indent=False)
    bullet(doc, "Show marginal effect of variables")
    blank(doc)

    subheading(doc, "Output")
    blank(doc)
    bullet(doc, "Impact of each variable")
    bullet(doc, "Non-linear relationships")
    bullet(doc, "Threshold effects")
    blank(doc)

    subheading(doc, "Evaluation Metrics")
    blank(doc)
    bullet(doc, "Change in predicted AQI")
    bullet(doc, "Elasticity:")
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("Elasticity = %\u0394AQI / %\u0394Variable")
    set_font(run, italic=True)
    blank(doc)

    # RQ4
    heading(doc, "RQ4: Early Warning System Design")
    blank(doc)
    subheading(doc, "Objective")
    blank(doc)
    body(doc, "Translate predictions into actionable alerts.", indent=False)
    blank(doc)
    subheading(doc, "Methods")
    blank(doc)

    body(doc, "1. Threshold-Based Rules", indent=False)
    blank(doc)
    body(doc, "Example:", indent=False)
    bullet(doc, "AQI > 200 \u2192 Alert")
    bullet(doc, "Predicted AQI increase > 50 \u2192 Warning")
    blank(doc)

    body(doc, "2. Risk Scoring Model", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("RiskScore = w\u2081AQI + w\u2082PM2.5 + w\u2083Wind\u207b\u00b9")
    set_font(run, italic=True)
    blank(doc)

    body(doc, "3. Classification Threshold Optimization", indent=False)
    bullet(doc, "ROC Curve")
    bullet(doc, "Optimal threshold selection")
    blank(doc)

    body(doc, "4. Large Language Model (LLM) \u2014 Contextual Alert Generation", indent=False)
    blank(doc)
    body(doc, "A Large Language Model (LLM), accessed via the Claude API (Anthropic, 2024), "
         "is integrated as an intelligent decision support layer within the early warning "
         "system. The LLM does not perform prediction; rather, it receives structured "
         "outputs from the best-performing predictive model\u2014comprising the forecast "
         "AQI value, spike probability, dominant pollutant sub-index, active contextual "
         "flags (festival, crop burning, industrial season), and meteorological "
         "conditions\u2014and generates contextualised, natural language alert messages "
         "and policy recommendations tailored to the severity level and the specific "
         "conditions driving the predicted episode. This approach bridges the gap between "
         "quantitative model output and actionable policy communication, enabling "
         "non-technical stakeholders such as urban administrators and public health "
         "officials to act on predictions without requiring direct engagement with "
         "statistical outputs (Bommasani et al., 2021).", indent=False)
    blank(doc)
    body(doc, "Example alert generated by the LLM layer:", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing    = Pt(24)
    p.paragraph_format.space_before   = Pt(0)
    p.paragraph_format.space_after    = Pt(0)
    p.paragraph_format.left_indent    = Inches(0.75)
    p.paragraph_format.right_indent   = Inches(0.75)
    run = p.add_run(
        "\u201cDelhi is projected to experience a Severe air quality episode "
        "(AQI \u2265 400) within the next 12 hours, primarily driven by elevated "
        "PM2.5 concentrations consistent with active crop burning in Punjab. Wind "
        "speeds are forecast to remain below 2 m/s overnight, limiting pollutant "
        "dispersal. Recommended actions: issue a public health advisory for "
        "vulnerable groups; consider activating Graded Response Action Plan Stage 3; "
        "restrict construction and industrial activity across NCR until 06:00.\u201d"
    )
    set_font(run, italic=True, size=11)
    blank(doc)

    subheading(doc, "Evaluation Metrics")
    blank(doc)
    body(doc, "ROC-AUC", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("AUC = \u222b TPR d(FPR)")
    set_font(run, italic=True)
    blank(doc)

    body(doc, "Confusion Matrix", indent=False)
    blank(doc)
    make_table(doc,
        headers=["Predicted", "Actual"],
        rows=[["TP", "TN"], ["FP", "FN"]],
        col_widths=[1.5, 1.5]
    )
    blank(doc)

    body(doc, "False Negative Rate (Critical)", indent=False)
    blank(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = Pt(24)
    run = p.add_run("FNR = FN / (FN + TP)")
    set_font(run, italic=True)
    blank(doc)
    body(doc, "Important because missing a spike = health risk", indent=False)
    blank(doc)

    # Final integration table
    heading(doc, "Final Integration (How Everything Connects)")
    blank(doc)
    make_table(doc,
        headers=["RQ", "Output"],
        rows=[
            ["RQ1", "Key drivers"],
            ["RQ2", "Prediction model"],
            ["RQ3", "Scenario insights"],
            ["RQ4", "Decision system"],
        ],
        col_widths=[1.0, 3.0]
    )
    blank(doc)

    page_break(doc)

    # ── RECOMMENDATION AND APPLICATION ────────────────────────────────────────
    heading(doc, "Recommendation and Application")
    blank(doc)

    subheading(doc, "Target Users and Benefits")
    blank(doc)

    body(doc, "The early warning system and analytical outputs developed in this study "
         "are designed to deliver actionable value to three primary user groups.")
    blank(doc)

    body(doc, "Pollution control authorities, such as the Central Pollution Control Board "
         "and State Pollution Control Boards, stand to benefit from 6\u201324-hour advance "
         "spike predictions that enable pre-emptive enforcement actions\u2014including "
         "construction activity bans, industrial unit shutdowns, and odd-even vehicle "
         "rationing\u2014before hazardous thresholds are breached rather than after. "
         "The scenario simulation module further allows authorities to model the expected "
         "AQI impact of specific policy interventions, such as a reduction in stubble "
         "burning or an increase in green cover, thereby supporting evidence-based "
         "regulatory decisions.")
    blank(doc)

    body(doc, "Urban administrators and municipal bodies benefit from the city-specific "
         "risk scores and industrial proximity indices, which allow targeted resource "
         "deployment in high-risk zones and seasons. The threshold-based alert framework "
         "can be integrated into existing Smart City dashboards and public notification "
         "systems, enabling automated citizen advisories that reduce unnecessary exposure "
         "to hazardous air quality events.")
    blank(doc)

    body(doc, "Public health agencies can utilise the false-negative-minimised warning "
         "outputs to time hospital preparedness, pre-position respiratory medications, "
         "and issue targeted health advisories for vulnerable populations, including "
         "children, the elderly, and individuals with pre-existing cardiovascular or "
         "pulmonary conditions. The festival and crop-burning flags additionally allow "
         "agencies to plan seasonal health campaigns aligned with predictable pollution "
         "episodes.")
    blank(doc)

    subheading(doc, "Applications")
    blank(doc)
    bullet(doc, "Early warning systems for pollution authorities")
    bullet(doc, "Evidence-based policy planning and intervention evaluation")
    bullet(doc, "Public health risk mitigation and hospital preparedness")
    bullet(doc, "Environmental forecasting and Smart City integration")
    blank(doc)

    page_break(doc)

    # ── REFERENCES ────────────────────────────────────────────────────────────
    heading(doc, "References")
    blank(doc)

    refs = [
        ("Agrawal, A. (2026). ",
         "Air quality prediction and early warning system for Indian cities",
         " [Data set and source code]. GitHub. "
         "https://github.com/anujagrawal-analyst/air-quality-india-capstone"),

        ("Anthropic. (2024). ",
         "Claude API documentation",
         ". https://docs.anthropic.com"),

        ("Bommasani, R., Hudson, D. A., Aditi, E., Altman, R., Arora, S., Sydney, G., "
         "Bernstein, M., Bohg, J., Bosselut, A., Brunskill, E., Brynjolfsson, E., & "
         "Liang, P. (2021). On the opportunities and risks of foundation models. ",
         "arXiv",
         ". https://doi.org/10.48550/arXiv.2108.07258"),

        ("Box, G. E. P., Jenkins, G. M., Reinsel, G. C., & Ljung, G. M. (2015). ",
         "Time series analysis: Forecasting and control",
         " (5th ed.). Wiley."),

        ("Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. ",
         "Proceedings of the ACM SIGKDD International Conference on Knowledge Discovery and Data Mining",
         ", 785\u2013794. https://doi.org/10.1145/2939672.2939785"),

        ("Copernicus Atmosphere Monitoring Service. (n.d.). ",
         "CAMS global atmospheric composition forecasts",
         ". European Centre for Medium-Range Weather Forecasts. https://atmosphere.copernicus.eu"),

        ("Guttikunda, S. K., & Gurjar, B. R. (2012). Role of meteorology in seasonality of air pollution in megacity Delhi, India. ",
         "Environmental Monitoring and Assessment",
         ", 184(5), 3199\u20133211. https://doi.org/10.1007/s10661-011-2182-8"),

        ("Hersbach, H., Bell, B., Berrisford, P., Hirahara, S., Hor\u00e1nyi, A., Mu\u00f1oz-Sabater, J., Nicolas, J., Peubey, C., Radu, R., Schepers, D., Simmons, A., Soci, C., Abdalla, S., Abellan, X., Balsamo, G., Bechtold, P., Biavati, G., Bidlot, J., Bonavita, M., \u2026 Th\u00e9paut, J.-N. (2020). The ERA5 global reanalysis. ",
         "Quarterly Journal of the Royal Meteorological Society",
         ", 146(730), 1999\u20132049. https://doi.org/10.1002/qj.3803"),

        ("Kumar, P., Singh, R. K., & Kumar, N. (2020). Air quality prediction using machine learning algorithms. ",
         "Environmental Science and Pollution Research",
         ", 27, 13443\u201313459."),

        ("Montgomery, D. C., Peck, E. A., & Vining, G. G. (2012). ",
         "Introduction to linear regression analysis",
         " (5th ed.). Wiley."),

        ("Open-Meteo. (n.d.). ",
         "Historical weather API and air quality API",
         ". https://open-meteo.com"),

        ("Seinfeld, J. H., & Pandis, S. N. (2016). ",
         "Atmospheric chemistry and physics",
         " (3rd ed.). Wiley."),

        ("World Health Organization. (2021). ",
         "Air pollution and health",
         ". https://www.who.int"),
    ]

    for parts in refs:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing     = Pt(24)
        p.paragraph_format.space_before     = Pt(0)
        p.paragraph_format.space_after      = Pt(0)
        p.paragraph_format.left_indent      = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)   # hanging indent
        normal_text, italic_text, end_text = parts
        r1 = p.add_run(normal_text); set_font(r1)
        r2 = p.add_run(italic_text); set_font(r2, italic=True)
        r3 = p.add_run(end_text);    set_font(r3)
        blank(doc)

    doc.save(OUT_PATH)
    print(f"Document saved: {OUT_PATH}")


if __name__ == "__main__":
    build()
