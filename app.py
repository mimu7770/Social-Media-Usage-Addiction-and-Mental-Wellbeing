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
# CUSTOM DESIGN - HIGH CONTRAST PALETTE
# -------------------------------
NAVY = "#0B1F33"
BLUE = "#0B5CAD"
GRID = "#D5DCE4"
BACKGROUND = "#F5F7FA"
WHITE = "#FFFFFF"

# Colorblind-friendly colors that are all visible on white
PALETTE = ["#0072B2", "#D55E00", "#007A5A", "#8E4585", "#8A6D00", "#333333"]
# Light-to-dark scale; the lightest shade is still visible on white
SEQUENTIAL = ["#7FB3D5", "#3182BD", "#0B5CAD", "#08306B"]
# Addiction levels: same color for the same level in every chart
LEVEL_COLORS = {
    "low": "#007A5A", "mild": "#0072B2", "moderate": "#8A6D00",
    "medium": "#8A6D00", "high": "#D55E00", "severe": "#8B1E3F",
}

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = PALETTE
px.defaults.color_continuous_scale = SEQUENTIAL

st.markdown("""
<style>
.stApp, [data-testid="stAppViewContainer"] { background: #F5F7FA; color: #0B1F33; }
[data-testid="stHeader"] { background: #F5F7FA; }
h1,h2,h3,h4,h5,h6,p,label,li,summary { color: #0B1F33 !important; }
h1,h2,h3 { font-weight: 750 !important; }
[data-testid="stSidebar"] { background: #E3EDF7; border-right: 1px solid #0B5CAD; }
[data-testid="stSidebar"] * { color: #0B1F33; }
[data-testid="stMetric"] {
    background: #FFFFFF; padding: 18px; border: 1px solid #B8C7D9;
    border-left: 6px solid #0B5CAD; border-radius: 12px;
}
[data-testid="stMetricLabel"] p { color: #0B5CAD !important; font-weight: 700; }
[data-testid="stMetricValue"] { color: #0B1F33; font-weight: 750; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div {
    background: #FFFFFF; border-color: #0B5CAD;
}
/* Selected filter tags: white text on dark blue */
[data-baseweb="tag"] { background: #0B5CAD !important; }
[data-baseweb="tag"] * { color: #FFFFFF !important; fill: #FFFFFF !important; }
/* Dropdown lists */
[data-baseweb="popover"] ul { background: #FFFFFF !important; }
[data-baseweb="popover"] li { color: #0B1F33 !important; }
.stDownloadButton button { background: #0B5CAD; border-color: #0B5CAD; }
.stDownloadButton button, .stDownloadButton button * { color: #FFFFFF !important; }
.stDownloadButton button:hover { background: #08306B; border-color: #08306B; }
[data-testid="stCaptionContainer"] p { color: #33475B !important; font-size: 0.95rem; }
</style>
""", unsafe_allow_html=True)


def show_chart(fig):
    """Apply one readable style to every chart."""
    text = dict(color=NAVY, size=14)
    fig.update_layout(
        font=dict(family="Arial, sans-serif", **text),
        title_font=dict(color=NAVY, size=18),
        paper_bgcolor=WHITE, plot_bgcolor=WHITE,
        legend=dict(font=text, title_font=text),
        hoverlabel=dict(bgcolor=WHITE, font=text),
        margin=dict(l=20, r=20, t=70, b=20),
    )
    fig.update_xaxes(title_font=text, tickfont=text, gridcolor=GRID, automargin=True)
    fig.update_yaxes(title_font=text, tickfont=text, gridcolor=GRID, automargin=True)
    fig.update_coloraxes(colorbar_tickfont=text, colorbar_title_font=text)
    # theme=None stops Streamlit from replacing these colors
    st.plotly_chart(fig, use_container_width=True, theme=None)


st.title("📊 Social Media Addiction & Mental Wellbeing")
st.markdown(
    "### Interactive Survey Analytics Dashboard"
)

st.markdown("---")

# -------------------------------
# AUTOMATIC DATASET LOADING
# -------------------------------
# Keep the CSV beside app.py, or inside data/ or datasets/.
# There is no upload widget. If the file was renamed, any CSV in these
# folders that has the required columns is used instead.
DATASET_NAME = "social_media_addiction_mental_wellbeing.csv"
PROJECT_DIR = Path(__file__).resolve().parent
SEARCH_DIRS = [PROJECT_DIR, PROJECT_DIR / "data", PROJECT_DIR / "datasets"]
REQUIRED_COLUMNS = {
    "User_ID", "Age", "Gender", "Occupation", "Primary_Platform",
    "Addiction_Level", "Daily_Usage_Hours", "Mental_Wellbeing_Score",
    "Sleep_Hours", "Anxiety_Score", "Depression_Score",
    "Loneliness_Score", "Self_Esteem_Score", "Productivity_Loss_Score",
}


def find_dataset():
    exact = [folder / DATASET_NAME for folder in SEARCH_DIRS]
    others = [p for folder in SEARCH_DIRS for p in sorted(folder.glob("*.csv"))]
    for path in exact + others:
        if not path.is_file():
            continue
        try:
            columns = set(pd.read_csv(path, nrows=0).columns.str.strip())
        except (ValueError, OSError):
            continue
        if REQUIRED_COLUMNS <= columns:
            return path
    return None


@st.cache_data(show_spinner="Loading survey dataset...")
def load_dataset(csv_path, modified_time):
    return pd.read_csv(csv_path)


dataset_path = find_dataset()

if dataset_path is None:
    st.error(
        f"No usable CSV found. Save {DATASET_NAME} once in the same folder "
        "as app.py (or in data/ or datasets/). For Streamlit Cloud, commit "
        "it to the GitHub repository. Required columns: "
        + ", ".join(sorted(REQUIRED_COLUMNS))
    )
    st.stop()

df = load_dataset(str(dataset_path), dataset_path.stat().st_mtime)
st.sidebar.success(f"Loaded automatically: {dataset_path.name}")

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

# Fixed order and color for addiction levels
level_rank = {name: i for i, name in enumerate(LEVEL_COLORS)}
levels = sorted(
    df["Addiction_Level"].dropna().unique(),
    key=lambda v: (level_rank.get(str(v).strip().lower(), 99), str(v))
)
level_colors = {
    v: LEVEL_COLORS.get(str(v).strip().lower(), PALETTE[i % len(PALETTE)])
    for i, v in enumerate(levels)
}
level_style = dict(
    color_discrete_map=level_colors,
    category_orders={"Addiction_Level": levels, "Addiction Level": levels},
)
filtered_df = filtered_df.copy()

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
    color="Addiction Level",
    title="Respondents by Addiction Level",
    **level_style
)

fig1.update_traces(
    sort=False, textinfo="label+percent", textposition="outside",
    textfont=dict(color=NAVY, size=14),
    marker=dict(line=dict(color=WHITE, width=2))
)
show_chart(fig1)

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
    color_continuous_scale=SEQUENTIAL,
    title="Platform Popularity and Average Usage"
)

fig2.update_traces(textposition="outside", cliponaxis=False)
show_chart(fig2)

# -------------------------------
# CHART 3: AGE ANALYSIS
# -------------------------------

st.subheader("3. Age Group Analysis")

filtered_df["Age_Group"] = pd.cut(
    filtered_df["Age"],
    bins=[0, 18, 26, 36, 46, 61, 121],
    right=False,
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

fig3.update_traces(textposition="outside", cliponaxis=False)
show_chart(fig3)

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
    title="Screen Time and Mental Wellbeing Relationship",
    **level_style
)

show_chart(fig4)

# -------------------------------
# CHART 5: SLEEP ANALYSIS
# -------------------------------

st.subheader("5. Sleep Quality Analysis")

fig5 = px.box(
    filtered_df,
    x="Addiction_Level",
    y="Sleep_Hours",
    color="Addiction_Level",
    title="Sleep Hours Across Addiction Levels",
    **level_style
)

show_chart(fig5)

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
    title="Mental Health Indicators by Addiction Level",
    category_orders={"Addiction_Level": levels}
)

show_chart(fig6)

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
    zmin=-1,
    zmax=1,
    color_continuous_scale="RdBu_r",
    title="Correlation Between Survey Variables"
)

fig7.update_layout(height=650)
show_chart(fig7)
st.caption("Red = positive correlation, blue = negative, white = close to zero.")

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
    title="Screen Time vs Productivity Loss",
    **level_style
)

show_chart(fig8)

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
