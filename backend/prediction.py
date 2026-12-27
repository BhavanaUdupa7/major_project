# ============================================================
# PREDICTION MODULE
# Multi-Omics Breast Cancer Prediction
#
# Supports:
#   1. Existing TCGA patient prediction
#   2. New patient data preparation and validation
#   3. PAM50 molecular subtype classification
#   4. PCA → Cox survival risk stratification
#
# IMPORTANT:
# The trained model files are NOT changed.
# ============================================================


import os
import joblib
import numpy as np
import pandas as pd


# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)


MODELS_DIR = os.path.join(
    BASE_DIR,
    "models"
)


RISK_DIR = os.path.join(
    MODELS_DIR,
    "risk"
)


PAM50_DIR = os.path.join(
    MODELS_DIR,
    "pam50"
)


# ============================================================
# 2. LOAD PCA → COX MODEL
# ============================================================

print("Loading PCA → Cox model...")


loaded_risk_cox = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_model.pkl"
    )
)


loaded_risk_num_imputer = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_numeric_imputer.pkl"
    )
)


loaded_risk_cat_imputer = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_categorical_imputer.pkl"
    )
)


loaded_risk_cat_encoder = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_categorical_encoder.pkl"
    )
)


loaded_risk_scaler = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_scaler.pkl"
    )
)


loaded_risk_selector = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_feature_selector.pkl"
    )
)


loaded_risk_pca = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_pca.pkl"
    )
)


loaded_risk_pca_scaler = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_component_scaler.pkl"
    )
)


loaded_risk_cutoff = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_risk_cutoff.pkl"
    )
)


loaded_risk_feature_names = joblib.load(
    os.path.join(
        RISK_DIR,
        "pca_cox_feature_names.pkl"
    )
)


print("PCA → Cox model loaded successfully.")


# ============================================================
# 3. LOAD PAM50 MODEL
# ============================================================

print("Loading PAM50 model...")


loaded_pam50_classifier = joblib.load(
    os.path.join(
        PAM50_DIR,
        "pam50_classifier.pkl"
    )
)


loaded_pam50_num_imputer = joblib.load(
    os.path.join(
        PAM50_DIR,
        "pam50_numeric_imputer.pkl"
    )
)


loaded_pam50_scaler = joblib.load(
    os.path.join(
        PAM50_DIR,
        "pam50_scaler.pkl"
    )
)


loaded_pam50_selector = joblib.load(
    os.path.join(
        PAM50_DIR,
        "pam50_feature_selector.pkl"
    )
)


loaded_pam50_label_encoder = joblib.load(
    os.path.join(
        PAM50_DIR,
        "pam50_label_encoder.pkl"
    )
)


loaded_pam50_feature_names = joblib.load(
    os.path.join(
        PAM50_DIR,
        "pam50_feature_names.pkl"
    )
)


print("PAM50 model loaded successfully.")


# ============================================================
# 4. LOAD RAW TCGA MULTI-OMICS DATA
#
# This section is used only for the existing
# TCGA-patient lookup mode.
#
# New patients will NOT need to exist in these datasets.
# ============================================================

print("Loading raw multi-omics data...")


# ------------------------------------------------------------
# Gene expression
# ------------------------------------------------------------

gene = pd.read_csv(
    os.path.join(
        DATA_DIR,
        "TCGA-BRCA.gene_expression.tsv"
    ),
    sep="\t"
)


gene = gene.set_index(
    "Ensembl_ID"
)


gene = gene.T


# ------------------------------------------------------------
# miRNA
# ------------------------------------------------------------

mirna = pd.read_csv(
    os.path.join(
        DATA_DIR,
        "TCGA-BRCA.mirna.tsv"
    ),
    sep="\t"
)


mirna = mirna.set_index(
    mirna.columns[0]
)


mirna = mirna.T


mirna.index = (
    mirna.index
    .astype(str)
    .str[:12]
)


mirna = mirna[
    ~mirna.index.duplicated(
        keep="first"
    )
]


# ------------------------------------------------------------
# Methylation
#
# IMPORTANT:
# Keep this exactly as used during model training.
# ------------------------------------------------------------

meth = pd.read_csv(
    os.path.join(
        DATA_DIR,
        "TCGA-BRCA.methylation450.tsv.gz"
    ),
    sep="\t",
    compression="gzip",
    nrows=10000
)


meth = meth.set_index(
    "Composite Element REF"
)


meth = meth.T


meth = meth[
    meth.index.astype(str).str.contains("-01")
]


meth.index = (
    meth.index
    .astype(str)
    .str[:12]
)


meth = meth[
    ~meth.index.duplicated(
        keep="first"
    )
]


meth = meth.fillna(0)


# ------------------------------------------------------------
# Clinical
# ------------------------------------------------------------

clinical = pd.read_csv(
    os.path.join(
        DATA_DIR,
        "TCGA-BRCA.clinical.tsv"
    ),
    sep="\t"
)


# ============================================================
# 5. CLINICAL DATA USED BY RISK MODEL
#
# IMPORTANT:
# These names must remain exactly the same as during training.
# ============================================================

clinical_clean = clinical[
    [
        "sample",
        "age_at_diagnosis.diagnoses",
        "ajcc_pathologic_stage.diagnoses",
        "tumor_grade.diagnoses",
        "vital_status.demographic"
    ]
]


clinical_clean = clinical_clean.rename(
    columns={
        "sample": "patient_id"
    }
)


clinical_clean = clinical_clean.set_index(
    "patient_id"
)


# ============================================================
# 6. CLINICAL PROFILE DATA
#
# Used only for displaying information in the frontend.
# It is NOT used to alter the trained models.
# ============================================================

profile_columns = [
    "sample",
    "age_at_index.demographic",
    "age_at_diagnosis.diagnoses",
    "gender.demographic",
    "ajcc_pathologic_stage.diagnoses",
    "tumor_grade.diagnoses",
    "sample_type.samples",
    "tissue_type.samples",
    "specimen_type.samples"
]


available_profile_columns = [
    column
    for column in profile_columns
    if column in clinical.columns
]


clinical_profile = clinical[
    available_profile_columns
].copy()


clinical_profile["patient_id"] = (
    clinical_profile["sample"]
    .astype(str)
    .str[:12]
)


clinical_profile = clinical_profile.set_index(
    "patient_id"
)


# ------------------------------------------------------------
# Prefer tumor samples when multiple records exist
# ------------------------------------------------------------

if "tissue_type.samples" in clinical_profile.columns:

    clinical_profile["_tumor_priority"] = (
        clinical_profile[
            "tissue_type.samples"
        ]
        .astype(str)
        .str.lower()
        .eq("tumor")
        .astype(int)
    )

else:

    clinical_profile["_tumor_priority"] = 0


clinical_profile = (
    clinical_profile
    .sort_values(
        "_tumor_priority",
        ascending=False
    )
)


clinical_profile = clinical_profile[
    ~clinical_profile.index.duplicated(
        keep="first"
    )
]


# ============================================================
# 7. NORMALIZE PATIENT IDS
# ============================================================

gene.index = (
    gene.index
    .astype(str)
    .str[:12]
)


clinical_clean.index = (
    clinical_clean.index
    .astype(str)
    .str[:12]
)


gene = gene[
    ~gene.index.duplicated(
        keep="first"
    )
]


clinical_clean = clinical_clean[
    ~clinical_clean.index.duplicated(
        keep="first"
    )
]


# ============================================================
# 8. BUILD BASE MULTI-OMICS DATASET
#
# Used for existing TCGA patients.
# ============================================================

merged = gene.merge(
    clinical_clean,
    left_index=True,
    right_index=True,
    how="inner"
)


merged = merged.merge(
    mirna,
    left_index=True,
    right_index=True,
    how="inner"
)


merged = merged.merge(
    meth,
    left_index=True,
    right_index=True,
    how="inner"
)


# ============================================================
# 9. CREATE RISK MODEL INPUT
# ============================================================

risk_drop_columns = [
    "OS",
    "OS.time",
    "vital_status.demographic"
]


risk_drop_columns = [
    column
    for column in risk_drop_columns
    if column in merged.columns
]


X_risk = merged.drop(
    columns=risk_drop_columns
)


# ============================================================
# 10. CREATE PAM50 MODEL INPUT
# ============================================================

pam50_drop_columns = [
    "PAM50",
    "OS",
    "OS.time",
    "vital_status.demographic",
    "age_at_diagnosis.diagnoses",
    "ajcc_pathologic_stage.diagnoses",
    "tumor_grade.diagnoses"
]


pam50_drop_columns = [
    column
    for column in pam50_drop_columns
    if column in merged.columns
]


X_pam50 = merged.drop(
    columns=pam50_drop_columns
)


# ============================================================
# 11. VERIFY FEATURE COUNTS
# ============================================================

print(
    "Risk input features:",
    X_risk.shape[1]
)


print(
    "PAM50 input features:",
    X_pam50.shape[1]
)


# ============================================================
# 12. RISK PREDICTION
# ============================================================

def predict_risk(patient_data):

    # --------------------------------------------------------
    # 1. Numeric features
    # --------------------------------------------------------

    numeric_data = patient_data[
        loaded_risk_num_imputer.feature_names_in_
    ]


    # --------------------------------------------------------
    # 2. Categorical features
    # --------------------------------------------------------

    categorical_data = patient_data[
        loaded_risk_cat_imputer.feature_names_in_
    ]


    # --------------------------------------------------------
    # 3. Numeric imputation
    # --------------------------------------------------------

    numeric_imputed = (
        loaded_risk_num_imputer.transform(
            numeric_data
        )
    )


    # --------------------------------------------------------
    # 4. Categorical imputation
    # --------------------------------------------------------

    categorical_imputed = (
        loaded_risk_cat_imputer.transform(
            categorical_data
        )
    )


    # --------------------------------------------------------
    # 5. Categorical encoding
    # --------------------------------------------------------

    categorical_encoded = (
        loaded_risk_cat_encoder.transform(
            categorical_imputed
        )
    )


    # --------------------------------------------------------
    # 6. Combine features
    # --------------------------------------------------------

    patient_combined = np.hstack(
        [
            numeric_imputed,
            categorical_encoded
        ]
    )


    # --------------------------------------------------------
    # 7. Standardization
    # --------------------------------------------------------

    patient_scaled = (
        loaded_risk_scaler.transform(
            patient_combined
        )
    )


    # --------------------------------------------------------
    # 8. Variance filtering
    # --------------------------------------------------------

    patient_selected = (
        loaded_risk_selector.transform(
            patient_scaled
        )
    )


    # --------------------------------------------------------
    # 9. PCA
    # --------------------------------------------------------

    patient_pca = (
        loaded_risk_pca.transform(
            patient_selected
        )
    )


    # --------------------------------------------------------
    # 10. PCA component scaling
    # --------------------------------------------------------

    patient_pca_scaled = (
        loaded_risk_pca_scaler.transform(
            patient_pca
        )
    )


    # --------------------------------------------------------
    # 11. Cox partial hazard
    # --------------------------------------------------------

    risk_score = (
        loaded_risk_cox.predict_partial_hazard(
            patient_pca_scaled
        )
    )


    risk_score = float(
        risk_score.iloc[0]
    )


    # --------------------------------------------------------
    # 12. Risk cutoff
    # --------------------------------------------------------

    risk_cutoff_partial_hazard = np.exp(
        loaded_risk_cutoff
    )


    # --------------------------------------------------------
    # 13. Risk group
    # --------------------------------------------------------

    if (
        risk_score
        >= risk_cutoff_partial_hazard
    ):

        risk_group = "High Risk"

    else:

        risk_group = "Low Risk"


    return (
        risk_score,
        risk_group
    )


# ============================================================
# 13. PAM50 PREDICTION
# ============================================================

def predict_pam50(patient_data):

    # --------------------------------------------------------
    # 1. Exact training feature order
    # --------------------------------------------------------

    patient_features = patient_data[
        loaded_pam50_feature_names
    ]


    # --------------------------------------------------------
    # 2. Imputation
    # --------------------------------------------------------

    patient_imputed = (
        loaded_pam50_num_imputer.transform(
            patient_features
        )
    )


    # --------------------------------------------------------
    # 3. Standardization
    # --------------------------------------------------------

    patient_scaled = (
        loaded_pam50_scaler.transform(
            patient_imputed
        )
    )


    # --------------------------------------------------------
    # 4. Variance filtering
    # --------------------------------------------------------

    patient_reduced = (
        loaded_pam50_selector.transform(
            patient_scaled
        )
    )


    # --------------------------------------------------------
    # 5. PAM50 classification
    #
    # Saved classifier:
    # SelectKBest (500) → Logistic Regression
    # --------------------------------------------------------

    predicted_class = (
        loaded_pam50_classifier.predict(
            patient_reduced
        )
    )


    # --------------------------------------------------------
    # 6. Decode PAM50 label
    # --------------------------------------------------------

    predicted_subtype = (
        loaded_pam50_label_encoder
        .inverse_transform(
            predicted_class
        )[0]
    )


    return predicted_subtype


# ============================================================
# 14. HELPER FUNCTIONS
# ============================================================

def clean_value(value):

    """
    Convert pandas NaN/None values into
    frontend-friendly values.
    """

    if pd.isna(value):

        return "Not Available"

    if isinstance(value, np.generic):

        return value.item()

    return value


# ============================================================
# 15. GET EXISTING TCGA PATIENT PROFILE
# ============================================================

def get_patient_profile(patient_id):

    """
    Get display-only clinical information.

    This function does NOT participate in
    the ML prediction pipeline.
    """

    if patient_id not in clinical_profile.index:

        return {
            "Age_at_Diagnosis": "Not Available",
            "Gender": "Not Available",
            "Clinical_Stage": "Not Available",
            "Tumor_Grade": "Not Available",
            "Sample_Type": "Not Available",
            "Tissue_Type": "Not Available",
            "Specimen_Type": "Not Available"
        }


    patient = clinical_profile.loc[
        patient_id
    ]


    # --------------------------------------------------------
    # Age
    # --------------------------------------------------------

    age_value = "Not Available"


    if (
        "age_at_index.demographic"
        in clinical_profile.columns
    ):

        age_index = patient[
            "age_at_index.demographic"
        ]

        if not pd.isna(age_index):

            age_value = age_index


    if (
        age_value == "Not Available"
        and
        "age_at_diagnosis.diagnoses"
        in clinical_profile.columns
    ):

        age_days = patient[
            "age_at_diagnosis.diagnoses"
        ]

        if not pd.isna(age_days):

            try:

                age_value = round(
                    float(age_days) / 365.25,
                    1
                )

            except (
                TypeError,
                ValueError
            ):

                age_value = "Not Available"


    return {

        "Age_at_Diagnosis": clean_value(
            age_value
        ),

        "Gender": clean_value(
            patient.get(
                "gender.demographic",
                "Not Available"
            )
        ),

        "Clinical_Stage": clean_value(
            patient.get(
                "ajcc_pathologic_stage.diagnoses",
                "Not Available"
            )
        ),

        "Tumor_Grade": clean_value(
            patient.get(
                "tumor_grade.diagnoses",
                "Not Available"
            )
        ),

        "Sample_Type": clean_value(
            patient.get(
                "sample_type.samples",
                "Not Available"
            )
        ),

        "Tissue_Type": clean_value(
            patient.get(
                "tissue_type.samples",
                "Not Available"
            )
        ),

        "Specimen_Type": clean_value(
            patient.get(
                "specimen_type.samples",
                "Not Available"
            )
        )
    }


# ============================================================
# 16. EXISTING TCGA PATIENT PREDICTION
# ============================================================

def predict_patient(patient_id):

    """
    Existing mode.

    Finds a patient already present in the
    TCGA-derived modeling dataset.
    """

    # --------------------------------------------------------
    # Normalize input
    # --------------------------------------------------------

    patient_id = str(
        patient_id
    ).strip()[:12]


    # --------------------------------------------------------
    # Check patient exists
    # --------------------------------------------------------

    if patient_id not in X_risk.index:

        raise ValueError(
            f"Patient ID '{patient_id}' was not found."
        )


    # --------------------------------------------------------
    # Risk model patient data
    # --------------------------------------------------------

    risk_patient_data = X_risk.loc[
        [patient_id]
    ]


    # --------------------------------------------------------
    # PAM50 patient data
    # --------------------------------------------------------

    pam50_patient_data = X_pam50.loc[
        [patient_id]
    ]


    # --------------------------------------------------------
    # PAM50 prediction
    # --------------------------------------------------------

    pam50_subtype = predict_pam50(
        pam50_patient_data
    )


    # --------------------------------------------------------
    # Risk prediction
    # --------------------------------------------------------

    risk_score, risk_group = predict_risk(
        risk_patient_data
    )


    # --------------------------------------------------------
    # Clinical profile
    # --------------------------------------------------------

    patient_profile = get_patient_profile(
        patient_id
    )


    # --------------------------------------------------------
    # Final result
    # --------------------------------------------------------

    return {

        "Patient_ID": patient_id,

        "Patient_Profile": patient_profile,

        "Analysis_Results": {

            "PAM50_Subtype": pam50_subtype,

            "Risk_Score": risk_score,

            "Risk_Group": risk_group,

            "Risk_Cutoff": float(
                np.exp(loaded_risk_cutoff)
            )

        },

        "Model_Details": {

            "Risk_Model": [
                "Multi-Omics Data",
                "Preprocessing",
                "Variance Filtering",
                "PCA (500 components)",
                "PCA Component Scaling",
                "Cox Proportional Hazards"
            ],

            "PAM50_Model": [
                "Multi-Omics Data",
                "Preprocessing",
                "Variance Filtering",
                "SelectKBest (500 features)",
                "Logistic Regression"
            ]

        }

    }


# ============================================================
# 17. NEW PATIENT INPUT VALIDATION
#
# These functions are for the NEW PATIENT workflow.
#
# Expected molecular features:
#
#   Gene expression
#   + miRNA
#   + methylation
#   ----------------
#   72,541 PAM50 features
#
# Clinical variables required by risk model:
#
#   age_at_diagnosis.diagnoses
#   ajcc_pathologic_stage.diagnoses
#   tumor_grade.diagnoses
#
# ============================================================

def _read_feature_value_file(
    file_path,
    file_name
):

    """
    Read a new-patient molecular feature file.

    Expected format:

        feature_id,value

    Example:

        ENSG00000000003.15,11.737670
        ENSG00000000005.6,7.721099

    The function also accepts a TSV file.
    """

    if not os.path.exists(file_path):

        raise ValueError(
            f"{file_name} was not found."
        )


    # --------------------------------------------------------
    # Try comma-separated first
    # --------------------------------------------------------

    # sep=None auto-detects comma or tab
    data = pd.read_csv(
        file_path,
        sep=None,
        engine="python"
    )


    if data.shape[1] < 2:

        raise ValueError(
            f"{file_name} must contain at least "
            f"two columns: feature_id and value."
        )


    # --------------------------------------------------------
    # Find feature column
    # --------------------------------------------------------

    possible_feature_columns = [
        "feature_id",
        "feature",
        "Feature",
        "id",
        "ID",
        "Ensembl_ID",
        "Composite Element REF"
    ]


    feature_column = None


    for column in possible_feature_columns:

        if column in data.columns:

            feature_column = column
            break


    if feature_column is None:

        feature_column = data.columns[0]


    # --------------------------------------------------------
    # Find value column
    # --------------------------------------------------------

    possible_value_columns = [
        "value",
        "Value",
        "expression",
        "Expression",
        "beta_value",
        "Beta_Value"
    ]


    value_column = None


    for column in possible_value_columns:

        if column in data.columns:

            value_column = column
            break


    if value_column is None:

        remaining_columns = [
            column
            for column in data.columns
            if column != feature_column
        ]

        value_column = remaining_columns[0]


    # --------------------------------------------------------
    # Keep only feature and value
    # --------------------------------------------------------

    data = data[
        [
            feature_column,
            value_column
        ]
    ].copy()


    data.columns = [
        "feature_id",
        "value"
    ]


    # --------------------------------------------------------
    # Clean feature IDs
    # --------------------------------------------------------

    data["feature_id"] = (
        data["feature_id"]
        .astype(str)
        .str.strip()
    )


    # --------------------------------------------------------
    # Convert values to numeric
    # --------------------------------------------------------

    data["value"] = pd.to_numeric(
        data["value"],
        errors="coerce"
    )


    # --------------------------------------------------------
    # Remove completely invalid feature IDs
    # --------------------------------------------------------

    data = data[
        data["feature_id"].notna()
        &
        (data["feature_id"] != "")
        &
        (data["feature_id"] != "nan")
    ]


    # --------------------------------------------------------
    # Check duplicate features
    # --------------------------------------------------------

    duplicated_features = (
        data["feature_id"]
        .duplicated()
    )


    if duplicated_features.any():

        duplicate_count = int(
            duplicated_features.sum()
        )

        raise ValueError(
            f"{file_name} contains "
            f"{duplicate_count} duplicate feature IDs."
        )


    # --------------------------------------------------------
    # Convert to dictionary-like Series
    # --------------------------------------------------------

    data = data.set_index(
        "feature_id"
    )


    return data["value"]


# ============================================================
# 18. PREPARE NEW PATIENT OMICS DATA
# ============================================================

def prepare_new_patient_omics(
    gene_file,
    mirna_file,
    methylation_file
):

    """
    Read the three molecular files and construct
    exactly one row containing the 72,541 PAM50
    training features.

    This function DOES NOT retrain anything.
    """


    # --------------------------------------------------------
    # Read individual omics files
    # --------------------------------------------------------

    gene_values = _read_feature_value_file(
        gene_file,
        "Gene expression file"
    )


    mirna_values = _read_feature_value_file(
        mirna_file,
        "miRNA file"
    )


    methylation_values = _read_feature_value_file(
        methylation_file,
        "Methylation file"
    )


    # --------------------------------------------------------
    # Combine all molecular features
    # --------------------------------------------------------

    all_values = {}


    # Gene expression
    for feature, value in gene_values.items():

        if feature in all_values:

            raise ValueError(
                f"Duplicate feature detected "
                f"across molecular files: {feature}"
            )

        all_values[feature] = value


    # miRNA
    for feature, value in mirna_values.items():

        if feature in all_values:

            raise ValueError(
                f"Duplicate feature detected "
                f"across molecular files: {feature}"
            )

        all_values[feature] = value


    # Methylation
    for feature, value in methylation_values.items():

        if feature in all_values:

            raise ValueError(
                f"Duplicate feature detected "
                f"across molecular files: {feature}"
            )

        all_values[feature] = value


    combined = pd.DataFrame(
        [all_values]
    )


    # --------------------------------------------------------
    # Exact features required by PAM50
    # --------------------------------------------------------

    expected_pam50_features = list(
        loaded_pam50_feature_names
    )


    missing_features = [
        feature
        for feature in expected_pam50_features
        if feature not in combined.columns
    ]


    if len(missing_features) > 0:

        preview = missing_features[:20]


        raise ValueError(
            "New patient data is missing "
            f"{len(missing_features)} required PAM50 "
            "features.\n\n"
            f"First missing features: {preview}"
        )


    # --------------------------------------------------------
    # Extra features are allowed.
    #
    # The trained model only uses its known
    # 72,541 features.
    # --------------------------------------------------------

    combined = combined[
        expected_pam50_features
    ]


    # --------------------------------------------------------
    # Ensure numeric values
    # --------------------------------------------------------

    combined = combined.apply(
        pd.to_numeric,
        errors="coerce"
    )


    return combined


# ============================================================
# 19. PREPARE NEW PATIENT RISK DATA
# ============================================================

def prepare_new_patient_risk_data(
    patient_omics,
    age_at_diagnosis,
    pathologic_stage,
    tumor_grade
):

    """
    Add the three clinical variables required by
    the trained risk model to the 72,541 molecular
    features.

    The exact feature names come from the fitted
    risk-model preprocessing objects.
    """


    # --------------------------------------------------------
    # Make a copy
    # --------------------------------------------------------

    risk_data = patient_omics.copy()


    # --------------------------------------------------------
    # Required clinical values
    # --------------------------------------------------------

    risk_data[
        "age_at_diagnosis.diagnoses"
    ] = pd.to_numeric(
        age_at_diagnosis,
        errors="coerce"
    )


    risk_data[
        "ajcc_pathologic_stage.diagnoses"
    ] = pathologic_stage


    risk_data[
        "tumor_grade.diagnoses"
    ] = tumor_grade


    # --------------------------------------------------------
    # Determine exact raw risk-model inputs
    # --------------------------------------------------------

    numeric_features = list(
        loaded_risk_num_imputer.feature_names_in_
    )


    categorical_features = list(
        loaded_risk_cat_imputer.feature_names_in_
    )


    required_features = (
        numeric_features
        +
        categorical_features
    )


    missing_features = [
        feature
        for feature in required_features
        if feature not in risk_data.columns
    ]


    if len(missing_features) > 0:

        raise ValueError(
            "New patient risk input is missing "
            f"required features: {missing_features}"
        )


    # --------------------------------------------------------
    # Keep exactly the columns expected by the risk model
    # --------------------------------------------------------

    risk_data = risk_data[
        required_features
    ]


    return risk_data


# ============================================================
# 20. VALIDATE NEW PATIENT DATA
# ============================================================

def validate_new_patient_data(
    gene_file,
    mirna_file,
    methylation_file,
    age_at_diagnosis,
    pathologic_stage,
    tumor_grade
):

    """
    Validate new patient molecular + clinical data
    BEFORE running prediction.

    Returns a validation summary.
    """


    # --------------------------------------------------------
    # Read the three molecular files
    # --------------------------------------------------------

    gene_values = _read_feature_value_file(
        gene_file,
        "Gene expression file"
    )


    mirna_values = _read_feature_value_file(
        mirna_file,
        "miRNA file"
    )


    methylation_values = _read_feature_value_file(
        methylation_file,
        "Methylation file"
    )


    # --------------------------------------------------------
    # Expected PAM50 feature set
    # --------------------------------------------------------

    expected_features = set(
        loaded_pam50_feature_names
    )


    uploaded_features = set(
        gene_values.index
    )


    uploaded_features.update(
        mirna_values.index
    )


    uploaded_features.update(
        methylation_values.index
    )


    # --------------------------------------------------------
    # Missing and extra features
    # --------------------------------------------------------

    missing_features = (
        expected_features
        -
        uploaded_features
    )


    extra_features = (
        uploaded_features
        -
        expected_features
    )


    # --------------------------------------------------------
    # Clinical validation
    # --------------------------------------------------------

    clinical_errors = []


    try:

        age_numeric = float(
            age_at_diagnosis
        )

        if not np.isfinite(age_numeric):

            clinical_errors.append(
                "Age must be a valid numeric value."
            )

    except (
        TypeError,
        ValueError
    ):

        clinical_errors.append(
            "Age must be a valid numeric value."
        )


    if (
        pathologic_stage is None
        or
        str(pathologic_stage).strip() == ""
    ):

        clinical_errors.append(
            "Pathologic stage is required."
        )

    else:

        valid_stages = list(
            loaded_risk_cat_encoder.categories_[0]
        )

        if str(pathologic_stage).strip() not in valid_stages:

            clinical_errors.append(
                "Stage must be one of: "
                + ", ".join(valid_stages)
            )


    if (
        tumor_grade is None
        or
        str(tumor_grade).strip() == ""
    ):

        clinical_errors.append(
            "Tumor grade is required."
        )


    # --------------------------------------------------------
    # Validation result
    # --------------------------------------------------------

    is_valid = (
        len(missing_features) == 0
        and
        len(clinical_errors) == 0
    )


    return {

        "valid": is_valid,

        "expected_pam50_features": len(
            expected_features
        ),

        "uploaded_features": len(
            uploaded_features
        ),

        "missing_features": len(
            missing_features
        ),

        "extra_features": len(
            extra_features
        ),

        "clinical_errors": clinical_errors,

        "missing_feature_examples": [
            str(feature)
            for feature
            in list(missing_features)[:20]
        ],

        "extra_feature_examples": [
            str(feature)
            for feature
            in list(extra_features)[:20]
        ]

    }


# ============================================================
# 21. COMPLETE NEW PATIENT PREDICTION
# ============================================================

def predict_new_patient(
    patient_id,
    age_at_diagnosis,
    pathologic_stage,
    tumor_grade,
    gene_file,
    mirna_file,
    methylation_file
):

    """
    Analyze a completely new patient.

    The patient does NOT need to exist in TCGA.

    Required molecular data:
        Gene expression
        miRNA
        Methylation

    Required clinical data:
        Age
        Pathologic stage
        Tumor grade
    """


    # --------------------------------------------------------
    # Normalize patient ID
    # --------------------------------------------------------

    patient_id = str(
        patient_id
    ).strip()


    if not patient_id:

        raise ValueError(
            "Patient ID cannot be empty."
        )


    # --------------------------------------------------------
    # Validate input first
    # --------------------------------------------------------

    validation = validate_new_patient_data(
        gene_file,
        mirna_file,
        methylation_file,
        age_at_diagnosis,
        pathologic_stage,
        tumor_grade
    )


    if not validation["valid"]:

        error_messages = []


        if validation["missing_features"] > 0:

            error_messages.append(
                "Missing required molecular features: "
                f"{validation['missing_features']}"
            )


        error_messages.extend(
            validation["clinical_errors"]
        )


        raise ValueError(
            "New patient data validation failed.\n"
            +
            "\n".join(error_messages)
        )


    # --------------------------------------------------------
    # Build 72,541-feature molecular input
    # --------------------------------------------------------

    patient_omics = (
        prepare_new_patient_omics(
            gene_file,
            mirna_file,
            methylation_file
        )
    )


    # --------------------------------------------------------
    # PAM50 prediction
    # --------------------------------------------------------

    pam50_subtype = predict_pam50(
        patient_omics
    )


    # --------------------------------------------------------
    # Build risk-model input
    # --------------------------------------------------------

    risk_patient_data = (
        prepare_new_patient_risk_data(
            patient_omics,
            age_at_diagnosis,
            pathologic_stage,
            tumor_grade
        )
    )


    # --------------------------------------------------------
    # Risk prediction
    # --------------------------------------------------------

    risk_score, risk_group = predict_risk(
        risk_patient_data
    )


    # --------------------------------------------------------
    # Build profile
    # --------------------------------------------------------

    patient_profile = {

        "Age_at_Diagnosis": float(
            age_at_diagnosis
        ),

        "Gender": "Not Provided",

        "Clinical_Stage": str(
            pathologic_stage
        ),

        "Tumor_Grade": str(
            tumor_grade
        ),

        "Sample_Type": "New Patient",

        "Tissue_Type": "Tumor",

        "Specimen_Type": "Uploaded Multi-Omics Data"

    }


    # --------------------------------------------------------
    # Final result
    # --------------------------------------------------------

    return {

        "Patient_ID": patient_id,

        "Patient_Profile": patient_profile,

        "Analysis_Results": {

            "PAM50_Subtype": pam50_subtype,

            "Risk_Score": risk_score,

            "Risk_Group": risk_group,

            "Risk_Cutoff": float(
                np.exp(loaded_risk_cutoff)
            )

        },

        "Input_Validation": validation,

        "Model_Details": {

            "Risk_Model": [
                "Multi-Omics Data",
                "Clinical Data",
                "Preprocessing",
                "Variance Filtering",
                "PCA (500 components)",
                "PCA Component Scaling",
                "Cox Proportional Hazards"
            ],

            "PAM50_Model": [
                "Multi-Omics Data",
                "Preprocessing",
                "Variance Filtering",
                "SelectKBest (500 features)",
                "Logistic Regression"
            ]

        }

    }


# ============================================================
# 22. MODEL INFORMATION / TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("============================================")
    print("MODEL INFORMATION")
    print("============================================")


    print(
        "Risk features:",
        len(
            loaded_risk_feature_names
        )
    )


    print(
        "PAM50 features:",
        len(
            loaded_pam50_feature_names
        )
    )


    print(
        "Risk PCA components:",
        loaded_risk_pca.n_components_
    )


    print(
        "PAM50 variance-filtered features:",
        loaded_pam50_selector
        .get_support()
        .sum()
    )


    print(
        "PAM50 selected features:",
        loaded_pam50_classifier
        .named_steps[
            "feature_selection"
        ]
        .k
    )


    print(
        "PAM50 classifier:",
        loaded_pam50_classifier
        .named_steps[
            "classifier"
        ]
    )


    print(
        "Risk cutoff:",
        np.exp(
            loaded_risk_cutoff
        )
    )


    print()
    print("============================================")
    print("TEST EXISTING TCGA PATIENT")
    print("============================================")


    test_patient_id = "TCGA-A2-A1FX"


    result = predict_patient(
        test_patient_id
    )


    print(
        "Patient ID:",
        result["Patient_ID"]
    )


    print(
        "Patient Profile:",
        result["Patient_Profile"]
    )


    print(
        "PAM50 Subtype:",
        result[
            "Analysis_Results"
        ][
            "PAM50_Subtype"
        ]
    )


    print(
        "Risk Score:",
        result[
            "Analysis_Results"
        ][
            "Risk_Score"
        ]
    )


    print(
        "Risk Group:",
        result[
            "Analysis_Results"
        ][
            "Risk_Group"
        ]
    )