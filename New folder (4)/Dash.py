import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- Page Config ----------------
st.set_page_config(page_title="Salary Dashboard", layout="wide")

# ---------------- Title ----------------
st.markdown("""
    <h1 style='text-align: center; color: #4CAF50;'>Dashboard</h1>
    <h3 style='text-align: center; color: #555;'>Salary Dashboard</h3>
""", unsafe_allow_html=True)

# ---------------- Load Data ----------------
@st.cache_data
def load_data():
    df = pd.read_csv("Salary Data.csv")
    df.dropna(inplace=True)
    return df

df = load_data()

# ---------------- Sidebar Filters ----------------
st.sidebar.header("Filter Options")

age_range = st.sidebar.slider(
    "Age Range",
    int(df['Age'].min()),
    int(df['Age'].max()),
    (int(df['Age'].min()), int(df['Age'].max()))
)

gender = st.sidebar.multiselect(
    "Gender",
    df['Gender'].unique(),
    default=df['Gender'].unique()
)

education = st.sidebar.multiselect(
    "Education Level",
    df['Education Level'].unique(),
    default=df['Education Level'].unique()
)

job_title = st.sidebar.multiselect(
    "Job Title",
    df['Job Title'].unique(),
    default=df['Job Title'].unique()
)

# ---------------- Apply Filters ----------------
filtered_df = df[
    (df['Age'].between(age_range[0], age_range[1])) &
    (df['Gender'].isin(gender)) &
    (df['Education Level'].isin(education)) &
    (df['Job Title'].isin(job_title))
]

# ---------------- Metrics ----------------
st.markdown("### 📊 Key Metrics")

m1, m2, m3, m4 = st.columns(4)

m1.metric("Total Employees", filtered_df.shape[0])
m2.metric("Average Salary", f"${filtered_df['Salary'].mean():,.0f}")
m3.metric("Minimum Salary", f"${filtered_df['Salary'].min():,.0f}")
m4.metric("Maximum Salary", f"${filtered_df['Salary'].max():,.0f}")

# ---------------- Salary Distribution ----------------
c1, c2 = st.columns(2)

with c1:
    st.markdown("### Salary Distribution")

    fig = px.histogram(
        filtered_df,
        x="Salary",
        nbins=20,
        color_discrete_sequence=["#4CAF50"]
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------- Avg Salary by Education ----------------
with c2:
    st.markdown("### Average Salary by Education Level")

    avg_salary_edu = (
        filtered_df.groupby("Education Level", as_index=False)["Salary"].mean()
    )

    fig = px.bar(
        avg_salary_edu,
        x="Education Level",
        y="Salary",
        color="Education Level"
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ---------------- Gender & Education Pie Charts ----------------
c3, c4 = st.columns(2)

with c3:
    st.markdown("### Gender Distribution")

    gender_count = filtered_df['Gender'].value_counts().reset_index()
    gender_count.columns = ["Gender", "Count"]

    fig = px.pie(gender_count, names="Gender", values="Count", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

with c4:
    st.markdown("### Education Level Distribution")

    edu_count = filtered_df['Education Level'].value_counts().reset_index()
    edu_count.columns = ["Education Level", "Count"]

    fig = px.pie(edu_count, names="Education Level", values="Count", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

# ---------------- Categorical Comparisons ----------------
c5, c6 = st.columns(2)

with c5:
    st.markdown("### Gender vs Education Level")

    fig = px.histogram(
        filtered_df,
        x="Education Level",
        color="Gender",
        barmode="group"
    )
    st.plotly_chart(fig, use_container_width=True)

with c6:
    st.markdown("### Gender vs Job Title (Top 10)")

    top_jobs = filtered_df['Job Title'].value_counts().head(10).index
    jobs_df = filtered_df[filtered_df['Job Title'].isin(top_jobs)]

    fig = px.histogram(
        jobs_df,
        y="Job Title",
        color="Gender"
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------- Salary vs Experience ----------------
st.markdown("### 💰 Salary vs Years of Experience")

# Try trendline (if statsmodels exists)
try:
    fig = px.scatter(
        filtered_df,
        x="Years of Experience",
        y="Salary",
        color="Education Level",
        size="Salary",
        hover_data=["Job Title", "Gender", "Age"],
        trendline="ols"
    )
except:
    fig = px.scatter(
        filtered_df,
        x="Years of Experience",
        y="Salary",
        color="Education Level",
        size="Salary",
        hover_data=["Job Title", "Gender", "Age"]
    )

st.plotly_chart(fig, use_container_width=True)

# ---------------- Data Table ----------------
st.markdown("### Filtered Employee Data")
st.dataframe(filtered_df.reset_index(drop=True))
