
import os
import io
from pathlib import Path
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

st.set_page_config(
    page_title="DataLens AI",
    page_icon="🔎",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {background-color:#f5f7fb;}
.block-container {padding-top:1.5rem;}
.hero {
    background:linear-gradient(115deg,#14213d,#315b87);
    padding:30px;border-radius:16px;color:white;
    margin-bottom:20px;
}
.hero h1 {color:white;}
.hero p {color:#e1eaf5;}
div[data-testid="stMetric"] {
    background:white;padding:15px;border-radius:12px;
    border:1px solid #e4e9f2;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🔎 DataLens AI</h1>
<p>Your intelligent data analysis and insight assistant.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- FILE HANDLING ----------------

@st.cache_data(show_spinner=False)
def load_file(file_bytes, filename):
    buffer = io.BytesIO(file_bytes)
    extension = filename.lower().split(".")[-1]

    if extension == "csv":
        try:
            return pd.read_csv(buffer)
        except UnicodeDecodeError:
            buffer.seek(0)
            return pd.read_csv(buffer, encoding="latin-1")

    if extension in ["xlsx", "xls"]:
        return pd.read_excel(buffer)

    raise ValueError("Unsupported file format.")


def prepare_data(data):
    data = data.copy()
    data.columns = [
        str(col).strip().replace("\n", " ")
        for col in data.columns
    ]
    return data


# ---------------- DATA ANALYSIS ----------------

def calculate_quality(data):
    total_cells = data.size

    if total_cells == 0:
        return 0

    missing = int(data.isna().sum().sum())
    duplicate = int(data.duplicated().sum())

    missing_rate = missing / total_cells
    duplicate_rate = duplicate / max(len(data), 1)

    score = 100 * (1 - missing_rate) * (1 - duplicate_rate)
    return round(score, 1)


def dataset_summary(data):
    numeric = data.select_dtypes(include="number")
    categorical = data.select_dtypes(
        include=["object", "category", "bool"]
    )

    result = {
        "rows": len(data),
        "columns": len(data.columns),
        "missing_cells": int(data.isna().sum().sum()),
        "duplicate_rows": int(data.duplicated().sum()),
        "quality_score": calculate_quality(data),
        "numeric_columns": list(numeric.columns),
        "categorical_columns": list(categorical.columns),
        "missing_by_column": {
            str(c): int(data[c].isna().sum())
            for c in data.columns
            if data[c].isna().any()
        }
    }

    if not numeric.empty:
        result["numeric_statistics"] = (
            numeric.describe().round(2).to_dict()
        )

        result["correlations"] = (
            numeric.corr().round(2).to_dict()
        )

    return result


def automatic_insights(data):
    insights = []

    for column in data.select_dtypes(include="number").columns:
        series = data[column].dropna()

        if series.empty:
            continue

        insights.append(
            f"{column}: average {series.mean():.2f}, "
            f"minimum {series.min():.2f}, "
            f"maximum {series.max():.2f}."
        )

    for column in data.select_dtypes(
        include=["object", "category"]
    ).columns:
        counts = data[column].value_counts()

        if not counts.empty:
            insights.append(
                f"{column}: most frequent category is "
                f"{counts.index[0]} ({counts.iloc[0]} records)."
            )

    if not insights:
        insights.append("No suitable numeric or categorical patterns detected.")

    return insights


def chart_recommendations(data):
    numeric = data.select_dtypes(include="number").columns.tolist()
    categorical = data.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    suggestions = []

    if numeric:
        suggestions.append(
            ("Histogram", numeric[0],
             "Understand the distribution of a numerical column.")
        )

    if categorical:
        suggestions.append(
            ("Bar chart", categorical[0],
             "Compare the frequency of different categories.")
        )

    if len(numeric) >= 2:
        suggestions.append(
            ("Scatter plot", f"{numeric[0]} vs {numeric[1]}",
             "Explore relationships between two numerical columns.")
        )

    if len(numeric) >= 1 and categorical:
        suggestions.append(
            ("Grouped bar chart", f"{numeric[0]} by {categorical[0]}",
             "Compare numerical averages across categories.")
        )

    return suggestions


# ---------------- GEMINI AI ----------------

def ask_ai(question, data):
    if not API_KEY:
        raise RuntimeError("AI assistance is currently unavailable.")

    from google import genai

    summary = dataset_summary(data)
    insights = automatic_insights(data)

    # Send computed statistics, not an incomplete row sample.
    prompt = f"""
You are DataLens AI, a professional data analysis assistant.

The user uploaded a dataset. Pandas has already calculated the
following information using the complete dataset.

DATASET STATISTICS:
{summary}

CALCULATED FINDINGS:
{insights}

USER QUESTION:
{question}

Instructions:
1. Explain the answer in simple, natural English.
2. Use the supplied calculations and statistics.
3. Never invent numerical values.
4. If the question needs a calculation that is not provided,
   clearly explain that limitation.
5. Suggest practical next steps when relevant.
6. Use headings and bullet points where helpful.
7. Do not infer sensitive personal characteristics.
"""

    client = genai.Client(api_key=API_KEY)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or "No response was generated."


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.header("📁 Your dataset")

    uploaded = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )

    sample_option = st.checkbox(
        "Use sample dataset",
        value=uploaded is None
    )

    st.divider()

    st.subheader("📖 How to use DataLens AI")

    st.markdown("""
    1. Upload your dataset.
    2. Check the overview.
    3. Explore visualizations.
    4. Ask AI questions.
    5. Clean your data.
    6. Download your report.
    """)

    st.divider()

    st.subheader("💡 Analysis tips")

    st.info("""
    - Use clear column names.
    - Check missing values.
    - Explore different columns.
    - Verify AI-generated insights.
    """)

    st.divider()

    st.subheader("🔒 Data privacy")

    st.caption(
        "Avoid uploading confidential or sensitive information."
    )


# ---------------- LOAD DATA ----------------

try:
    if uploaded is not None:
        original_data = load_file(
            uploaded.getvalue(),
            uploaded.name
        )
        source_name = uploaded.name

    elif sample_option:
        sample_path = (
            Path(__file__).parent
            / "sample_data"
            / "student_performance.csv"
        )
        original_data = pd.read_csv(sample_path)
        source_name = "Student Performance Sample"

    else:
        st.info("Please upload a dataset to continue.")
        st.stop()

    original_data = prepare_data(original_data)

    if original_data.empty:
        st.warning("Your dataset contains no data rows.")
        st.stop()

except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()


# Keep cleaning changes in session state.
if "cleaned_data" not in st.session_state:
    st.session_state.cleaned_data = original_data.copy()

if "active_source" not in st.session_state:
    st.session_state.active_source = source_name

if st.session_state.active_source != source_name:
    st.session_state.cleaned_data = original_data.copy()
    st.session_state.active_source = source_name

data = st.session_state.cleaned_data

profile = dataset_summary(data)

numeric_columns = data.select_dtypes(
    include="number"
).columns.tolist()

categorical_columns = data.select_dtypes(
    include=["object", "category", "bool"]
).columns.tolist()

st.caption(
    f"Dataset: **{source_name}** | "
    f"{len(data):,} rows | {len(data.columns)} columns"
)


# ---------------- NAVIGATION ----------------

overview, explore, ai, cleaning, report = st.tabs([
    "📊 Overview",
    "📈 Explore Data",
    "🤖 AI Assistant",
    "🧹 Data Cleaning",
    "📄 Reports"
])


# ---------------- OVERVIEW ----------------

with overview:
    st.subheader("Dataset overview")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Rows", f"{len(data):,}")
    c2.metric("Total Columns", len(data.columns))
    c3.metric("Missing Values", profile["missing_cells"])
    c4.metric("Duplicate Rows", profile["duplicate_rows"])
    c5.metric("Data Quality", f"{profile['quality_score']}%")

    st.markdown("### Dataset preview")

    st.dataframe(
        data.head(15),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Column information")

    column_info = pd.DataFrame({
        "Column": data.columns,
        "Data Type": data.dtypes.astype(str).values,
        "Missing": data.isna().sum().values,
        "Unique Values": data.nunique().values
    })

    st.dataframe(
        column_info,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Data quality report")

    quality = pd.DataFrame({
        "Column": data.columns,
        "Missing Values": data.isna().sum().values,
        "Missing Percentage": (
            data.isna().mean().values * 100
        ).round(2)
    })

    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Automatically detected insights")

    for item in automatic_insights(data):
        st.info(item)


# ---------------- EXPLORE DATA ----------------

with explore:
    st.subheader("Interactive data exploration")

    if numeric_columns:
        selected_numeric = st.selectbox(
            "Select numerical column",
            numeric_columns
        )

        chart_type = st.selectbox(
            "Select visualization",
            ["Histogram", "Box Plot", "Line Chart"]
        )

        if chart_type == "Histogram":
            fig = px.histogram(
                data,
                x=selected_numeric,
                title=f"Distribution of {selected_numeric}"
            )

        elif chart_type == "Box Plot":
            fig = px.box(
                data,
                y=selected_numeric,
                title=f"Box Plot of {selected_numeric}"
            )

        else:
            fig = px.line(
                data,
                y=selected_numeric,
                title=f"Trend of {selected_numeric}"
            )

        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    if categorical_columns:
        st.markdown("### Category distribution")

        category = st.selectbox(
            "Select category",
            categorical_columns
        )

        counts = (
            data[category]
            .fillna("(Missing)")
            .astype(str)
            .value_counts()
            .head(15)
            .reset_index()
        )

        counts.columns = ["Category", "Count"]

        fig = px.bar(
            counts,
            x="Category",
            y="Count",
            title=f"Distribution of {category}",
            text_auto=True
        )

        st.plotly_chart(fig, use_container_width=True)

    if len(numeric_columns) >= 2:
        st.markdown("### Relationship analysis")

        x_col = st.selectbox(
            "X-axis",
            numeric_columns,
            key="scatter_x"
        )

        y_options = [
            c for c in numeric_columns if c != x_col
        ]

        if y_options:
            y_col = st.selectbox(
                "Y-axis",
                y_options,
                key="scatter_y"
            )

            fig = px.scatter(
                data,
                x=x_col,
                y=y_col,
                title=f"{x_col} vs {y_col}"
            )

            st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Suggested visualizations")

    for chart, columns, reason in chart_recommendations(data):
        st.write(f"**{chart} — {columns}**")
        st.caption(reason)

    if numeric_columns:
        st.markdown("### Numerical statistics")
        st.dataframe(
            data[numeric_columns].describe().T.round(2),
            use_container_width=True
        )


# ---------------- AI ASSISTANT ----------------

with ai:
    st.subheader("Your AI data assistant")

    st.write(
        "Ask questions about your dataset in simple English."
    )

    questions = [
        "Summarize the important findings in my dataset.",
        "Which columns have missing values?",
        "What patterns should I investigate?",
        "Suggest useful business recommendations.",
        "What visualizations would be useful for this dataset?"
    ]

    selected_question = st.selectbox(
        "Suggested questions",
        ["Choose a question"] + questions
    )

    question = st.text_area(
        "Enter your question",
        value=(
            "" if selected_question == "Choose a question"
            else selected_question
        ),
        placeholder="Ask anything about your dataset...",
        height=100
    )

    if st.button(
        "✨ Generate AI Insights",
        type="primary",
        use_container_width=True
    ):
        if not question.strip():
            st.warning("Please enter a question.")

        elif not API_KEY:
            st.warning(
                "AI assistance is currently unavailable. "
                "Please try again later."
            )

        else:
            with st.spinner("Analyzing your dataset..."):
                try:
                    answer = ask_ai(question, data)

                    st.session_state.last_question = question
                    st.session_state.last_answer = answer

                except Exception as error:
                    st.error(f"AI request failed: {error}")

    if st.session_state.get("last_answer"):
        st.markdown("### AI-generated response")
        st.markdown(st.session_state.last_answer)

        st.caption(
            "AI findings are suggestions. Verify important "
            "conclusions against your data."
        )


# ---------------- DATA CLEANING ----------------

with cleaning:
    st.subheader("Smart data cleaning")

    st.write(
        "Review suggested cleaning operations before applying them."
    )

    missing_total = int(data.isna().sum().sum())
    duplicate_total = int(data.duplicated().sum())

    st.metric("Missing cells", missing_total)
    st.metric("Duplicate rows", duplicate_total)

    remove_duplicates = st.checkbox(
        "Remove duplicate rows",
        value=False
    )

    fill_numeric = st.checkbox(
        "Fill missing numerical values with column median",
        value=False
    )

    fill_category = st.checkbox(
        "Fill missing text/category values with 'Unknown'",
        value=False
    )

    drop_empty_columns = st.checkbox(
        "Remove completely empty columns",
        value=False
    )

    if st.button("Preview cleaning changes"):
        preview = data.copy()

        if remove_duplicates:
            preview = preview.drop_duplicates()

        if fill_numeric:
            for col in preview.select_dtypes(
                include="number"
            ).columns:
                if preview[col].isna().any():
                    preview[col] = preview[col].fillna(
                        preview[col].median()
                    )

        if fill_category:
            for col in preview.select_dtypes(
                include=["object", "category", "bool"]
            ).columns:
                if preview[col].isna().any():
                    preview[col] = preview[col].fillna("Unknown")

        if drop_empty_columns:
            preview = preview.dropna(axis=1, how="all")

        st.session_state.cleaning_preview = preview

    if "cleaning_preview" in st.session_state:
        preview = st.session_state.cleaning_preview

        st.markdown("### Cleaning preview")

        st.write(
            f"Rows: {len(data)} → {len(preview)} | "
            f"Columns: {len(data.columns)} → {len(preview.columns)}"
        )

        st.dataframe(
            preview.head(15),
            use_container_width=True
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "Apply cleaning",
                type="primary",
                use_container_width=True
            ):
                st.session_state.cleaned_data = preview.copy()
                del st.session_state.cleaning_preview
                st.rerun()

        with col2:
            if st.button(
                "Cancel preview",
                use_container_width=True
            ):
                del st.session_state.cleaning_preview
                st.rerun()

    st.download_button(
        "Download current cleaned dataset",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )


# ---------------- REPORTS ----------------

with report:
    st.subheader("Download your analysis report")

    st.write(
        "Generate a report containing dataset statistics, "
        "data quality and calculated insights."
    )

    report_text = f"""
DATALENS AI - DATA ANALYSIS REPORT

Generated: {datetime.now().strftime('%d-%m-%Y %H:%M')}
Dataset: {source_name}

DATASET OVERVIEW
Rows: {len(data)}
Columns: {len(data.columns)}
Missing cells: {profile['missing_cells']}
Duplicate rows: {profile['duplicate_rows']}
Data quality score: {profile['quality_score']}%

AUTOMATIC INSIGHTS
""" + "\n".join(
        "- " + item for item in automatic_insights(data)
    )

    if st.session_state.get("last_answer"):
        report_text += (
            "\n\nAI QUESTION\n"
            + st.session_state.last_question
            + "\n\nAI RESPONSE\n"
            + st.session_state.last_answer
        )

    st.download_button(
        "⬇️ Download text report",
        data=report_text.encode("utf-8"),
        file_name="DataLens_AI_Report.txt",
        mime="text/plain",
        use_container_width=True
    )

    if st.button("📄 Generate PDF Report"):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import (
                SimpleDocTemplate,
                Paragraph,
                Spacer,
                Preformatted
            )
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch

            buffer = io.BytesIO()
            document = SimpleDocTemplate(
                buffer,
                pagesize=A4
            )

            styles = getSampleStyleSheet()
            story = [
                Paragraph(
                    "DataLens AI - Analysis Report",
                    styles["Title"]
                ),
                Spacer(1, 0.2 * inch)
            ]

            for line in report_text.splitlines():
                if line.strip():
                    story.append(
                        Paragraph(
                            line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"),
                            styles["BodyText"]
                        )
                    )
                else:
                    story.append(Spacer(1, 0.1 * inch))

            document.build(story)
            pdf_bytes = buffer.getvalue()

            st.download_button(
                "⬇️ Download PDF Report",
                data=pdf_bytes,
                file_name="DataLens_AI_Report.pdf",
                mime="application/pdf"
            )

        except Exception as error:
            st.error(f"PDF generation failed: {error}")

    st.divider()

    st.markdown("### Export dataset")

    st.download_button(
        "Download dataset as CSV",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name="DataLens_AI_Dataset.csv",
        mime="text/csv"
    )

    if st.session_state.get("last_answer"):
        st.markdown("### Latest AI analysis")
        st.markdown(st.session_state.last_answer)


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "DataLens AI | AI-Powered Data Analysis & Insight Assistant | "
    "Educational project prototype"
)

st.caption(
    "AI-generated results should be verified. "
    "Do not upload confidential or sensitive information."
)
