import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="CivicPulse | Group 10", page_icon="🏙️", layout="wide")
NAVY, TEAL, BLUE = "#123B4A", "#167D8D", "#3977A8"
st.markdown("""
<style>
.block-container{max-width:1500px;padding-top:1.2rem}
[data-testid="stSidebar"]{background:#f2f6f7}
.hero{padding:1.4rem 1.6rem;border-radius:14px;background:linear-gradient(110deg,#123B4A,#167D8D);color:white;margin-bottom:1rem}
.hero h1{color:white;margin:0}.hero p{color:#e5f1f2;margin:.3rem 0 0}
div[data-testid="stMetric"]{background:#f3f7f8;border:1px solid #e1e9eb;padding:12px;border-radius:10px}
</style>
<div class="hero"><h1>CivicPulse</h1><p>Predicting municipal service delays and supporting operational prioritisation · Group 10, NMIMS Mumbai</p></div>
""",unsafe_allow_html=True)

# Values below are copied from the fully executed Group 10 notebook outputs.
period = pd.DataFrame([
["2024 Validation",.223,.516,.780,.142,.021,.586,.263,.363,.794],
["2025 Evaluation",.236,.526,.770,.148,.014,.615,.261,.366,.787],
["2026 H1 Out-of-time",.319,.586,.746,.181,.013,.675,.212,.323,.717],
],columns=["Period","High-delay rate","PR-AUC","ROC-AUC","Brier","ECE","Weekly top-10% precision","Weekly top-10% recall","F1","Accuracy"])
capacity=pd.DataFrame([
["5%",.706,.150,.247,.050,2.993],
["10%",.615,.261,.366,.100,2.607],
["15%",.555,.353,.432,.150,2.353],
["20%",.513,.435,.471,.200,2.174],
["30%",.452,.575,.506,.300,1.915],
["40%",.406,.689,.511,.400,1.723],
["53%",.359,.807,.497,.530,1.522],
],columns=["Weekly review capacity","Precision","Recall","F1","Flagged share","Lift vs random"])
category=pd.DataFrame([
["Street Light Condition",32858,.758,.734,.613,24.840],
["Sewer",25519,.714,.653,.649,2.287],
["Water System",76713,.620,.691,.320,3.684],
["Street Condition",70192,.606,.645,.404,1.921],
["UNSANITARY CONDITION",117759,.487,.573,.247,18.177],
["HEAT/HOT WATER",315947,.477,.554,.204,.760],
["Traffic Signal Condition",47728,.424,.573,.074,1.989],
["Missed Collection",42977,.417,.532,.278,2.644],
["PLUMBING",69556,.389,.484,.067,18.599],
["WATER LEAK",38400,.376,.536,.045,21.379],
["Dirty Condition",61040,.324,.562,.086,.991],
],columns=["Complaint category","Requests","PR-AUC","Precision","Recall","MAE (days)"])
borough=pd.DataFrame([
["BRONX",245971,.203,.085,.541,.227],
["BROOKLYN",255587,.229,.085,.644,.239],
["MANHATTAN",185101,.264,.107,.594,.241],
["QUEENS",172967,.266,.133,.660,.330],
["STATEN ISLAND",39063,.222,.113,.682,.349],
],columns=["Borough","Requests","High-delay rate","Flag rate","Precision","Recall"])
simulation=pd.DataFrame([
["Random",21246.133,1.000,0],
["Slow-category rule",31400,2.537,8],
["ML risk ranking",56362,2.154,0],
["Hybrid (Risk × Excess)",48433,3.378,2],
["Hybrid + 20% category floor",50509,3.144,0],
["Oracle (upper bound)",89869,9.814,0],
],columns=["Policy","High-delay cases caught","Simulated gain vs random","Categories unreviewed"])
psi=pd.DataFrame([
["borough_open_backlog",.472],["descriptor_recent_delay_rate_30d",.396],
["borough_recent_delay_rate_30d",.169],["category_borough_arrivals_14d",.162],
["category_borough_arrivals_30d",.148],["category_borough_arrivals_7d",.138],
],columns=["Feature","PSI"])
st.sidebar.title("CivicPulse")
page=st.sidebar.radio("Navigate",["Overview","Classification performance","Review capacity","Regression performance","Category analysis","Borough analysis","Operational simulation","Data drift & monitoring","Explore uploaded data","Methodology & notes"])
st.sidebar.caption("Group 10 · MBA (Business Analytics) · NMIMS Mumbai")
st.sidebar.info("Results dashboard from the executed project notebook. Not connected to NYC 311 live systems.")

def pct(x): return f"{x:.1%}"
def table(df, cols=None):
    d=df.copy()
    if cols:
        for c in cols:
            if c in d: d[c]=d[c].map(lambda x:f"{x:.1%}")
    st.dataframe(d,use_container_width=True,hide_index=True)

if page=="Overview":
    st.subheader("Project overview")
    st.write("CivicPulse is a decision-support framework that estimates whether an NYC 311 complaint will exceed its category-specific historical delay benchmark, estimates closure duration, and helps supervisors prioritise a limited review queue.")
    a=st.columns(4)
    a[0].metric("Requests · 2023–2025","2,492,965")
    a[1].metric("2025 high-delay rate","23.6%")
    a[2].metric("2025 PR-AUC","0.526")
    a[3].metric("2025 regression MAE","6.74 days")
    b=st.columns(4)
    b[0].metric("Retained intake features","67")
    b[1].metric("Building-history lift","+0.0144 PR-AUC")
    b[2].metric("2026 H1 PR-AUC","0.586")
    b[3].metric("2026 H1 MAE","6.19 days")
    st.info("Interpretation: the model creates a selective shortlist. At 10% weekly review capacity, it captures 26.1% of high-delay cases. It does not identify every delayed complaint or prove that review reduces delays.")
    st.subheader("Evaluation periods")
    st.dataframe(period,use_container_width=True,hide_index=True)
    st.caption("2025 was examined during development and is not an untouched holdout. 2026 H1 is a later out-of-time evaluation, but covers only six months.")

elif page=="Classification performance":
    st.subheader("Classification performance")
    st.write("The classifier is the Weighted Diverse Ensemble. PR-AUC (average precision) measures how effectively high-delay cases are ranked, while ROC-AUC measures ranking separation across thresholds. Brier and ECE assess probability calibration; lower is better.")
    st.dataframe(period,use_container_width=True,hide_index=True)
    st.plotly_chart(px.line(period,x="Period",y=["PR-AUC","ROC-AUC"],markers=True,title="Ranking performance by evaluation period"),use_container_width=True)
    st.subheader("Classification at probability threshold 0.50 · 2025")
    m=st.columns(5)
    for c,(lab,val) in zip(m,[("Accuracy","79.0%"),("Balanced accuracy","60.8%"),("Precision","62.8%"),("Recall","26.4%"),("F1-score","37.2%")]): c.metric(lab,val)
    cm=pd.DataFrame([[653514,33166],[155966,56043]],index=["Actual standard","Actual high-delay"],columns=["Predicted standard","Predicted high-delay"])
    st.write("Confusion matrix · number of requests")
    st.dataframe(cm,use_container_width=True)
    st.warning("At the 0.50 threshold, recall is 26.4%: approximately 73.6% of actual high-delay cases are missed. Accuracy alone is misleading because standard-delay cases are the majority.")
    st.caption("This fixed-threshold result is different from the weekly capacity queue shown on the Review capacity page.")

elif page=="Review capacity":
    st.subheader("Weekly supervisor review capacity")
    st.write("The model ranks complaints within each week and selects the highest-risk share. Capacity is the proportion of incoming cases supervisors can review; it is not accuracy.")
    st.dataframe(capacity,use_container_width=True,hide_index=True)
    st.plotly_chart(px.line(capacity,x="Weekly review capacity",y=["Precision","Recall"],markers=True,title="Precision–recall trade-off as review capacity increases"),use_container_width=True)
    st.info("At 10% capacity, 61.5% of reviewed cases became high-delay cases, but only 26.1% of all high-delay cases were captured. At 20% capacity, recall rises to 43.5%, while precision falls to 51.3%.")
    st.subheader("Frozen high-confidence thresholds")
    frozen=pd.DataFrame([["50% target precision",208112,.232,.503,.494],["60% target precision",98141,.109,.614,.284],["80% target precision",15825,.018,.819,.061]],columns=["2024 validation target","2025 cases flagged","2025 review share","2025 precision","2025 recall"])
    st.dataframe(frozen,use_container_width=True,hide_index=True)
    st.caption("The thresholds were selected on 2024 validation data and applied to 2025. The 80% target produced 81.9% precision but only 6.1% recall.")

elif page=="Regression performance":
    st.subheader("Resolution-duration prediction")
    st.write("The selected regressor is LightGBM using L1 loss. It is trained to reduce absolute prediction error on log(1 + days). MAE is the average absolute error in days; RMSE penalises large errors more heavily.")
    reg=pd.DataFrame([["Median baseline",8.115,27.603,-.065,-.031],["LightGBM (L1)",6.741,25.014,.126,.556]],columns=["Model","MAE (days)","RMSE (days)","R² days","R² log days"])
    st.dataframe(reg,use_container_width=True,hide_index=True)
    c=st.columns(4)
    c[0].metric("2025 MAE","6.741 days")
    c[1].metric("2025 RMSE","25.014 days")
    c[2].metric("Median absolute error","0.900 days")
    c[3].metric("80% interval observed coverage","80.2%")
    st.write("The 80% prediction interval contained the actual closure duration for 80.2% of evaluated 2025 closed complaints. This is an observed coverage result across the evaluation cases, not an 80% guarantee for an individual complaint.")
    st.info("In 2026 H1, MAE was 6.19 days compared with 7.59 days for the training-median baseline.")

elif page=="Category analysis":
    st.subheader("Performance by complaint category · 2025")
    st.write("A single citywide queue performs differently across categories. Recall shows the share of actual high-delay complaints that reach the review queue.")
    st.dataframe(category,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(category.sort_values("Recall"),x="Recall",y="Complaint category",orientation="h",title="Recall by complaint category",text=category.sort_values("Recall")["Recall"].map(pct)),use_container_width=True)
    st.warning("Recall ranges from 64.9% for sewer complaints to 4.5% for water-leak complaints. Category-level misses should be reviewed before adopting one citywide allocation rule.")

elif page=="Borough analysis":
    st.subheader("Borough differences and review access · 2025")
    st.write("These comparisons describe model flags and outcomes by borough. They do not establish individual discrimination or equal service quality.")
    st.dataframe(borough,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(borough,x="Borough",y=["High-delay rate","Flag rate"],barmode="group",title="High-delay rate and model flag rate by borough"),use_container_width=True)
    st.write("Under an equal borough flag-rate alternative, Bronx recall increased from 22.7% to 25.2%, while Queens recall decreased from 33.0% to 26.4%. Citywide correct flags fell from 55,285 to 53,692 (−2.9%).")
    st.caption("Equal review access and maximising the total number of delayed cases detected are different policy objectives.")

elif page=="Operational simulation":
    st.subheader("Policy simulation · 10% of pooled 2025 cases")
    st.write("The simulation compares how many high-delay cases each policy catches and the estimated excess-delay reduction relative to random review.")
    st.dataframe(simulation,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(simulation[simulation["Policy"]!="Oracle (upper bound)"],x="Policy",y="Simulated gain vs random",title="Simulated gain relative to random review",text="Simulated gain vs random"),use_container_width=True)
    st.warning("The simulation assumes reviewing a selected case removes 30% of its excess delay. These are hypothetical results, not observed days saved.")
    st.write("Pure ML risk ranking catches the most high-delay cases among the practical policies. Hybrid + category floor is a possible pilot candidate when prolonged waits and category coverage both matter. It is not universally best for every objective.")

elif page=="Data drift & monitoring":
    st.subheader("Input data drift · 2023 to 2025")
    st.write("Population Stability Index (PSI) compares the distribution of a feature between two periods. In this project, PSI above 0.25 is treated as a signal for investigation, not an automatic retraining instruction.")
    st.dataframe(psi,use_container_width=True,hide_index=True)
    st.metric("Features with PSI > 0.25","2")
    st.metric("Risk-score PSI","0.007")
    st.write("The largest shifts were borough open backlog (0.472) and recent descriptor delay rate (0.396). A stable overall risk-score distribution does not mean every input remained stable.")
    st.subheader("Monitoring plan")
    st.markdown("- Monitor weekly input availability, missingness and queue sizes.\n- Compare precision with the concurrent high-delay rate.\n- Investigate PSI above 0.25 and base-rate shifts above five percentage points.\n- Review category- and borough-level missed cases.\n- Revalidate before approving model refreshes.")

elif page=="Explore uploaded data":
    st.subheader("Explore a manageable CSV extract")
    st.write("The original dataset is approximately 11.8 GB. Do not upload the full file through Streamlit Community Cloud. This page is for smaller extracts or samples only. The project metrics elsewhere are loaded from the executed notebook and do not require the raw dataset.")
    up=st.file_uploader("Upload a smaller CSV extract (recommended: under 200 MB)",type=["csv"])
    if up:
        try:
            df=pd.read_csv(up,low_memory=False)
            st.success(f"Loaded {len(df):,} rows and {len(df.columns)} columns.")
            st.dataframe(df.head(1000),use_container_width=True)
            st.download_button("Download preview as CSV",df.head(1000).to_csv(index=False).encode(),"civicpulse_preview.csv","text/csv")
        except Exception as e: st.error(f"Could not read CSV: {e}")

elif page=="Methodology & notes":
    st.subheader("How the project defines high delay")
    st.write("One row represents one 311 service request. A request is labelled high delay when its observed duration exceeds the greater of one day and the 75th percentile of resolved 2023 durations for its complaint category. This is a project benchmark, not an official NYC service commitment.")
    st.subheader("Chronological cohorts")
    cohorts=pd.DataFrame([["2023",771039,.247,"Model fitting and time-ordered folds"],["2024",823237,.223,"Validation and model/policy selection"],["2025",898689,.236,"Chronological evaluation; inspected during development"],["2026 H1",568601,.319,"Later out-of-time evaluation"]],columns=["Period","Requests","High-delay rate","Use"])
    st.dataframe(cohorts,use_container_width=True,hide_index=True)
    st.subheader("Data and limitations")
    st.markdown("- Source: NYC Open Data, 311 Service Requests from 2020 to Present, dataset ID `erm2-nwe9`.\n- 2023–2025 cleaned cohort: 2,492,965 records; 20,504 remained open.\n- Regression uses completed cases; unresolved cases can be underrepresented.\n- Historical snapshots may contain information unavailable at the original prediction time.\n- The model supports human review; it does not replace urgent escalation or standard service routes.\n- The operational benefit has not been established through a prospective controlled pilot.")
    st.caption("All displayed project statistics are transcribed from the fully executed Group 10 notebook. Confirm any changed notebook outputs before submission.")
