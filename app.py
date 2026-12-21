
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="Healthcare Insurance Dashboard",
    layout="wide"
)

st.title("Healthcare Insurance Charges Dashboard")

SMOKER_PALETTE = {
    "yes": "#1f77b4",  # Blue
    "no": "#ff7f0e"    # Orange
}

# Dataset overview and analytical purpose
st.markdown("""
### About the dataset
This dashboard uses a cleaned healthcare insurance dataset containing individual
records and information about age, sex, body mass index (BMI), number of children,
smoking status, geographical region and medical insurance charges. The cleaned
dataset contains 1,337 records after one exact duplicate was removed. An additional
**age band** category is used to support comparisons between age groups.

### Analytical purpose
The purpose of this dashboard is to explore how insurance charges vary across
different customer characteristics. It focuses on comparing charges by smoking
status and region, and examining the relationships between charges, age and BMI.
The interactive filters allow users to investigate particular age bands, smoking
groups and regions. The results are descriptive and show associations; they do not
establish that any characteristic causes higher insurance charges.
""")


# Load cleaned data
#df = pd.read_csv("insurance_cleaned.csv")
DATA_PATH = r"C:\Users\Mchow\Documents\health-insurance\insurance_cleaned.csv"

df = pd.read_csv(DATA_PATH)

# Ensure the dataset contains an age_band column for filtering.
# This uses the same age categories if age_band is not already available.
if "age_band" not in df.columns:
    df["age_band"] = pd.cut(
        df["age"],
        bins=[17, 25, 35, 45, 55, 65, float("inf")],
        labels=["18-25", "26-35", "36-45", "46-55", "56-65", "66+"],
        include_lowest=True
    )

# Sidebar filters
st.sidebar.header("Filters- Choose your option below")

smoker_options = ["All"] + sorted(df["smoker"].unique().tolist())

selected_smoker = st.sidebar.selectbox(
    "Smoking status",
    smoker_options
)

region_options = ["All"] + sorted(df["region"].unique().tolist())

selected_region = st.sidebar.selectbox(
    "Region",
    region_options
)

age_band_options = ["All"] + sorted(
    df["age_band"].dropna().astype(str).unique().tolist()
)

selected_age_band = st.sidebar.selectbox(
    "Age band",
    age_band_options
)

# Filter data
filtered_df = df.copy()

if selected_smoker != "All":
    filtered_df = filtered_df[
        filtered_df["smoker"] == selected_smoker
    ]

if selected_region != "All":
    filtered_df = filtered_df[
        filtered_df["region"] == selected_region
    ]

if selected_age_band != "All":
    filtered_df = filtered_df[
        filtered_df["age_band"].astype(str) == selected_age_band
    ]

# Summary metrics
st.subheader("Statistic summary")
col1, col2, col3 = st.columns(3)

col1.metric(
    "Number of records",
    len(filtered_df)
)

col2.metric(
    "Mean charges",
    f"${filtered_df['charges'].mean():,.2f}"
)

col3.metric(
    "Median charges",
    f"${filtered_df['charges'].median():,.2f}"
)

# Smoking status chart
st.subheader("Insurance Charges by Smoking Status")

fig, ax = plt.subplots(figsize=(8, 4))

sns.boxplot(
    data=filtered_df,
    x="smoker",
    y="charges",
    palette=SMOKER_PALETTE,
    ax=ax
)

ax.set_xlabel("Smoking Status")
ax.set_ylabel("Insurance Charges")
ax.set_title("Charges by Smoking Status")

st.pyplot(fig)

st.markdown("""
**Chart explanation:**
This box plot compares the distribution of medical insurance
charges between smokers and non-smokers. The line inside
each box represents the median, while the box represents
the middle 50% of the data. The whiskers and individual
points show the wider distribution and potential outliers.

**Interpretation:**
A higher median indicates generally higher insurance
charges for that smoking group. A wider box suggests
greater variation in insurance charges.
""")

# Grouped bar chart: mean charges by region and smoking status
st.subheader("Mean Insurance Charges by Region and Smoking Status")

# Apply all dashboard filters, including smoking status.
region_smoker_df = df.copy()

if selected_smoker != "All":
    region_smoker_df = region_smoker_df[
        region_smoker_df["smoker"] == selected_smoker
    ]

if selected_region != "All":
    region_smoker_df = region_smoker_df[
        region_smoker_df["region"] == selected_region
    ]

if selected_age_band != "All":
    region_smoker_df = region_smoker_df[
        region_smoker_df["age_band"].astype(str) == selected_age_band
    ]
region_smoker_summary = (
    region_smoker_df.groupby(["region", "smoker"])["charges"]
    .mean()
    .reset_index()
)

fig2, ax2 = plt.subplots(figsize=(8, 4))

sns.barplot(
    data=region_smoker_summary,
    x="region",
    y="charges",
    hue="smoker",
    palette=SMOKER_PALETTE,
    ax=ax2
)

ax2.set_xlabel("Region")
ax2.set_ylabel("Mean Insurance Charges ($)")
ax2.set_title("Mean Insurance Charges by Region and Smoking Status")
ax2.legend(title="Smoking Status")

st.pyplot(fig2)

# Region chart
#st.subheader("Mean Charges by Region")

#region_summary = (
#    filtered_df.groupby("region")["charges"]
#    .mean()
#    .reset_index()
#)

#fig2, ax2 = plt.subplots(figsize=(8, 4))

#sns.barplot(
#    data=region_summary,
#    x="region",
#    y="charges",
#    ax=ax2
#)

#ax2.set_xlabel("Region")
#ax2.set_ylabel("Mean Charges")
#ax2.set_title("Average Charges by Region")

#st.pyplot(fig2)

st.markdown("""
**Chart explanation:**
This bar chart compares the average medical insurance
charges across different geographical regions. Each bar
represents the mean insurance charge for a region.

**Interpretation:**
Taller bars indicate higher average insurance charges,
while shorter bars indicate lower average charges.
This helps identify differences in insurance costs
across geographical regions.
""")

# Age relationship
st.subheader("Age vs Insurance Charges")

fig3, ax3 = plt.subplots(figsize=(8, 4))

sns.scatterplot(
    data=filtered_df,
    x="age",
    y="charges",
    hue="smoker",
    palette=SMOKER_PALETTE,
    ax=ax3
)

ax3.set_xlabel("Age")
ax3.set_ylabel("Insurance Charges")

st.pyplot(fig3)

st.markdown("""
**Chart explanation:**
This scatter plot shows the relationship between age
and medical insurance charges. Each point represents
one individual, with colours distinguishing smokers
from non-smokers.

**Interpretation:**
An upward pattern suggests that insurance charges
generally increase with age. Differences between
coloured groups highlight variations associated
with smoking status.
""")

# BMI relationship
st.subheader("BMI vs Insurance Charges")

fig4, ax4 = plt.subplots(figsize=(8, 4))

sns.scatterplot(
    data=filtered_df,
    x="bmi",
    y="charges",
    hue="smoker",
    palette=SMOKER_PALETTE,
    ax=ax4
)

ax4.set_xlabel("BMI")
ax4.set_ylabel("Insurance Charges")

st.pyplot(fig4)

st.markdown("""
**Chart explanation:**
This scatter plot examines the relationship between
Body Mass Index (BMI) and medical insurance charges.
Each point represents one individual, with colours
distinguishing smokers from non-smokers.

**Interpretation:**
Look for patterns indicating whether charges increase
with BMI. Differences between smoking groups may
highlight variations in insurance charges.
""")

# View filtered data
st.subheader("Filtered Dataset")

st.dataframe(filtered_df)
st.subheader("Thanks for using the Dashboard")
st.markdown("""**Created by Mohammad Chowdhury**""")