# DataLens AI — AI-Powered Data Analysis & Insight Assistant

## Live demo

Try DataLens AI: https://try-datalens-ai.streamlit.app/

To run the app locally, follow the setup instructions below; Streamlit will provide a local URL, usually `http://localhost:8501`.

## 1. Project overview

DataLens AI is a Python application that helps users explore spreadsheet data and understand it through visualizations, data-quality checks and an AI question-answering feature.

A user can upload a CSV or Excel file, inspect its structure, view charts, ask questions in everyday English and download a basic analysis report.

## 2. Problem statement

People often have data in spreadsheets but may not know how to inspect it, identify data-quality issues, choose useful charts or interpret patterns. DataLens AI brings these first analysis steps into one beginner-friendly interface.


## Advanced Features

1. Dataset Upload and Exploration
2. Automated Data Quality Analysis
3. Interactive Data Visualization
4. AI-Powered Natural Language Question Answering
5. Automatic Dataset Insights
6. Smart Chart Recommendations
7. Data Cleaning with Preview and Confirmation
8. PDF and Text Report Generation
9. Cleaned Dataset Export

## Technology Stack

- Python
- Streamlit
- Pandas
- Plotly
- Google Gemini API
- OpenPyXL
- ReportLab
- Python-dotenv

## Project Objective

To simplify data analysis by combining traditional
data processing, interactive visualization and
AI-powered explanations in one user-friendly platform.


## 5. Project folder structure

```text
DataLens_AI/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── .streamlit/
│   └── config.toml
└── sample_data/
    └── student_performance.csv
```

## Appearance customization

The app uses Streamlit's native theme configuration; no custom CSS or JavaScript is required. Edit `.streamlit/config.toml` to change the primary accent, page and widget backgrounds, text, borders, and chart palette. Streamlit applies the theme to its native controls, while Plotly charts use the configured chart colors.

## 6. Setup instructions (Windows)

### Step 1 — Extract the ZIP

Extract the project folder to a location such as:

`D:\DataLens_AI`

### Step 2 — Open the folder in VS Code or PyCharm

Open a terminal in the project folder.

### Step 3 — Create a virtual environment

```bash
python -m venv venv
```

Activate it in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
venv\Scripts\activate.bat
```

### Step 4 — Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5 — Start the application

```bash
python -m streamlit run app.py
```

Streamlit will show a local URL, usually `http://localhost:8501`.

## 7. Enable the AI feature

The dataset upload, data preview, data-quality checks, charts and report download work without an API key.

To enable AI question answering:

1. Create or access a Google AI Studio account.
2. Create a Gemini API key.
3. Create a file named `.env` in the project folder (next to `app.py`) and add:

```text
GEMINI_API_KEY=your_api_key_here
```

4. Save the file and restart the app. The key is read from `.env` and is not displayed in the sidebar.
5. Ask a question in the **Ask AI** tab.

Do not share your API key, upload `.env` to GitHub, or include it in a project report. The included `.env.example` is only a template.

## 8. Demo walkthrough

1. Start the app.
2. Keep **Use the included sample dataset** selected.
3. Open **Overview** and review the dataset size and data-quality information.
4. Open **Explore** and inspect the score distribution and category comparison.
5. Add a Gemini API key in the sidebar.
6. Open **Ask AI** and ask: `What are the main things I should notice in this dataset?`
7. Open **Report** and download the report.

You can also upload your own non-sensitive CSV or Excel file.

## 9. How the application works

1. Streamlit receives the uploaded file.
2. Pandas reads the file into a DataFrame.
3. The app calculates row and column counts, missing values, duplicate rows, data types and numeric summaries.
4. Plotly creates interactive charts from the selected columns.
5. When the user asks a question, the app sends a limited dataset profile and the first 25 rows to Gemini.
6. Gemini returns a plain-language response, which the app displays.
7. The report feature exports the available dataset summary and the latest AI response.

## 10. Important limitations

- The AI receives the dataset profile and first 25 rows, not the entire dataset. It may not be able to answer questions requiring calculations across every row.
- AI output can be incorrect. Verify important findings against the dataset.
- The prototype does not automatically delete missing values or duplicates.
- Large files may need additional performance handling.
- Do not upload confidential or sensitive personal information.

## 11. Future improvements

- Add exact full-dataset calculations through a safe query-planning layer.
- Add more chart types and downloadable PDF reports.
- Add data-cleaning options with a preview and user confirmation.
- Add user-defined analysis templates for education, retail and business datasets.
- Add tests and deployment configuration.

## 12. Project description for submission

**DataLens AI is an AI-powered data analysis assistant developed using Python. It allows users to upload CSV and Excel datasets, inspect data quality, explore interactive visualizations, and ask questions in natural language. The application integrates Google Gemini to generate easy-to-understand explanations from dataset summaries and sample records. It aims to make basic data exploration more accessible to users who do not have programming or SQL knowledge.**

## 13. Suggested project demo

Use the included sample student-performance dataset. Explain that it is demonstration data and not real student records. Show the upload, data-quality summary, charts, AI question-answering and report download features.
