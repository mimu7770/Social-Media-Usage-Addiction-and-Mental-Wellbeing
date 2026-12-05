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

# Palette: Rose #CB7087 | Pink #EDBECA | Blush #FFD6DC | Cream #FFF1E4
ROSE = "#CB7087"
PINK = "#EDBECA"
BLUSH = "#FFD6DC"
CREAM = "#FFF1E4"
DARK = "#4B3039"
MUTED = "#765D65"

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = [ROSE, "#B85F79", "#E6A9B9", "#D58B9F", "#F0C5CE"]
px.defaults.color_continuous_scale = [CREAM, BLUSH, PINK, ROSE]

st.markdown("""
<style>
:root {
    --primary-color: #CB7087;
}
.stApp, [data-testid="stAppViewContainer"] {
    background: #FFF1E4;
    color: #4B3039;
}
[data-testid="stHeader"] {
    background: rgba(255, 241, 228, 0.92);
}
[data-testid="stSidebar"] {
    background: #FFD6DC;
    border-right: 1px solid #EDBECA;
}
[data-testid="stSidebar"] * {
    color: #4B3039 !important;
}
h1, h2, h3, h4, p, label, [data-testid="stMarkdownContainer"] {
    color: #4B3039;
}
h1 {
    font-weight: 800;
}
[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 19px;
    border-radius: 16px;
    border: 1px solid #EDBECA;
    box-shadow: 0 3px 12px rgba(203, 112, 135, 0.10);
}
[data-testid="stMetricLabel"] {
    color: #765D65 !important;
}
[data-testid="stMetricValue"] {
    color: #CB7087 !important;
    font-weight: 750;
}
.stButton > button, .stDownloadButton > button {
    background: #CB7087;
    color: #FFFFFF;
    border: 1px solid #CB7087;
    border-radius: 10px;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    background: #B85F79;
    color: #FFFFFF;
    border-color: #B85F79;
}
input, textarea, [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #4B3039 !important;
    border-color: #EDBECA !important;
}
hr {
    border-color: #EDBECA;
}
[data-testid="stDataFrame"] {
    border: 1px solid #EDBECA;
    border-radius: 12px;
}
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

# The CSV is loaded automatically from the project folder.
# Add the dataset to the project once; users do not need to upload it.
DATASET_NAME = "social_media_addiction_mental_wellbeing.csv"
PROJECT_DIR = Path(__file__).resolve().parent
DATASET_CANDIDATES = [
    PROJECT_DIR / DATASET_NAME,
    PROJECT_DIR / "data" / DATASET_NAME,
    PROJECT_DIR / "datasets" / DATASET_NAME,
]

dataset_path = next((path for path in DATASET_CANDIDATES if path.is_file()), None)

@st.cache_data(show_spinner="Loading survey dataset...")
def load_dataset(csv_path, modified_time):
    return pd.read_csv(csv_path)

if dataset_path is None:
    st.error(
        f"Dataset not found: {DATASET_NAME}. "
        "Place this CSV in the same project folder as app.py (or inside a "
        "'data' or 'datasets' folder). It only needs to be added to the project "
        "once; no CSV upload is required each time the dashboard runs."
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

fig1.update_traces(textfont=dict(color=DARK), marker=dict(line=dict(color="#FFFFFF", width=2)))
fig1.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF")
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
    color_continuous_scale=[CREAM, BLUSH, PINK, ROSE],
    title="Platform Popularity and Average Usage"
)

fig2.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", xaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"), yaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"))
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

fig3.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", xaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"), yaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"))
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

fig4.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", xaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"), yaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"))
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

fig5.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", xaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"), yaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"))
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

fig6.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", xaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"), yaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"))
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
    color_continuous_scale=[ROSE, PINK, CREAM, BLUSH, ROSE],
    title="Correlation Between Survey Variables"
)

fig7.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", xaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"), yaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"))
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

fig8.update_layout(font=dict(color=DARK), title_font=dict(color=DARK), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", xaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"), yaxis=dict(title_font=dict(color=DARK), tickfont=dict(color=DARK), gridcolor="#F4E3E7"))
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
