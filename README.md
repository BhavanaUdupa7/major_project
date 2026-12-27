# Multi-Omics Based Cancer Subtype Classification and Survival Risk Stratification Using Machine Learning

An integrated machine learning approach for breast cancer molecular subtype classification and survival risk stratification using multi-omics data.

## Overview

Breast cancer is a heterogeneous disease with different molecular subtypes and clinical outcomes. Understanding these variations can help researchers study tumor characteristics and survival patterns.

This project aims to develop a machine learning-based framework that integrates multiple molecular data sources to perform:

- **Molecular Subtype Classification:** Classification of breast cancer samples into PAM50 molecular subtypes.
- **Survival Risk Stratification:** Estimation of relative survival risk using a PCA-based dimensionality reduction pipeline and Cox Proportional Hazards model.

The project uses the TCGA-BRCA (The Cancer Genome Atlas – Breast Invasive Carcinoma) dataset.

## Key Objectives

1. Integrate gene expression, miRNA expression and DNA methylation data.
2. Perform preprocessing and feature preparation on high-dimensional multi-omics datasets.
3. Classify breast cancer molecular subtypes using a machine learning model.
4. Apply dimensionality reduction to manage high-dimensional molecular features.
5. Estimate relative survival risk using the Cox Proportional Hazards model.
6. Present prediction results through an interactive web application.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python, JavaScript |
| Machine Learning | Scikit-learn |
| Survival Analysis | Lifelines |
| Data Processing | Pandas, NumPy |
| Dimensionality Reduction | PCA |
| Backend | FastAPI |
| Frontend | React.js, CSS |
| Development Tools | VS Code, Jupyter Notebook |
| Dataset | TCGA-BRCA |

## Multi-Omics Data

The framework integrates three molecular data types:

### 1. Gene Expression
Represents the expression levels of genes and provides information about molecular activity in tumor samples.

### 2. miRNA Expression
Captures microRNA expression patterns, which can contribute to the regulation of gene expression and cancer-related biological processes.

### 3. DNA Methylation
Represents DNA methylation patterns, which are associated with epigenetic regulation of gene activity.

Clinical variables such as age at diagnosis, pathological stage and tumor grade are also incorporated into the survival risk prediction workflow.

## Methodology

### 1. Data Collection
The TCGA-BRCA dataset is used as the primary data source. Clinical and molecular datasets are prepared for downstream analysis.

### 2. Data Preprocessing
- Handling missing values.
- Patient and sample ID normalization.
- Integration of molecular datasets.
- Feature alignment and selection.
- Clinical data preparation.
- Numerical scaling and imputation.

### 3. PAM50 Molecular Subtype Classification

The PAM50 classification pipeline uses:

1. Numerical imputation.
2. Feature scaling.
3. Variance-based feature selection.
4. SelectKBest feature selection.
5. Logistic Regression classification.
6. Label decoding to obtain the predicted molecular subtype.

The PAM50 model distinguishes between the following subtypes:

- Luminal A
- Luminal B
- HER2-enriched
- Basal-like
- Normal-like

### 4. Survival Risk Stratification

The survival analysis pipeline follows:

1. Clinical and molecular feature preparation.
2. Numerical and categorical imputation.
3. Categorical encoding.
4. Feature scaling.
5. Variance-based feature selection.
6. Principal Component Analysis (PCA).
7. PCA component scaling.
8. Cox Proportional Hazards prediction.
9. Risk group assignment using a trained cutoff.

The output provides a relative risk score and a risk group (High Risk or Low Risk).

## Application Screenshots

### 1. Home – Existing TCGA Patient Analysis
![Home Page](screenshots/home.png)

### 2. Existing Patient – Prediction Results
![Existing Patient Results](screenshots/existing_patient_results.png)

### 3. New Patient – Multi-Omics Data Upload
![New Patient Upload](screenshots/new_patient_upload.png)

### 4. New Patient – Prediction Results
![New Patient Results](screenshots/new_patient_results.png)

## System Architecture

The overall workflow consists of the following stages:

```text
       TCGA-BRCA Dataset
                |
                v
       Multi-Omics Data
                |
      +---------+---------+
      |         |         |
      v         v         v
   Gene       miRNA    DNA Methylation
Expression  Expression
      |         |         |
      +---------+---------+
                |
                v
        Data Preprocessing
                |
                v
       Feature Preparation
                |
        +-------+-------+
        |               |
        v               v
   PAM50 Pipeline   Survival Pipeline
        |               |
        v               v
   Logistic          PCA + Cox
   Regression        Regression
        |               |
        v               v
   Molecular       Survival Risk
   Subtype         Stratification
        |               |
        +-------+-------+
                |
                v
        Results Dashboard
```

## Project Structure

```text
major_project/
│
├── backend/
│   ├── __init__.py
│   ├── app.py
│   └── prediction.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── notebooks/
│   └── data_preprocessing.ipynb
│
├── data/                 # Local datasets (not included)
├── models/               # Trained models (not included)
│
├── diagnose_prediction.py
├── make_sample_files.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later (use a version compatible with the installed dependencies).
- Node.js and npm.
- Git.
- TCGA-BRCA datasets and trained model files.

### 1. Clone the Repository

```bash
git clone https://github.com/BhavanaUdupa7/major_project.git
cd major_project
```

### 2. Set Up the Python Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 3. Prepare the Data and Models

The raw datasets and trained model artifacts are not included in this repository because of their size.

Place the required datasets in the `data/` directory and the trained model files in the appropriate `models/pam50/` and `models/risk/` directories.

Use the corresponding feature representations and preprocessing configuration from model training.

### 4. Start the Backend

From the project root:

```bash
uvicorn backend.app:app --reload
```

The backend should be available at:

```text
http://127.0.0.1:8000
```

### 5. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite, typically:

```text
http://localhost:5173
```

## Expected Outputs

The application is designed to provide:

- Predicted PAM50 molecular subtype.
- Survival risk score.
- High-risk or low-risk group.
- Patient information and prediction details.

## Limitations

- Predictions depend on the quality and compatibility of the input molecular data.
- The trained models require their original feature representations and preprocessing pipeline.
- Synthetic sample data must not be interpreted as real patient measurements.
- Model performance and generalization require independent validation.
- This project is an academic research prototype and is not intended for clinical diagnosis or treatment decisions.

## Future Enhancements

- Improve model validation using independent datasets.
- Explore additional multi-omics integration techniques.
- Investigate explainable AI methods for interpreting predictions.
- Evaluate model generalization across different patient cohorts.
- Improve visualization and reporting of prediction results.

## Disclaimer

This project is developed for academic and research purposes. It is not a clinically validated diagnostic or prognostic system and must not be used to make medical decisions.

*Multi-Omics Based Cancer Subtype Classification and Survival Risk Stratification Using Machine Learning.*