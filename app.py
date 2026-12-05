import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Social Media Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# -------------------------------
# CUSTOM DESIGN - COLORHUNT PALETTE
# -------------------------------
# Navy #071B2B | Teal #167D8D | Aqua #B9E4E8 | Light Grey #EEEEEE
NAVY = "#071B2B"
TEAL = "#167D8D"
AQUA = "#B9E4E8"
LIGHT_GREY = "#EEEEEE"
WHITE = "#FFFFFF"

# High-contrast chart colours for readable labels and marks.
CHART_COLORS = [TEAL, NAVY, "#286B78", "#4D929D", "#78B7BF"]
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = CHART_COLORS
px.defaults.color_continuous_scale = [LIGHT_GREY, AQUA, TEAL, NAVY]

def style_chart(fig):
    """Apply consistent readable typography and backgrounds to every chart."""
    fig.update_layout(
        font=dict(family="Arial, sans-serif", size=14, color=NAVY),
        title_font=dict(family="Arial, sans-serif", size=19, color=NAVY),
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        legend=dict(font=dict(size=13, color=NAVY),
                    bgcolor="rgba(255,255,255,0.88)"),
        margin=dict(l=35, r=25, t=70, b=45),
        hoverlabel=dict(bgcolor=NAVY, font=dict(color=WHITE, size=13))
    )
    fig.update_xaxes(title_font=dict(size=14, color=NAVY),
                     tickfont=dict(size=12, color=NAVY),
                     gridcolor=LIGHT_GREY, zerolinecolor=AQUA,
                     automargin=True)
    fig.update_yaxes(title_font=dict(size=14, color=NAVY),
                     tickfont=dict(size=12, color=NAVY),
                     gridcolor=LIGHT_GREY, zerolinecolor=AQUA,
                     automargin=True)
    return fig

st.markdown("""
<style>
:root {
    --navy: #071B2B;
    --teal: #167D8D;
    --aqua: #B9E4E8;
    --light: #EEEEEE;
    --white: #FFFFFF;
}
.stApp, [data-testid="stAppViewContainer"] {
    background: var(--light) !important;
    color: var(--navy) !important;
}
[data-testid="stHeader"] { background: var(--light) !important; }
h1, h2, h3, h4, h5, h6, p, span, label, li, summary,
[data-testid="stMarkdownContainer"],
[data-testid="stCaptionContainer"] { color: var(--navy) !important; }
h1 { font-size: 2.15rem !important; font-weight: 800 !important; }
h2, h3 { font-weight: 750 !important; }
[data-testid="stSidebar"] {
    background: var(--aqua) !important;
    border-right: 2px solid var(--teal);
}
[data-testid="stSidebar"] * { color: var(--navy) !important; }
[data-testid="stMetric"] {
    background: var(--white) !important;
    padding: 18px !important;
    border: 1px solid var(--aqua) !important;
    border-left: 5px solid var(--teal) !important;
    border-radius: 13px !important;
    box-shadow: 0 3px 12px rgba(7,27,43,.08);
}
[data-testid="stMetricLabel"] {
    color: var(--teal) !important;
    font-size: .95rem !important;
    font-weight: 700 !important;
}
[data-testid="stMetricValue"], [data-testid="stMetricDelta"] {
    color: var(--navy) !important; font-weight: 800 !important;
}
input, textarea, [data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background: var(--white) !important;
    color: var(--navy) !important;
    border: 1px solid var(--teal) !important;
}
[data-baseweb="select"] *, [data-testid="stSlider"] * { color: var(--navy) !important; }
[data-baseweb="popover"], [role="listbox"], [role="option"] {
    background: var(--white) !important; color: var(--navy) !important;
}
.stButton > button, .stDownloadButton > button {
    background: var(--teal) !important; color: var(--white) !important;
    border: 1px solid var(--teal) !important; border-radius: 9px !important;
    font-weight: 700 !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    background: var(--navy) !important; color: var(--white) !important;
    border-color: var(--navy) !important;
}
[data-testid="stDataFrame"] { border: 1px solid var(--teal); border-radius: 10px; }
[data-testid="stAlert"] * { color: var(--navy) !important; }
hr { border-color: var(--aqua) !important; }
</style>
""", unsafe_allow_html=True)

st.title("📊 Social Media Addiction & Mental Wellbeing")
st.markdown(
    "### Interactive Survey Analytics Dashboard"
)

st.markdown("---")

# -------------------------------
# AUTOMATIC DATASET LOADING
# -------------------------------
# Keep the CSV beside app.py, or inside data/ or datasets/.
# No upload widget is required; the project CSV is loaded automatically.
DATASET_NAME = "social_media_addiction_mental_wellbeing.csv"
PROJECT_DIR = Path(__file__).resolve().parent
DATASET_CANDIDATES = [
    PROJECT_DIR / DATASET_NAME,
    PROJECT_DIR / "data" / DATASET_NAME,
    PROJECT_DIR / "datasets" / DATASET_NAME,
]
# Optional: set DATASET_PATH in Streamlit Secrets if the CSV is stored elsewhere.
configured_path = st.secrets.get("DATASET_PATH", None)
if configured_path:
    DATASET_CANDIDATES.insert(0, Path(configured_path).expanduser())

dataset_path = next((p for p in DATASET_CANDIDATES if p.is_file()), None)

@st.cache_data(show_spinner="Loading survey dataset...")
def load_dataset(csv_path, modified_time):
    return pd.read_csv(csv_path)

if dataset_path is None:
    st.error(
        f"CSV file not found: {DATASET_NAME}. Add it to the same project "
        "folder as app.py, or to data/ or datasets/. For Streamlit Cloud, "
        "commit the CSV to the GitHub repository once. The app will then "
        "load it automatically on every run; no repeated upload is needed."
    )
    st.stop()

df = load_dataset(str(dataset_path), dataset_path.stat().st_mtime)
st.sidebar.success("Survey dataset loaded automatically.")

# -------------------------------
# DATA CLEANING
# -------------------------------

df.columns = df.columns.str.strip()
df = df.drop_duplicates()

numeric_cols = df.select_dtypes(include=np.number).columns
categorical_cols = df.select_dtypes(
    include=['object', 'category']
).columns

for col in numeric_cols:
    df[col] = df[col].fillna(df[col].median())

for col in categorical_cols:
    mode = df[col].mode()
    if not mode.empty:
        df[col] = df[col].fillna(mode.iloc[0])

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------

st.sidebar.header("🔍 Dashboard Filters")

filtered_df = df.copy()

def categorical_filter(column, label):
    global filtered_df

    if column in filtered_df.columns:
        options = sorted(
            filtered_df[column].dropna().unique().tolist(),
            key=str
        )

        selected = st.sidebar.multiselect(
            label,
            options,
            default=options
        )

        filtered_df = filtered_df[
            filtered_df[column].isin(selected)
        ]

def numerical_filter(column, label):
    global filtered_df

    if column in filtered_df.columns:
        minimum = float(filtered_df[column].min())
        maximum = float(filtered_df[column].max())

        if minimum < maximum:
            selected_range = st.sidebar.slider(
                label,
                min_value=minimum,
                max_value=maximum,
                value=(minimum, maximum)
            )

            filtered_df = filtered_df[
                filtered_df[column].between(
                    selected_range[0],
                    selected_range[1]
                )
            ]

categorical_filter("Gender", "Gender")
categorical_filter("Occupation", "Occupation")
categorical_filter("Relationship_Status", "Relationship Status")
categorical_filter("Primary_Platform", "Primary Platform")
categorical_filter("Addiction_Level", "Addiction Level")

numerical_filter("Age", "Age Range")
numerical_filter("Daily_Usage_Hours", "Daily Usage Hours")

# -------------------------------
# DATA VALIDATION
# -------------------------------

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# -------------------------------
# KPI CARDS
# -------------------------------

st.subheader("📌 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

total_users = len(filtered_df)

avg_screen_time = filtered_df[
    "Daily_Usage_Hours"
].mean()

avg_wellbeing = filtered_df[
    "Mental_Wellbeing_Score"
].mean()

avg_sleep = filtered_df[
    "Sleep_Hours"
].mean()

col1.metric("Total Respondents", f"{total_users:,}")
col2.metric("Average Screen Time", f"{avg_screen_time:.2f} hrs")
col3.metric("Average Wellbeing Score", f"{avg_wellbeing:.2f}")
col4.metric("Average Sleep", f"{avg_sleep:.2f} hrs")

st.markdown("---")

# -------------------------------
# CHART 1: ADDICTION DISTRIBUTION
# -------------------------------

st.subheader("1. Addiction Level Distribution")

addiction_data = filtered_df[
    "Addiction_Level"
].value_counts().reset_index()

addiction_data.columns = ["Addiction Level", "Users"]

fig1 = px.pie(
    addiction_data,
    names="Addiction Level",
    values="Users",
    hole=0.45,
    title="Respondents by Addiction Level"
)

fig1.update_traces(textfont=dict(color=WHITE, size=13), marker=dict(line=dict(color=WHITE, width=2)))
fig1.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig1)
st.plotly_chart(fig1, use_container_width=True)

# -------------------------------
# CHART 2: PLATFORM ANALYSIS
# -------------------------------

st.subheader("2. Social Media Platform Analysis")

platform_data = filtered_df.groupby(
    "Primary_Platform"
).agg(
    Users=("User_ID", "count"),
    Average_Usage=("Daily_Usage_Hours", "mean")
).reset_index()

fig2 = px.bar(
    platform_data,
    x="Primary_Platform",
    y="Users",
    color="Average_Usage",
    text="Users",
    color_continuous_scale=[LIGHT_GREY, AQUA, TEAL, NAVY],
    title="Platform Popularity and Average Usage"
)

fig2.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig2)
st.plotly_chart(fig2, use_container_width=True)

# -------------------------------
# CHART 3: AGE ANALYSIS
# -------------------------------

st.subheader("3. Age Group Analysis")

filtered_df["Age_Group"] = pd.cut(
    filtered_df["Age"],
    bins=[0, 18, 25, 35, 45, 60, 120],
    labels=[
        "Under 18",
        "18-25",
        "26-35",
        "36-45",
        "46-60",
        "Above 60"
    ]
)

age_data = filtered_df.groupby(
    "Age_Group", observed=False
).agg(
    Average_Usage=("Daily_Usage_Hours", "mean"),
    Users=("User_ID", "count")
).reset_index()

fig3 = px.bar(
    age_data,
    x="Age_Group",
    y="Average_Usage",
    color="Average_Usage",
    text_auto=".2f",
    title="Average Screen Time by Age Group"
)

fig3.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig3)
st.plotly_chart(fig3, use_container_width=True)

# -------------------------------
# CHART 4: SCREEN TIME VS WELLBEING
# -------------------------------

st.subheader("4. Screen Time vs Mental Wellbeing")

fig4 = px.scatter(
    filtered_df,
    x="Daily_Usage_Hours",
    y="Mental_Wellbeing_Score",
    color="Addiction_Level",
    size="Sleep_Hours",
    hover_data=["Age", "Gender", "Primary_Platform"],
    title="Screen Time and Mental Wellbeing Relationship"
)

fig4.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig4)
st.plotly_chart(fig4, use_container_width=True)

# -------------------------------
# CHART 5: SLEEP ANALYSIS
# -------------------------------

st.subheader("5. Sleep Quality Analysis")

fig5 = px.box(
    filtered_df,
    x="Addiction_Level",
    y="Sleep_Hours",
    color="Addiction_Level",
    title="Sleep Hours Across Addiction Levels"
)

fig5.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig5)
st.plotly_chart(fig5, use_container_width=True)

# -------------------------------
# CHART 6: MENTAL HEALTH ANALYSIS
# -------------------------------

st.subheader("6. Mental Health Indicators")

mental_cols = [
    "Anxiety_Score",
    "Depression_Score",
    "Loneliness_Score",
    "Self_Esteem_Score"
]

mental_data = filtered_df.groupby(
    "Addiction_Level"
)[mental_cols].mean().reset_index()

mental_melted = mental_data.melt(
    id_vars="Addiction_Level",
    var_name="Indicator",
    value_name="Average Score"
)

fig6 = px.bar(
    mental_melted,
    x="Addiction_Level",
    y="Average Score",
    color="Indicator",
    barmode="group",
    title="Mental Health Indicators by Addiction Level"
)

fig6.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig6)
st.plotly_chart(fig6, use_container_width=True)

# -------------------------------
# CHART 7: CORRELATION ANALYSIS
# -------------------------------

st.subheader("7. Correlation Analysis")

correlation_columns = [
    "Daily_Usage_Hours",
    "FOMO_Score",
    "Anxiety_Score",
    "Depression_Score",
    "Loneliness_Score",
    "Self_Esteem_Score",
    "Sleep_Quality_Score",
    "Sleep_Hours",
    "Productivity_Loss_Score",
    "Mental_Wellbeing_Score"
]

available_cols = [
    col for col in correlation_columns
    if col in filtered_df.columns
]

corr = filtered_df[available_cols].corr()

fig7 = px.imshow(
    corr,
    text_auto=".2f",
    aspect="auto",
    color_continuous_midpoint=0,
    color_continuous_scale=[NAVY, TEAL, LIGHT_GREY, AQUA, TEAL],
    title="Correlation Between Survey Variables"
)

fig7.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig7)
st.plotly_chart(fig7, use_container_width=True)

# -------------------------------
# CHART 8: PRODUCTIVITY ANALYSIS
# -------------------------------

st.subheader("8. Productivity Analysis")

fig8 = px.scatter(
    filtered_df,
    x="Daily_Usage_Hours",
    y="Productivity_Loss_Score",
    color="Addiction_Level",
    hover_data=["Occupation", "Age"],
    title="Screen Time vs Productivity Loss"
)

fig8.update_layout(
    font=dict(family="Arial, sans-serif", size=13, color=NAVY),
    title_font=dict(family="Arial, sans-serif", size=18, color=NAVY),
    paper_bgcolor=WHITE, plot_bgcolor=WHITE,
    legend=dict(font=dict(color=NAVY)),
    xaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA),
    yaxis=dict(title_font=dict(color=NAVY), tickfont=dict(color=NAVY),
               gridcolor=LIGHT_GREY, zerolinecolor=AQUA)
)
style_chart(fig8)
st.plotly_chart(fig8, use_container_width=True)

# -------------------------------
# DATA TABLE
# -------------------------------

st.markdown("---")

st.subheader("📋 Survey Dataset")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# -------------------------------
# DOWNLOAD DATA
# -------------------------------

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=csv,
    file_name="filtered_social_media_survey.csv",
    mime="text/csv"
)

st.markdown("---")

st.caption(
    "Social Media Addiction & Mental Wellbeing | "
    "Interactive Survey Analytics Project"
)

st.caption(
    "Note: Survey associations are descriptive and do not establish "
    "causation or provide clinical diagnoses."
)
