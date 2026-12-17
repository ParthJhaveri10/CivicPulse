
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# 1. PAGE SETTINGS
# =========================================================

st.set_page_config(
    page_title="CivicPulse | City Service Intelligence",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Consistent colour palette
NAVY = "#17324F"
TEAL = "#138A8A"
BLUE = "#4B83B5"
GOLD = "#D69E36"
RED = "#C65D5D"
GREEN = "#36866B"
LIGHT_BG = "#F4F7FB"
TEXT = "#26384D"
MUTED = "#68788C"

# =========================================================
# 2. CUSTOM DESIGN
# =========================================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
    color: #26384D;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #17324F;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] hr {
    border-color: #405873;
}

/* Main banner */
.hero {
    background: linear-gradient(115deg, #17324F, #138A8A);
    border-radius: 17px;
    padding: 30px 34px;
    margin-bottom: 26px;
}

.hero h1 {
    color: white;
    font-size: 2.5rem;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #E4F2F4;
    font-size: 1rem;
    margin: 8px 0 0 0;
}

/* Page headings */
.kicker {
    color: #138A8A;
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.page-title {
    color: #17324F;
    font-size: 2rem;
    font-weight: 800;
    margin: 4px 0;
}

.page-description {
    color: #68788C;
    font-size: 0.95rem;
    margin-bottom: 24px;
}

/* KPI cards */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E2E9F1;
    border-left: 4px solid #138A8A;
    border-radius: 12px;
    padding: 15px 17px;
    min-height: 112px;
    box-shadow: 0 3px 10px rgba(23,50,79,0.04);
}

div[data-testid="stMetric"] label {
    color: #68788C !important;
    font-size: 0.82rem !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #17324F !important;
    font-size: 1.65rem !important;
    font-weight: 800 !important;
}

/* Section headings */
.section-title {
    color: #17324F;
    font-size: 1.35rem;
    font-weight: 750;
    margin-top: 25px;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #68788C;
    font-size: 0.9rem;
    margin-bottom: 14px;
}

/* Explanatory cards */
.explain {
    background: white;
    border: 1px solid #E2E9F1;
    border-radius: 12px;
    padding: 17px 19px;
    margin: 8px 0;
}

.explain h4 {
    color: #17324F;
    margin: 0 0 7px 0;
}

.explain p {
    color: #52647A;
    margin: 0;
    line-height: 1.55;
}

/* Footer */
.footer {
    border-top: 1px solid #E2E9F1;
    margin-top: 40px;
    padding-top: 15px;
    color: #8290A1;
    font-size: 0.78rem;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. REUSABLE FUNCTIONS
# =========================================================

def header(kicker, title, description):
    st.markdown(
        f"""
        <div class="kicker">{kicker}</div>
        <div class="page-title">{title}</div>
        <div class="page-description">{description}</div>
        """,
        unsafe_allow_html=True
    )


def section(title, subtitle=None):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )
    if subtitle:
        st.markdown(
            f'<div class="section-subtitle">{subtitle}</div>',
            unsafe_allow_html=True
        )


def explanation(title, body):
    st.markdown(
        f"""
        <div class="explain">
            <h4>{title}</h4>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def metric_cards(items):
    cols = st.columns(len(items))
    for col, item in zip(cols, items):
        label, value, help_text = item
        col.metric(label, value, help=help_text)


def format_percent_table(df, columns):
    result = df.copy()
    for col in columns:
        if col in result.columns:
            result[col] = result[col].map(
                lambda x: f"{x:.1%}" if pd.notna(x) else "—"
            )
    st.dataframe(result, use_container_width=True, hide_index=True)


def style_chart(fig, height=400):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", color=TEXT, size=12),
        margin=dict(l=15, r=15, t=55, b=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EAF0F5")
    return fig


def chart(fig, height=400):
    st.plotly_chart(
        style_chart(fig, height),
        use_container_width=True
    )


# =========================================================
# 4. PROJECT RESULTS
# All figures below are from the executed project notebook.
# =========================================================

evaluation = pd.DataFrame([
    ["2024 Validation", .223, .516, .780, .142, .021, .586, .263, .363, .794],
    ["2025 Evaluation", .236, .526, .770, .148, .014, .615, .261, .366, .787],
    ["2026 H1", .319, .586, .746, .181, .013, .675, .212, .323, .717]
], columns=[
    "Period", "High-delay rate", "PR-AUC", "ROC-AUC",
    "Brier", "ECE", "Top-10% precision",
    "Top-10% recall", "F1", "Accuracy"
])

capacity = pd.DataFrame([
    ["5%", .706, .150, .247, 2.993],
    ["10%", .615, .261, .366, 2.607],
    ["15%", .555, .353, .432, 2.353],
    ["20%", .513, .435, .471, 2.174],
    ["30%", .452, .575, .506, 1.915],
    ["40%", .406, .689, .511, 1.723],
    ["53%", .359, .807, .497, 1.522]
], columns=[
    "Review capacity", "Precision", "Recall", "F1", "Lift vs random"
])

categories = pd.DataFrame([
    ["Street Light Condition", 32858, .758, .734, .613],
    ["Sewer", 25519, .714, .653, .649],
    ["Water System", 76713, .620, .691, .320],
    ["Street Condition", 70192, .606, .645, .404],
    ["UNSANITARY CONDITION", 117759, .487, .573, .247],
    ["HEAT/HOT WATER", 315947, .477, .554, .204],
    ["Traffic Signal Condition", 47728, .424, .573, .074],
    ["Missed Collection", 42977, .417, .532, .278],
    ["PLUMBING", 69556, .389, .484, .067],
    ["WATER LEAK", 38400, .376, .536, .045],
    ["Dirty Condition", 61040, .324, .562, .086]
], columns=[
    "Category", "Requests", "PR-AUC", "Precision", "Recall"
])

boroughs = pd.DataFrame([
    ["Bronx", 245971, .203, .085, .541, .227],
    ["Brooklyn", 255587, .229, .085, .644, .239],
    ["Manhattan", 185101, .264, .107, .594, .241],
    ["Queens", 172967, .266, .133, .660, .330],
    ["Staten Island", 39063, .222, .113, .682, .349]
], columns=[
    "Borough", "Requests", "High-delay rate",
    "Flag rate", "Precision", "Recall"
])

regression = pd.DataFrame([
    ["Median baseline", 8.115, 27.603, -.065, -.031],
    ["LightGBM (L1)", 6.741, 25.014, .126, .556]
], columns=[
    "Model", "MAE (days)", "RMSE (days)",
    "R² (days)", "R² (log days)"
])

simulation = pd.DataFrame([
    ["Random selection", 21246, 260618, 1.000, 0],
    ["Slow-category rule", 31400, 661084, 2.537, 8],
    ["ML risk ranking", 56362, 561359, 2.154, 0],
    ["Hybrid policy", 48433, 880305, 3.378, 2],
    ["Hybrid + category floor", 50509, 819367, 3.144, 0],
    ["Oracle upper bound", 89869, 2557772, 9.814, 0]
], columns=[
    "Policy", "High-delay cases caught",
    "Simulated excess-days removed",
    "Gain vs random", "Categories unreviewed"
])

drift = pd.DataFrame([
    ["Borough open backlog", .472],
    ["Recent descriptor delay rate", .396],
    ["Borough recent delay rate", .169],
    ["Arrivals in 14 days", .162],
    ["Arrivals in 30 days", .148],
    ["Arrivals in 7 days", .138]
], columns=["Feature", "PSI"])


# =========================================================
# 5. SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("""
    <h2 style="margin-bottom:0;">🏙️ CivicPulse</h2>
    <p style="color:#B9CADB;font-size:0.83rem;">
    Municipal Service Intelligence
    </p>
    """, unsafe_allow_html=True)

    st.divider()

    st.caption("EXPLORE THE PROJECT")

    pages = [
        "City Overview",
        "Can the Model Identify Delays?",
        "Where Are the Problems?",
        "What Should Supervisors Do?",
        "Technical Details"
    ]

    selected_page = st.radio(
        "Navigation",
        pages,
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("**PROJECT INFORMATION**")
    st.caption("Machine Learning Algorithm-I")
    st.caption("MBA Business Analytics")
    st.caption("Group 10 · NMIMS Mumbai")

    st.divider()

    st.caption(
        "Research prototype using historical NYC 311 data. "
        "Not connected to live municipal systems."
    )


# =========================================================
# 6. COMMON BANNER
# =========================================================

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


# =========================================================
# PAGE 1: CITY OVERVIEW
# =========================================================

if selected_page == "City Overview":

    header(
        "01 · THE BIG PICTURE",
        "Understanding the City's Service Challenges",
        "CivicPulse analyses historical service requests to identify "
        "complaints that may take longer than expected to resolve."
    )

    metric_cards([
        ("Requests analysed", "2.49 million",
         "2023–2025 records"),
        ("High-delay rate in 2025", "23.6%",
         "Category-specific project benchmark"),
        ("Model precision at 10% capacity", "61.5%",
         "Share of selected cases that were high-delay"),
        ("Model recall at 10% capacity", "26.1%",
         "Share of all high-delay cases captured")
    ])

    section("What problem are we solving?")

    explanation(
        "The challenge",
        "Municipal authorities receive a large number of service requests. "
        "Supervisors cannot manually investigate every complaint. "
        "They need a way to decide which requests deserve attention first."
    )

    explanation(
        "Our solution",
        "CivicPulse analyses historical patterns in service requests "
        "and ranks new requests according to their estimated risk "
        "of prolonged resolution."
    )

    explanation(
        "The intended outcome",
        "Help supervisors use limited review capacity more intelligently. "
        "The model supports human decisions; it does not automatically "
        "route or escalate complaints."
    )

    section("How does CivicPulse work?")

    steps = st.columns(4)

    step_data = [
        ("01", "Collect", "Historical 311 service requests"),
        ("02", "Analyse", "Identify patterns associated with delays"),
        ("03", "Predict", "Estimate high-delay risk"),
        ("04", "Prioritise", "Rank requests for human review")
    ]

    for col, (number, title, description) in zip(steps, step_data):
        with col:
            explanation(
                f"{number} · {title}",
                description
            )

    section("What did the project analyse?")

    cohort = pd.DataFrame([
        ["2023", 771039],
        ["2024", 823237],
        ["2025", 898689]
    ], columns=["Year", "Requests"])

    chart(
        px.bar(
            cohort,
            x="Year",
            y="Requests",
            text="Requests",
            color="Year",
            color_discrete_sequence=[NAVY, BLUE, TEAL]
        )
    )

    st.caption(
        "Total 2023–2025: 2,492,965 records. "
        "The dataset also contained 20,504 requests still open "
        "at the time of the project data extract."
    )

    st.info(
        "**The central question:** If supervisors can review only "
        "a small proportion of incoming complaints, can CivicPulse "
        "help them identify the cases more likely to experience "
        "prolonged delays?"
    )


# =========================================================
# PAGE 2: MODEL PERFORMANCE
# =========================================================

elif selected_page == "Can the Model Identify Delays?":

    header(
        "02 · MODEL PERFORMANCE",
        "Can CivicPulse Identify Delayed Complaints?",
        "The model estimates which service requests are more likely "
        "to exceed their category-specific historical delay benchmark."
    )

    metric_cards([
        ("2025 PR-AUC", "0.526",
         "Measures ranking quality for high-delay cases"),
        ("2025 ROC-AUC", "0.770",
         "Measures separation between the two classes"),
        ("Precision at 10% capacity", "61.5%",
         "How many selected cases are high-delay"),
        ("Recall at 10% capacity", "26.1%",
         "How many high-delay cases are captured")
    ])

    section("First, understand precision and recall")

    left, right = st.columns(2)

    with left:
        explanation(
            "Precision · Are the selected cases actually delayed?",
            "Out of 100 complaints selected for review, approximately "
            "62 are high-delay cases. The remaining cases are selected "
            "but do not meet the project's high-delay definition."
        )

    with right:
        explanation(
            "Recall · How many delayed cases do we find?",
            "Out of 100 complaints that eventually become high-delay, "
            "approximately 26 are identified in the 10% review queue. "
            "The other 74 are missed."
        )

    st.warning(
        "The model does not catch every delayed complaint. "
        "It is a prioritisation tool, not a guarantee."
    )

    section(
        "How does model performance change over time?",
        "The 2026 H1 cohort is a later out-of-time evaluation."
    )

    plot = evaluation[[
        "Period", "PR-AUC", "ROC-AUC"
    ]].melt(
        id_vars="Period",
        var_name="Metric",
        value_name="Score"
    )

    chart(
        px.line(
            plot,
            x="Period",
            y="Score",
            color="Metric",
            markers=True,
            color_discrete_sequence=[TEAL, BLUE]
        )
    )

    format_percent_table(
        evaluation,
        [
            "High-delay rate", "PR-AUC", "ROC-AUC",
            "Brier", "ECE", "Top-10% precision",
            "Top-10% recall", "F1", "Accuracy"
        ]
    )

    explanation(
        "What should we conclude?",
        "The 2026 H1 high-delay rate increased to 31.9%. "
        "PR-AUC increased to 0.586, but ROC-AUC declined to 0.746. "
        "A higher PR-AUC should not automatically be interpreted "
        "as overall model improvement because the underlying "
        "high-delay prevalence also changed."
    )

    section("Predicting how long a complaint will take")

    st.write(
        "CivicPulse also estimates resolution duration using "
        "a regression model."
    )

    format_percent_table(
        regression,
        ["R² (days)", "R² (log days)"]
    )

    metric_cards([
        ("LightGBM average absolute error", "6.74 days",
         "2025 evaluation"),
        ("Baseline average absolute error", "8.12 days",
         "Median prediction baseline"),
        ("2026 H1 average error", "6.19 days",
         "Later evaluation cohort")
    ])

    explanation(
        "What does 6.74 days mean?",
        "The model's predicted duration differs from the actual "
        "resolution duration by an average absolute amount of "
        "approximately 6.74 days across the evaluated 2025 cases. "
        "It does not mean every prediction is wrong by exactly "
        "6.74 days."
    )


# =========================================================
# PAGE 3: CATEGORY AND BOROUGH INSIGHTS
# =========================================================

elif selected_page == "Where Are the Problems?":

    header(
        "03 · SERVICE PATTERNS",
        "Where Are the Delays and Model Blind Spots?",
        "The overall citywide result hides important differences "
        "between complaint types and boroughs."
    )

    section(
        "Which complaint categories can the model identify best?",
        "Recall tells us what percentage of actual high-delay cases "
        "the model identifies within each category."
    )

    cat_sorted = categories.sort_values("Recall")

    fig = px.bar(
        cat_sorted,
        x="Recall",
        y="Category",
        orientation="h",
        text=cat_sorted["Recall"].map(lambda x: f"{x:.1%}"),
        color="Recall",
        color_continuous_scale=["#DCE9F1", TEAL]
    )

    fig.update_layout(
        xaxis_tickformat=".0%",
        coloraxis_showscale=False
    )

    chart(fig, 520)

    st.info(
        "**Important finding:** Recall ranges from 64.9% for sewer "
        "complaints to just 4.5% for water-leak complaints. "
        "A single model does not perform equally well across all "
        "service categories."
    )

    section("Category performance details")

    format_percent_table(
        categories,
        ["PR-AUC", "Precision", "Recall"]
    )

    section(
        "Do all boroughs experience the same high-delay prevalence?",
        "High-delay rate measures the share of requests that meet "
        "the project's delay definition."
    )

    fig = px.bar(
        boroughs,
        x="Borough",
        y="High-delay rate",
        text=boroughs["High-delay rate"].map(
            lambda x: f"{x:.1%}"
        ),
        color="High-delay rate",
        color_continuous_scale=["#DCE9F1", TEAL]
    )

    fig.update_layout(
        yaxis_tickformat=".0%",
        coloraxis_showscale=False
    )

    chart(fig)

    section("Borough-level results")

    format_percent_table(
        boroughs,
        [
            "High-delay rate", "Flag rate",
            "Precision", "Recall"
        ]
    )

    explanation(
        "What should a supervisor learn?",
        "Queens and Manhattan have the highest observed high-delay "
        "rates in this evaluation. However, model recall is different "
        "across boroughs. These differences justify monitoring "
        "performance by location rather than relying only on a "
        "citywide average."
    )

    st.caption(
        "These results do not establish discrimination or unequal "
        "municipal service quality."
    )


# =========================================================
# PAGE 4: OPERATIONAL DECISIONS
# =========================================================

elif selected_page == "What Should Supervisors Do?":

    header(
        "04 · MANAGERIAL DECISIONS",
        "Turning Predictions into Operational Priorities",
        "Supervisors have limited capacity. The important decision "
        "is how to allocate that capacity."
    )

    section("What happens when review capacity changes?")

    st.write(
        "The model ranks requests from highest to lowest predicted "
        "risk. Supervisors review only the top-ranked proportion."
    )

    capacity_choice = st.select_slider(
        "Select the share of complaints supervisors can review",
        options=["5%", "10%", "15%", "20%", "30%", "40%", "53%"],
        value="10%"
    )

    selected = capacity[
        capacity["Review capacity"] == capacity_choice
    ].iloc[0]

    metric_cards([
        ("Review capacity", capacity_choice,
         "Share of requests selected"),
        ("Precision", f"{selected['Precision']:.1%}",
         "Share of selected requests that are high-delay"),
        ("Recall", f"{selected['Recall']:.1%}",
         "Share of all high-delay requests captured"),
        ("Lift vs random", f"{selected['Lift vs random']:.2f}×",
         "Compared with random selection")
    ])

    st.markdown(
        f"""
        <div class="explain">
            <h4>What does this mean?</h4>
            <p>
            With a review capacity of <b>{capacity_choice}</b>,
            the model identifies approximately
            <b>{selected['Precision']:.0%}</b> high-delay cases
            among the selected complaints and captures
            <b>{selected['Recall']:.0%}</b> of all high-delay cases.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    section(
        "The trade-off",
        "Higher review capacity generally captures more delayed cases, "
        "but selected cases become less concentrated with high-delay risk."
    )

    tradeoff = capacity.melt(
        id_vars="Review capacity",
        value_vars=["Precision", "Recall"],
        var_name="Measure",
        value_name="Value"
    )

    chart(
        px.line(
            tradeoff,
            x="Review capacity",
            y="Value",
            color="Measure",
            markers=True,
            color_discrete_sequence=[TEAL, GOLD]
        )
    )

    section("Comparing alternative operational policies")

    st.write(
        "The project also simulated different ways of selecting "
        "requests for review, assuming the same 10% review capacity."
    )

    practical = simulation[
        simulation["Policy"] != "Oracle upper bound"
    ]

    fig = px.bar(
        practical.sort_values("High-delay cases caught"),
        x="High-delay cases caught",
        y="Policy",
        orientation="h",
        text="High-delay cases caught",
        color="Policy",
        color_discrete_sequence=[
            BLUE, GOLD, TEAL, GREEN, RED
        ]
    )

    fig.update_layout(showlegend=False)
    chart(fig, 420)

    st.dataframe(
        simulation,
        use_container_width=True,
        hide_index=True
    )

    explanation(
        "The ML risk-ranking policy",
        "Caught 56,362 high-delay cases in the simulation, more than "
        "the other practical policies shown."
    )

    explanation(
        "The hybrid policy",
        "Produced the highest simulated excess-delay reduction "
        "among the practical policies, at 880,305 days."
    )

    explanation(
        "The hybrid policy with a category floor",
        "Ensured that all categories received some review coverage, "
        "although its simulated excess-delay reduction was lower."
    )

    st.error(
        "Critical limitation: The simulation assumes that reviewing "
        "a selected case removes 30% of its excess delay. These are "
        "hypothetical results, not actual days saved. A real pilot "
        "is required to establish operational impact."
    )

    st.info(
        "**Managerial recommendation:** Start with a supervised pilot. "
        "Test the 10% risk-ranking queue, monitor missed cases across "
        "categories and boroughs, and compare outcomes against "
        "existing review practices before expanding."
    )


# =========================================================
# PAGE 5: TECHNICAL DETAILS
# =========================================================

elif selected_page == "Technical Details":

    header(
        "05 · TECHNICAL APPENDIX",
        "How Was CivicPulse Built and Evaluated?",
        "Technical methodology, model choices, monitoring and "
        "limitations for readers who want to examine the underlying analysis."
    )

    section("Dataset and evaluation periods")

    cohorts = pd.DataFrame([
        ["2023", 771039, "Model training"],
        ["2024", 823237, "Validation and model selection"],
        ["2025", 898689, "Chronological evaluation; inspected during development"],
        ["2026 H1", 568601, "Later out-of-time evaluation"]
    ], columns=["Period", "Requests", "Purpose"])

    st.dataframe(
        cohorts,
        use_container_width=True,
        hide_index=True
    )

    section("Target definition")

    explanation(
        "High-delay classification",
        "A request is labelled high-delay when its resolution duration "
        "exceeds the greater of one day and the 75th percentile of "
        "resolved 2023 durations for its complaint category. "
        "This is a project-created analytical benchmark, not an "
        "official NYC service-level agreement."
    )

    section("Model architecture and feature engineering")

    technical = pd.DataFrame([
        ["Classification", "Ensemble (Weighted Diverse)"],
        ["Regression", "LightGBM using L1 loss"],
        ["Retained features", "67"],
        ["Categorical encoding", "One-hot encoding, minimum frequency 50"],
        ["Building-history ablation", "+0.0144 PR-AUC"],
        ["Regression interval coverage", "80.2% observed coverage in 2025"]
    ], columns=["Component", "Final approach"])

    st.dataframe(
        technical,
        use_container_width=True,
        hide_index=True
    )

    section("Data drift monitoring")

    metric_cards([
        ("Features with PSI above 0.25", "2",
         "Requires investigation"),
        ("Risk-score PSI", "0.007",
         "Overall risk-score distribution"),
        ("Highest feature PSI", "0.472",
         "Borough open backlog")
    ])

    chart(
        px.bar(
            drift.sort_values("PSI"),
            x="PSI",
            y="Feature",
            orientation="h",
            text="PSI",
            color="PSI",
            color_continuous_scale=["#DCE9F1", TEAL]
        )
    )

    st.caption(
        "A PSI above 0.25 is an investigation trigger, not an "
        "automatic instruction to retrain the model."
    )

    section("Important limitations")

    limitations = [
        "The 2025 evaluation cohort was inspected during development and is not an untouched holdout.",
        "The 2026 H1 cohort covers six months and does not prove permanent generalisation.",
        "Regression is evaluated on completed requests. Unresolved requests can create survivorship bias.",
        "The model predicts risk; it does not prove that intervention will reduce resolution time.",
        "The operational simulation assumes a hypothetical 30% reduction in excess delay for reviewed cases.",
        "The application is a research dashboard, not a deployed live NYC 311 prediction service."
    ]

    for i, item in enumerate(limitations, 1):
        explanation(f"Limitation {i}", item)

    section("Future scope")

    st.markdown("""
    - Evaluate on a genuinely untouched future cohort.
    - Investigate survival analysis for unresolved requests.
    - Conduct a controlled operational pilot.
    - Improve performance in weaker complaint categories.
    - Monitor category and borough-level errors.
    - Establish model revalidation and governance procedures.
    """)

    st.info(
        "The model should remain a human-supervised decision-support "
        "tool. It should not replace emergency escalation or existing "
        "municipal procedures."
    )


# =========================================================
# 7. FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    <b>CivicPulse</b> · Group 10 · NMIMS Mumbai
    <br>
    MBA Business Analytics · Machine Learning Algorithm-I
    <br>
    Historical NYC 311 analysis · Research prototype · 2026–27
</div>
""", unsafe_allow_html=True)
