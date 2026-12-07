# Development of a Python-Based Flask Dashboard for the Statistical Analysis and Visualization of Mining Waste Generation

**Project Code:** IND-01 – Slag or Residue Generation  
**Developed by:** Avineth Alcoriza  
**Student ID:** TUPM-26-1085  
**Course and Section:** BSECE 1C  
**Institution:** Technological University of the Philippines – Manila

---

## 1. Project Overview

This project focuses on the development of a Python-based Flask web application for analyzing and visualizing mining waste data.

It uses the `waste.csv` file from the Open Database on Global Coal and Metal Mine Production. The dataset contains recorded information about mining waste quantities, mining facilities, reporting years, and waste classifications.

The system processes the dataset using Python libraries such as Pandas and NumPy. It performs statistical analysis, identifies potential outliers, compares mining-type classifications, and examines the relationship between recorded total material and waste quantities.

The results are presented through a Flask-based web dashboard containing statistical summaries, charts, animations, and data previews.

**Note:** The selected dataset focuses on mining waste, including waste rock and tailings. It does not specifically measure steelmaking slag. The project therefore analyzes mining waste and residues under the assigned IND-01 research topic.

## 2. Project Objectives

The project aims to:

1. Load and process mining waste records from a CSV dataset.
2. Clean and organize numerical and categorical data using Pandas.
3. Calculate descriptive statistical measures.
4. Identify potential outliers using the Interquartile Range (IQR) method.
5. Compare recorded waste quantities based on mining-type classifications.
6. Calculate the waste-to-total-material ratio for records with valid values.
7. Examine the correlation between total material and recorded waste quantities.
8. Generate static charts and animations.
9. Present the analysis results through a Flask web application.

## 3. Technologies Used

The following technologies and libraries were used in developing the project:

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Web application framework |
| Pandas | Data loading, cleaning, and manipulation |
| NumPy | Numerical and statistical operations |
| Matplotlib | Static charts and animations |
| Plotly | Interactive data visualizations |
| HTML | Web page structure |
| CSS | Web page styling |
| JavaScript | Client-side web interactions |
| SQLite | User account database |
| VS Code | Development environment |

## 4. Dataset Source

The project uses the Open Database on Global Coal and Metal Mine Production.

**Dataset Information:**

- Dataset Name: Open Database on Global Coal and Metal Mine Production
- Authors: Simon Jasansky, Mirko Lieber, Stefan Giljum, and Victor Maus
- Repository: Zenodo
- Selected File: `waste.csv`
- File Format: CSV
- License: Creative Commons Attribution 4.0 International
- DOI: 10.5281/zenodo.7369478

**Dataset Links:**

- [Download the Dataset from Zenodo](https://zenodo.org/records/7369478)
- [Read the Published Research Paper](https://www.nature.com/articles/s41597-023-01965-y)

The selected `waste.csv` file contains records related to mining waste quantities and other mining information.

### Important Dataset Columns

| Column | Description |
|---|---|
| `facility_id` | Identifier of the mining facility |
| `year` | Reporting year |
| `type_mining` | Mining method or classification, when specified |
| `waste_type` | Type of recorded waste or material |
| `value_tonnes` | Recorded waste quantity in tonnes |
| `total_material_tonnes` | Recorded total material quantity, when available |
| `source_id` | Identifier of the data source |

## 5. Project Structure

The project is organized into the following directories and files:

```text
ind01-slag-dashboard/
│
├── animations/
│   └── templates/
│       ├── _layout.html
│       ├── about.html
│       ├── analysis.html
│       ├── base.html
│       ├── dashboard.html
│       ├── home.html
│       ├── index.html
│       ├── login.html
│       ├── logout.html
│       ├── methodology.html
│       └── signup.html
│
├── Australian/
│   ├── data/
│   ├── pipeline/
│   │   ├── __init__.py
│   │   └── processor.py
│   ├── static/
│   └── requirements.txt
│
├── data/
│   ├── facilities.gpkg
│   ├── mine_production.csv
│   ├── minerals.csv
│   └── waste.csv
│
├── functions/
│   └── static/
│       ├── css/
│       └── tables/
│
├── outputs/
│   ├── cleaned_waste.csv
│   ├── group_comparison.csv
│   └── statistical_summary.json
│
├── .venv/
├── .gitignore
├── app.py
├── forms.py
├── model.py
├── requirements.txt
├── settings.json
├── users.db
└── README.md
```

**Note:** The `.venv` directory and `users.db` may be created locally when setting up and running the application. Generated charts and animations may also be stored in the static output directories.

## 6. Installation and Setup

Follow these steps to set up and run the project on your local computer.

### Step 1: Install Python

Download and install Python from the official website:

https://www.python.org/downloads/

During installation, make sure to enable the option **Add Python to PATH**.

To check if Python is installed, open PowerShell or the VS Code terminal and enter:

```powershell
python --version
```

### Step 2: Run the Flask Application

After installing the dependencies and checking the dataset location, run:

```powershell
python app.py
```

If the application starts successfully, the Flask development server should display a local address in the terminal.

Open the displayed address in your web browser:

```text
http://127.0.0.1:5000/
```

The website should now be accessible locally.

### Step 3: Access the Dashboard

Once the website is running, use the navigation menu to explore the available pages:

- Home
- Dashboard
- Analysis
- Methodology
- About the System

The dashboard contains the statistical summaries, charts, animations, and data preview.

## 7. Dashboard Features

The web application includes the following features:

### A. Home Page

The home page introduces the research project and provides access to the main sections of the website.

### B. Dashboard Overview

The dashboard presents important information about the processed mining waste dataset.

It displays:

- Total number of observations
- Total recorded waste quantity
- Average waste-to-total-material ratio
- Number of records with valid total material values
- Correlation between total material and recorded waste quantities

### C. Statistical Analysis

The analysis section presents descriptive statistical measures and potential outliers.

The calculated statistical measures include:

- Count
- Mean
- Median
- Standard deviation
- Variance
- Skewness
- Interquartile range
- Potential outlier count

The dashboard also provides a comparison of mining waste quantities based on the available mining-type classifications.

### D. Static Charts

The dashboard contains three static charts:

**Chart 1 – Annual Recorded Mining Waste**

Displays recorded mining waste totals across reporting years.

**