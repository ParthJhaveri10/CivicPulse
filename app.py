
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# 1. PAGE CONFIGURATION AND DESIGN SYSTEM
# ============================================================

st.set_page_config(
    page_title="CivicPulse | Municipal Intelligence",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

NAVY = "#142D4E"
NAVY_LIGHT = "#203F63"
TEAL = "#138A8A"
TEAL_LIGHT = "#E6F4F3"
BLUE = "#3977A8"
SKY = "#72A7C9"
GOLD = "#D69E36"
RED = "#C65D5D"
GREEN = "#36866B"
BG = "#F5F8FC"
WHITE = "#FFFFFF"
TEXT = "#23354D"
MUTED = "#68788C"
BORDER = "#E2E9F1"

CHART_COLORS = [TEAL, BLUE, GOLD, RED, GREEN, SKY]

st.markdown("""
<style>
/* ---------- GLOBAL ---------- */

.stApp {
    background-color: #F5F8FC;
    color: #23354D;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* ---------- SIDEBAR ---------- */

[data-testid="stSidebar"] {
    background: #142D4E;
    border-right: 1px solid #203F63;
}

[data-testid="stSidebar"] * {
    color: #F4F7FB !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent;
    padding: 0.55rem 0.65rem;
    border-radius: 8px;
    margin-bottom: 3px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #203F63;
}

[data-testid="stSidebar"] hr {
    border-color: #35516F;
}

.sidebar-brand {
    padding: 1rem 0 1.3rem 0;
}

.sidebar-brand h2 {
    color: #FFFFFF;
    font-size: 1.65rem;
    font-weight: 800;
    margin: 0;
}

.sidebar-brand p {
    color: #B9CADB;
    font-size: 0.82rem;
    margin-top: 0.3rem;
}

/* ---------- HEADER ---------- */

.hero {
    background: linear-gradient(115deg, #142D4E 0%, #167F86 100%);
    border-radius: 17px;
    padding: 2rem 2.2rem;
    margin-bottom: 1.7rem;
    box-shadow: 0 7px 22px rgba(20,45,78,0.12);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 2.5rem;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #E4F2F4 !important;
    font-size: 1rem;
    margin: 0.55rem 0 0 0;
}

/* ---------- SECTION HEADINGS ---------- */

.section-heading {
    color: #142D4E;
    font-size: 1.42rem;
    font-weight: 750;
    margin-top: 1.5rem;
    margin-bottom: 0.3rem;
}

.section-description {
    color: #68788C;
    font-size: 0.93rem;
    margin-bottom: 1rem;
}

.page-kicker {
    color: #138A8A;
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 0.35rem;
}

.page-title {
    color: #142D4E;
    font-size: 2rem;
    font-weight: 800;
    margin: 0 0 0.4rem 0;
}

.page-description {
    color: #68788C;
    font-size: 0.97rem;
    margin-bottom: 1.5rem;
}

/* ---------- KPI CARDS ---------- */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E9F1;
    border-left: 4px solid #138A8A;
    border-radius: 12px;
    padding: 1rem 1.1rem;
    box-shadow: 0 3px 10px rgba(20,45,78,0.04);
    min-height: 115px;
}

div[data-testid="stMetric"] label {
    color: #68788C !important;
    font-size: 0.82rem !important;
    font-weight: 650 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #142D4E !important;
    font-size: 1.65rem !important;
    font-weight: 800 !important;
}

/* ---------- CONTENT CONTAINERS ---------- */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid #E2E9F1;
    border-radius: 12px;
}

div[data-testid="stAlert"] {
    border-radius: 10px;
}

.stDataFrame {
    border: 1px solid #E2E9F1;
    border-radius: 10px;
    overflow: hidden;
}

/* ---------- BUTTONS AND INPUTS ---------- */

.stButton button,
.stDownloadButton button {
    border-radius: 8px;
    font-weight: 650;
}

.stButton button[kind="primary"] {
    background: #138A8A;
    border-color: #138A8A;
}

/* ---------- FOOTER ---------- */

.footer {
    border-top: 1px solid #E2E9F1;
    margin-top: 3rem;
    padding-top: 1rem;
    color: #8290A1;
    font-size: 0.78rem;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 2. REUSABLE FUNCTIONS
# ============================================================

def page_header(kicker, title, description):
    st.markdown(f"""
    <div class="page-kicker">{kicker}</div>
    <div class="page-title">{title}</div>
    <div class="page-description">{description}</div>
    """, unsafe_allow_html=True)


def section(title, description=None):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )
    if description:
        st.markdown(
            f'<div class="section-description">{description}</div>',
            unsafe_allow_html=True
        )


def metric_row(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


def show_table(df, percent_cols=None):
    display = df.copy()

    if percent_cols:
        for col in percent_cols:
            if col in display.columns:
                display[col] = display[col].map(
                    lambda x: f"{x:.1%}" if pd.notna(x) else "—"
                )

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )


def chart_layout(fig, height=400):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Arial",
            color=TEXT,
            size=12
        ),
        title=dict(
            font=dict(size=17, color=NAVY),
            x=0.02
        ),
        margin=dict(l=15, r=15, t=65, b=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER
    )
    fig.update_yaxes(
        gridcolor="#EDF1F6",
        zeroline=False
    )
    return fig


def show_chart(fig, height=400):
    fig = chart_layout(fig, height)
    st.plotly_chart(fig, use_container_width=True)


def info_box(title, body):
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.write(body)


# ============================================================
# 3. PROJECT DATA
# All figures are from the executed Group 10 notebook.
# ============================================================

period = pd.DataFrame([
    ["2024 Validation", .223, .516, .780, .142, .021, .586, .263, .363, .794],
    ["2025 Evaluation", .236, .526, .770, .148, .014, .615, .261, .366, .787],
    ["2026 H1 Out-of-time", .319, .586, .746, .181, .013, .675, .212, .323, .717]
], columns=[
    "Period", "High-delay rate", "PR-AUC", "ROC-AUC",
    "Brier", "ECE", "Weekly top-10% precision",
    "Weekly top-10% recall", "F1", "Accuracy"
])

capacity = pd.DataFrame([
    ["5%", .706, .150, .247, .050, 2.993],
    ["10%", .615, .261, .366, .100, 2.607],
    ["15%", .555, .353, .432, .150, 2.353],
    ["20%", .513, .435, .471, .200, 2.174],
    ["30%", .452, .575, .506, .300, 1.915],
    ["40%", .406, .689, .511, .400, 1.723],
    ["53%", .359, .807, .497, .530, 1.522]
], columns=[
    "Weekly review capacity", "Precision", "Recall",
    "F1", "Flagged share", "Lift vs random"
])

category = pd.DataFrame([
    ["Street Light Condition", 32858, .758, .734, .613, 24.840],
    ["Sewer", 25519, .714, .653, .649, 2.287],
    ["Water System", 76713, .620, .691, .320, 3.684],
    ["Street Condition", 70192, .606, .645, .404, 1.921],
    ["UNSANITARY CONDITION", 117759, .487, .573, .247, 18.177],
    ["HEAT/HOT WATER", 315947, .477, .554, .204, .760],
    ["Traffic Signal Condition", 47728, .424, .573, .074, 1.989],
    ["Missed Collection", 42977, .417, .532, .278, 2.644],
    ["PLUMBING", 69556, .389, .484, .067, 18.599],
    ["WATER LEAK", 38400, .376, .536, .045, 21.379],
    ["Dirty Condition", 61040, .324, .562, .086, .991]
], columns=[
    "Complaint category", "Requests", "PR-AUC",
    "Precision", "Recall", "MAE (days)"
])

borough = pd.DataFrame([
    ["BRONX", 245971, .203, .085, .541, .227],
    ["BROOKLYN", 255587, .229, .085, .644, .239],
    ["MANHATTAN", 185101, .264, .107, .594, .241],
    ["QUEENS", 172967, .266, .133, .660, .330],
    ["STATEN ISLAND", 39063, .222, .113, .682, .349]
], columns=[
    "Borough", "Requests", "High-delay rate",
    "Flag rate", "Precision", "Recall"
])

simulation = pd.DataFrame([
    ["Random", 21246, 260618, 1.000, 0],
    ["Slow-category rule", 31400, 661084, 2.537, 8],
    ["ML risk ranking", 56362, 561359, 2.154, 0],
    ["Hybrid (Risk × Excess)", 48433, 880305, 3.378, 2],
    ["Hybrid + 20% category floor", 50509, 819367, 3.144, 0],
    ["Oracle (upper bound)", 89869, 2557772, 9.814, 0]
], columns=[
    "Policy", "High-delay cases caught",
    "Simulated excess-days removed",
    "Simulated gain vs random",
    "Categories unreviewed"
])

psi = pd.DataFrame([
    ["borough_open_backlog", .472],
    ["descriptor_recent_delay_rate_30d", .396],
    ["borough_recent_delay_rate_30d", .169],
    ["category_borough_arrivals_14d", .162],
    ["category_borough_arrivals_30d", .148],
    ["category_borough_arrivals_7d", .138]
], columns=["Feature", "PSI"])

regression = pd.DataFrame([
    ["Median baseline", 8.115, 27.603, -.065, -.031],
    ["LightGBM (L1)", 6.741, 25.014, .126, .556]
], columns=[
    "Model", "MAE (days)", "RMSE (days)",
    "R² days", "R² log days"
])

frozen = pd.DataFrame([
    ["50% target precision", 208112, .232, .503, .494],
    ["60% target precision", 98141, .109, .614, .284],
    ["80% target precision", 15825, .018, .819, .061]
], columns=[
    "2024 validation target", "2025 cases flagged",
    "2025 review share", "2025 precision", "2025 recall"
])

cohorts = pd.DataFrame([
    ["2023", 771039, .247, "Model fitting and time-ordered folds"],
    ["2024", 823237, .223, "Validation and model/policy selection"],
    ["2025", 898689, .236, "Chronological evaluation; inspected during development"],
    ["2026 H1", 568601, .319, "Later out-of-time evaluation"]
], columns=["Period", "Requests", "High-delay rate", "Use"])


# ============================================================
# 4. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <h2>🏙️ CivicPulse</h2>
        <p>Municipal Service Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.caption("PROJECT NAVIGATION")

    pages = [
        "Overview",
        "Classification",
        "Review Capacity",
        "Regression",
        "Category Analysis",
        "Borough Analysis",
        "Operational Simulation",
        "Data Drift & Monitoring",
        "Explore Data",
        "Methodology & Limitations"
    ]

    page = st.radio(
        "Select a section",
        pages,
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("**PROJECT DETAILS**")
    st.caption("Machine Learning Algorithm-I")
    st.caption("MBA (Business Analytics)")
    st.caption("Group 10 · NMIMS Mumbai")

    st.divider()

    st.caption(
        "Results dashboard based on the executed project notebook. "
        "Not connected to NYC 311 live systems."
    )


# ============================================================
# 5. MAIN HEADER
# ============================================================

st.markdown("""
<div class="hero">
    <h1>CivicPulse</h1>
    <p>
        Predicting municipal service delays and supporting
        operational prioritisation
        <br>
        Group 10 · NMIMS Mumbai
    </p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# 6. OVERVIEW
# ============================================================

if page == "Overview":

    page_header(
        "PROJECT DASHBOARD",
        "Municipal Service Intelligence",
        "A predictive decision-support framework for identifying "
        "potentially prolonged NYC 311 service requests."
    )

    section(
        "Project at a glance",
        "The key scale, performance and evaluation indicators."
    )

    metric_row([
        ("Requests · 2023–2025", "2.49M", "2,492,965 records"),
        ("2025 high-delay rate", "23.6%", "Category-specific benchmark"),
        ("2025 PR-AUC", "0.526", "Classification ranking performance"),
        ("2025 regression MAE", "6.74 days", "Average absolute prediction error")
    ])

    st.write("")

    metric_row([
        ("Retained features", "67", "Features used in the final pipeline"),
        ("Building-history lift", "+0.0144", "PR-AUC improvement in ablation"),
        ("2026 H1 PR-AUC", "0.586", "Later out-of-time evaluation"),
        ("2026 H1 MAE", "6.19 days", "Regression evaluation")
    ])

    section("What does CivicPulse do?")

    c1, c2 = st.columns(2)

    with c1:
        with st.container(border=True):
            st.markdown("### 01 · Predict")
            st.write(
                "Estimates whether a service request is likely to "
                "exceed its category-specific historical delay benchmark."
            )

    with c2:
        with st.container(border=True):
            st.markdown("### 02 · Prioritise")
            st.write(
                "Ranks requests so supervisors can focus limited "
                "review capacity on higher-risk cases."
            )

    c3, c4 = st.columns(2)

    with c3:
        with st.container(border=True):
            st.markdown("### 03 · Estimate")
            st.write(
                "Predicts the expected resolution duration using "
                "a regression model."
            )

    with c4:
        with st.container(border=True):
            st.markdown("### 04 · Monitor")
            st.write(
                "Examines differences across categories and boroughs "
                "and tracks changes in input distributions."
            )

    section("Evaluation performance")

    show_table(
        period,
        ["High-delay rate", "PR-AUC", "ROC-AUC", "Brier",
         "ECE", "Weekly top-10% precision",
         "Weekly top-10% recall", "F1", "Accuracy"]
    )

    st.info(
        "**Key interpretation:** At 10% weekly review capacity, "
        "the model captures 26.1% of high-delay cases, with "
        "61.5% precision among selected cases."
    )

    st.caption(
        "2025 was inspected during development and is not an untouched "
        "holdout. 2026 H1 is a later out-of-time evaluation covering "
        "six months."
    )


# ============================================================
# 7. CLASSIFICATION PERFORMANCE
# ============================================================

elif page == "Classification":

    page_header(
        "MODEL EVALUATION",
        "Classification Performance",
        "Evaluating how effectively the ensemble identifies "
        "requests likely to experience high delays."
    )

    metric_row([
        ("Selected classifier", "Weighted Ensemble", "Weighted Diverse Ensemble"),
        ("2025 PR-AUC", "0.526", "Primary ranking metric"),
        ("2025 ROC-AUC", "0.770", "Ranking separation"),
        ("2025 Brier score", "0.148", "Lower is better")
    ])

    section(
        "Performance across evaluation periods",
        "Compare model ranking and probability calibration over time."
    )

    st.plotly_chart(
        px.line(
            period,
            x="Period",
            y=["PR-AUC", "ROC-AUC"],
            markers=True,
            color_discrete_sequence=[TEAL, BLUE]
        ),
        use_container_width=True
    )

    show_table(
        period,
        ["High-delay rate", "PR-AUC", "ROC-AUC", "Brier",
         "ECE", "Weekly top-10% precision",
         "Weekly top-10% recall", "F1", "Accuracy"]
    )

    section("Classification at a fixed probability threshold")

    st.write(
        "The following results use a fixed predicted-probability "
        "threshold of 0.50 on the 2025 evaluation cohort. "
        "This is different from selecting a fixed weekly review capacity."
    )

    metric_row([
        ("Accuracy", "79.0%", "Overall correct predictions"),
        ("Balanced accuracy", "60.8%", "Average class recall"),
        ("Precision", "62.8%", "Correctness of high-delay flags"),
        ("Recall", "26.4%", "High-delay cases identified"),
        ("F1-score", "37.2%", "Precision-recall balance")
    ])

    cm = pd.DataFrame(
        [[653514, 33166], [155966, 56043]],
        index=["Actual standard", "Actual high-delay"],
        columns=["Predicted standard", "Predicted high-delay"]
    )

    st.markdown("**Confusion matrix · Number of requests**")
    show_table(cm.reset_index().rename(columns={"index": "Actual class"}))

    st.warning(
        "At the 0.50 threshold, recall is only 26.4%. "
        "Approximately 73.6% of actual high-delay cases are missed. "
        "Accuracy alone is therefore insufficient for judging this model."
    )

    info_box(
        "Metric interpretation",
        "PR-AUC evaluates the ranking of the minority high-delay class. "
        "ROC-AUC measures ranking separation across thresholds. "
        "Brier score and ECE evaluate probability calibration; "
        "lower values indicate better calibration."
    )


# ============================================================
# 8. REVIEW CAPACITY
# ============================================================

elif page == "Review Capacity":

    page_header(
        "OPERATIONAL PRIORITISATION",
        "Weekly Review Capacity",
        "How much high-delay risk can supervisors capture "
        "when only a limited share of requests can be reviewed?"
    )

    metric_row([
        ("Primary review capacity", "10%", "Share of weekly requests selected"),
        ("Precision", "61.5%", "Share of reviewed cases that were high-delay"),
        ("Recall", "26.1%", "Share of all high-delay cases captured"),
        ("Lift vs random", "2.61×", "Relative to random selection")
    ])

    section(
        "Capacity versus model performance",
        "Increasing review capacity improves recall but reduces precision."
    )

    chart = px.line(
        capacity,
        x="Weekly review capacity",
        y=["Precision", "Recall"],
        markers=True,
        color_discrete_sequence=[TEAL, GOLD]
    )

    show_chart(chart)

    show_table(
        capacity,
        ["Precision", "Recall", "F1", "Flagged share"]
    )

    st.info(
        "**At 10% capacity:** 61.5% of selected requests were "
        "high-delay cases, and 26.1% of all high-delay cases "
        "were captured."
    )

    section("Frozen precision-target thresholds")

    st.write(
        "These thresholds were selected using 2024 validation data "
        "and then applied to 2025."
    )

    show_table(
        frozen,
        ["2025 review share", "2025 precision", "2025 recall"]
    )

    st.warning(
        "The 80% precision target achieved 81.9% precision in 2025, "
        "but captured only 6.1% of high-delay cases. High precision "
        "does not necessarily mean broad coverage."
    )


# ============================================================
# 9. REGRESSION
# ============================================================

elif page == "Regression":

    page_header(
        "PREDICTIVE MODELLING",
        "Resolution Duration Prediction",
        "Estimating how long a completed municipal service request "
        "may take to resolve."
    )

    metric_row([
        ("Selected regressor", "LightGBM", "L1 loss"),
        ("2025 MAE", "6.741 days", "Average absolute error"),
        ("2025 RMSE", "25.014 days", "Penalises large errors more heavily"),
        ("Interval coverage", "80.2%", "Observed 2025 coverage")
    ])

    section(
        "Model comparison",
        "Comparison of the median baseline and the selected LightGBM model."
    )

    show_table(regression)

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Median baseline",
        x=["MAE", "RMSE"],
        y=[8.115, 27.603],
        marker_color=BLUE
    ))

    fig.add_trace(go.Bar(
        name="LightGBM (L1)",
        x=["MAE", "RMSE"],
        y=[6.741, 25.014],
        marker_color=TEAL
    ))

    fig.update_layout(
        barmode="group",
        yaxis_title="Error in days"
    )

    show_chart(fig)

    section("Understanding the results")

    metric_row([
        ("Median absolute error", "0.900 days", "Median absolute prediction error"),
        ("2025 R² · days", "0.126", "Variance explained on day scale"),
        ("2025 R² · log days", "0.556", "Variance explained on log scale"),
        ("2026 H1 MAE", "6.19 days", "Compared with 7.59-day baseline")
    ])

    info_box(
        "Prediction interval interpretation",
        "The estimated 80% prediction interval contained the actual "
        "closure duration for 80.2% of evaluated 2025 closed complaints. "
        "This is observed coverage across evaluation cases, not an "
        "80% guarantee for an individual complaint."
    )

    st.warning(
        "Regression uses completed requests. Unresolved requests are "
        "not represented in the closure-duration evaluation, which "
        "can create survivorship bias."
    )


# ============================================================
# 10. CATEGORY ANALYSIS
# ============================================================

elif page == "Category Analysis":

    page_header(
        "SEGMENT PERFORMANCE",
        "Complaint Category Analysis",
        "Model performance differs across service categories. "
        "A single citywide ranking policy may not work equally well everywhere."
    )

    metric_row([
        ("Categories evaluated", "11", "Selected high-volume categories"),
        ("Highest recall", "64.9%", "Sewer"),
        ("Lowest recall", "4.5%", "Water leak"),
        ("Largest request category", "315,947", "HEAT/HOT WATER")
    ])

    section(
        "Recall by complaint category",
        "Recall indicates the proportion of actual high-delay cases "
        "identified by the model."
    )

    sorted_cat = category.sort_values("Recall", ascending=True)

    fig = px.bar(
        sorted_cat,
        x="Recall",
        y="Complaint category",
        orientation="h",
        text=sorted_cat["Recall"].map(lambda x: f"{x:.1%}"),
        color="Recall",
        color_continuous_scale=["#D9E9EF", TEAL]
    )

    fig.update_layout(
        xaxis_tickformat=".0%",
        coloraxis_showscale=False
    )

    show_chart(fig, height=520)

    section("Detailed category performance")

    show_table(
        category,
        ["PR-AUC", "Precision", "Recall"]
    )

    st.warning(
        "Recall ranges from 64.9% for sewer complaints to 4.5% "
        "for water-leak complaints. Category-level misses should "
        "be investigated before adopting a single citywide allocation rule."
    )


# ============================================================
# 11. BOROUGH ANALYSIS
# ============================================================

elif page == "Borough Analysis":

    page_header(
        "GEOGRAPHICAL ANALYSIS",
        "Borough-Level Performance",
        "Examining how high-delay prevalence, model flags and "
        "recall differ across NYC boroughs."
    )

    metric_row([
        ("Boroughs analysed", "5", "NYC boroughs"),
        ("Highest recall", "34.9%", "Staten Island"),
        ("Lowest recall", "22.7%", "Bronx"),
        ("Highest high-delay rate", "26.6%", "Queens")
    ])

    section(
        "High-delay rate versus model flag rate",
        "These metrics describe different quantities: observed "
        "high-delay prevalence and the share of requests flagged."
    )

    fig = px.bar(
        borough,
        x="Borough",
        y=["High-delay rate", "Flag rate"],
        barmode="group",
        color_discrete_sequence=[NAVY, TEAL]
    )

    fig.update_layout(yaxis_tickformat=".0%")
    show_chart(fig)

    section("Borough performance table")

    show_table(
        borough,
        ["High-delay rate", "Flag rate", "Precision", "Recall"]
    )

    section("Equal borough flag-rate alternative")

    st.write(
        "An alternative allocation policy applies equal borough "
        "flag rates rather than allowing different rates by borough."
    )

    comparison = pd.DataFrame([
        ["Bronx", .227, .252],
        ["Brooklyn", .239, .272],
        ["Manhattan", .241, .215],
        ["Queens", .330, .264],
        ["Staten Island", .349, .297]
    ], columns=[
        "Borough", "Standard queue recall", "Equal-rate recall"
    ])

    show_table(
        comparison,
        ["Standard queue recall", "Equal-rate recall"]
    )

    st.info(
        "Under equal borough flag rates, citywide high-delay cases "
        "captured fell from 55,285 to 53,692, a 2.9% decrease. "
        "Equal review access and maximising total cases detected "
        "are different policy objectives."
    )

    st.caption(
        "These comparisons do not establish discrimination or "
        "unequal service quality."
    )


# ============================================================
# 12. OPERATIONAL SIMULATION
# ============================================================

elif page == "Operational Simulation":

    page_header(
        "DECISION SUPPORT",
        "Operational Policy Simulation",
        "Comparing alternative review policies under a simulated "
        "10% review capacity using pooled 2025 cases."
    )

    section(
        "Policy comparison",
        "The simulation compares the number of high-delay cases caught "
        "and the hypothetical excess-delay reduction."
    )

    show_table(simulation)

    practical = simulation[
        simulation["Policy"] != "Oracle (upper bound)"
    ]

    fig = px.bar(
        practical.sort_values(
            "Simulated excess-days removed",
            ascending=True
        ),
        x="Simulated excess-days removed",
        y="Policy",
        orientation="h",
        text="Simulated excess-days removed",
        color="Policy",
        color_discrete_sequence=CHART_COLORS
    )

    fig.update_layout(showlegend=False)

    show_chart(fig, height=440)

    section("What does each policy optimise?")

    policy_cols = st.columns(3)

    with policy_cols[0]:
        with st.container(border=True):
            st.markdown("### ML risk ranking")
            st.write(
                "Catches the most high-delay cases among the practical "
                "policies in this simulation."
            )

    with policy_cols[1]:
        with st.container(border=True):
            st.markdown("### Hybrid policy")
            st.write(
                "Combines risk and excess-delay estimates to prioritise "
                "potentially larger delay reductions."
            )

    with policy_cols[2]:
        with st.container(border=True):
            st.markdown("### Category floor")
            st.write(
                "Adds a minimum category coverage constraint so "
                "all categories receive review allocation."
            )

    st.warning(
        "The simulation assumes that reviewing a selected case removes "
        "30% of its excess delay. These are hypothetical modelled outcomes, "
        "not observed days saved. A prospective controlled pilot is "
        "required to measure actual impact."
    )

    st.caption(
        "The oracle is an upper-bound benchmark, not a deployable policy."
    )


# ============================================================
# 13. DATA DRIFT AND MONITORING
# ============================================================

elif page == "Data Drift & Monitoring":

    page_header(
        "MODEL GOVERNANCE",
        "Data Drift & Monitoring",
        "Monitoring changes in the input distributions and "
        "identifying features that may require investigation."
    )

    metric_row([
        ("Features with PSI > 0.25", "2", "Investigation trigger"),
        ("Risk-score PSI", "0.007", "Overall score distribution"),
        ("Largest PSI", "0.472", "Borough open backlog"),
        ("Second-largest PSI", "0.396", "Recent descriptor delay rate")
    ])

    section(
        "Features with the highest population stability index",
        "PSI measures distributional differences between two periods."
    )

    fig = px.bar(
        psi.sort_values("PSI"),
        x="PSI",
        y="Feature",
        orientation="h",
        text="PSI",
        color="PSI",
        color_continuous_scale=["#D9E9EF", TEAL]
    )

    fig.add_vline(
        x=.25,
        line_dash="dash",
        line_color=RED,
        annotation_text="0.25 investigation threshold"
    )

    fig.update_layout(coloraxis_showscale=False)

    show_chart(fig, height=430)

    show_table(psi)

    st.warning(
        "PSI above 0.25 is an investigation trigger, not an automatic "
        "instruction to retrain the model. A stable risk-score PSI "
        "does not imply that every input feature remained stable."
    )

    section("Recommended monitoring workflow")

    monitoring = [
        ("01", "Input quality", "Check missingness, availability and data consistency."),
        ("02", "Queue behaviour", "Monitor incoming volumes and backlog sizes."),
        ("03", "Model performance", "Compare precision and recall as labels become available."),
        ("04", "Distribution drift", "Investigate PSI above 0.25 and base-rate changes."),
        ("05", "Segment performance", "Review missed cases by category and borough."),
        ("06", "Model governance", "Revalidate before approving model updates.")
    ]

    for number, heading, description in monitoring:
        with st.container(border=True):
            c1, c2 = st.columns([1, 9])
            c1.markdown(f"### {number}")
            c2.markdown(f"**{heading}**")
            c2.write(description)


# ============================================================
# 14. EXPLORE DATA
# ============================================================

elif page == "Explore Data":

    page_header(
        "DATA EXPLORATION",
        "Explore an Uploaded Dataset",
        "Upload a smaller CSV extract to inspect records, "
        "columns and basic data quality."
    )

    st.info(
        "The original NYC 311 dataset is approximately 11.8 GB. "
        "Do not upload the full dataset through Streamlit Community Cloud. "
        "Use a smaller extract or sample instead."
    )

    uploaded_file = st.file_uploader(
        "Upload a CSV extract",
        type=["csv"],
        help="Recommended upload size: below 200 MB."
    )

    if uploaded_file:

        try:
            df = pd.read_csv(
                uploaded_file,
                low_memory=False
            )

            st.success(
                f"Successfully loaded {len(df):,} rows "
                f"and {len(df.columns):,} columns."
            )

            metric_row([
                ("Rows", f"{len(df):,}", "Number of records"),
                ("Columns", f"{len(df.columns):,}", "Number of variables"),
                ("Missing values", f"{df.isna().sum().sum():,}", "Total missing cells"),
                ("Duplicate rows", f"{df.duplicated().sum():,}", "Exact duplicate records")
            ])

            section("Dataset preview")

            st.dataframe(
                df.head(1000),
                use_container_width=True,
                hide_index=True
            )

            section("Column information")

            profile = pd.DataFrame({
                "Column": df.columns,
                "Data type": df.dtypes.astype(str).values,
                "Missing values": df.isna().sum().values,
                "Missing (%)": (
                    df.isna().mean().values * 100
                ).round(2)
            })

            st.dataframe(
                profile,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download preview as CSV",
                data=df.head(1000).to_csv(index=False).encode("utf-8"),
                file_name="civicpulse_preview.csv",
                mime="text/csv"
            )

        except Exception as error:
            st.error(f"Unable to read this CSV: {error}")


# ============================================================
# 15. METHODOLOGY AND LIMITATIONS
# ============================================================

elif page == "Methodology & Limitations":

    page_header(
        "PROJECT DOCUMENTATION",
        "Methodology & Limitations",
        "Definitions, evaluation design, data sources and "
        "responsible-use considerations."
    )

    section("How is high delay defined?")

    info_box(
        "Project target definition",
        "A request is labelled high delay when its observed resolution "
        "duration exceeds the greater of one day and the 75th percentile "
        "of resolved 2023 durations for its complaint category. "
        "This is an analytical benchmark created for this project, "
        "not an official NYC service-level agreement."
    )

    section("Chronological evaluation design")

    show_table(
        cohorts,
        ["High-delay rate"]
    )

    section("Data source")

    st.markdown("""
    **Source:** NYC Open Data — 311 Service Requests from 2020 to Present.

    **Dataset ID:** `erm2-nwe9`

    **Unit of analysis:** One municipal service request.

    **Modelling tasks:**
    - Classification: predict whether a request will exceed its category-specific delay benchmark.
    - Regression: estimate resolution duration in days.
    """)

    section("Key modelling choices")

    choices = [
        ("Classification", "Weighted Diverse Ensemble"),
        ("Regression", "LightGBM using L1 loss"),
        ("Feature engineering", "67 retained intake features"),
        ("Categorical encoding", "One-hot encoding with minimum frequency of 50"),
        ("Evaluation design", "Chronological cohorts"),
        ("Primary operational evaluation", "Weekly top-10% review capacity")
    ]

    show_table(
        pd.DataFrame(choices, columns=["Component", "Approach"])
    )

    section("Limitations and responsible use")

    limitations = [
        "The 2025 evaluation period was inspected during development and is not an untouched holdout.",
        "The 2026 H1 evaluation covers only six months and should not be treated as proof of permanent generalisation.",
        "Regression is evaluated on completed cases. Unresolved requests can be underrepresented, creating survivorship bias.",
        "Historical snapshots may contain information that was not available at the original prediction time.",
        "The operational simulation assumes a 30% reduction in excess delay for reviewed cases. This has not been established in real operations.",
        "The model is decision support, not an autonomous routing or escalation system.",
        "A prospective controlled pilot is needed to establish whether model-guided review actually reduces resolution delays."
    ]

    for i, item in enumerate(limitations, start=1):
        with st.container(border=True):
            st.markdown(f"**{i:02d}.** {item}")

    section("Recommended future work")

    st.markdown("""
    - Evaluate the model on a genuinely untouched future cohort.
    - Investigate survival analysis to account for unresolved requests.
    - Validate the model using prospective operational data.
    - Study category-specific and borough-specific error patterns.
    - Test the impact of alternative review allocation policies.
    - Establish monitoring and model revalidation procedures.
    """)

    st.success(
        "CivicPulse should be used as a human-supervised prioritisation "
        "tool. It should not replace emergency escalation, existing "
        "service procedures or human judgement."
    )


# ============================================================
# 16. FOOTER
# ============================================================

st.markdown("""
<div class="footer">
    <b>CivicPulse</b> · Group 10 · MBA (Business Analytics) · NMIMS Mumbai
    <br>
    Machine Learning Algorithm-I · Academic Year 2026–27
    <br>
    All displayed metrics are based on the executed project notebook.
    This dashboard is a research prototype, not a live municipal system.
</div>
""", unsafe_allow_html=True)
