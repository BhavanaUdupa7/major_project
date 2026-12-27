# ============================================================
# FASTAPI APPLICATION
# Multi-Omics Breast Cancer Prediction
#
# Supports:
#   1. Existing TCGA patient prediction
#   2. New patient multi-omics upload prediction
# ============================================================


from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form
)

from fastapi.middleware.cors import CORSMiddleware

import traceback

# Works from the project root and from inside backend/
try:
    from backend.prediction import (
        predict_patient,
        predict_new_patient
    )
except ModuleNotFoundError as error:
    if error.name not in ("backend", "backend.prediction"):
        raise
    from prediction import (
        predict_patient,
        predict_new_patient
    )


# ============================================================
# 1. CREATE FASTAPI APP
# ============================================================

app = FastAPI(
    title="Multi-Omics Breast Cancer Prediction API",

    description=(
        "Multi-omics breast cancer analysis including "
        "PAM50 molecular subtype classification and "
        "PCA → Cox survival risk stratification. "
        "Supports both existing TCGA patients and "
        "new patient multi-omics uploads."
    ),

    version="1.0"
)


# ============================================================
# 2. CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,

    # Any local port (Vite moves to 5174 if 5173 is busy)
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)


# ============================================================
# 3. HOME / HEALTH CHECK
# ============================================================

@app.get("/")
def home():

    return {
        "message": "Multi-Omics Prediction API is running"
    }


# ============================================================
# 4. EXISTING TCGA PATIENT PREDICTION
# ============================================================

@app.get("/predict/{patient_id}")
def predict_existing_patient(
    patient_id: str
):

    """
    Predict an existing TCGA patient.

    Example:

        GET /predict/TCGA-A2-A1FX
    """

    try:

        result = predict_patient(
            patient_id
        )

        return result


    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )


    except Exception as e:

        traceback.print_exc()

        print(
            "Existing patient prediction error:",
            repr(e)
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "An internal prediction error occurred."
            )
        )


# ============================================================
# 5. NEW PATIENT PREDICTION
# ============================================================

@app.post("/predict/new")
async def predict_new_patient_api(

    # --------------------------------------------------------
    # Patient information
    # --------------------------------------------------------

    patient_id: str = Form(...),

    age_at_diagnosis: float = Form(...),

    pathologic_stage: str = Form(...),

    tumor_grade: str = Form(...),


    # --------------------------------------------------------
    # Multi-omics files
    # --------------------------------------------------------

    gene_expression: UploadFile = File(...),

    mirna: UploadFile = File(...),

    methylation: UploadFile = File(...)

):

    """
    Analyze a completely new patient.

    Required:

        patient_id
        age_at_diagnosis
        pathologic_stage
        tumor_grade

        gene_expression file
        miRNA file
        methylation file

    The patient does NOT need to exist in TCGA.
    """


    # ========================================================
    # 5.1 BASIC VALIDATION
    # ========================================================

    if not patient_id.strip():

        raise HTTPException(
            status_code=400,
            detail="Patient ID cannot be empty."
        )


    if not pathologic_stage.strip():

        raise HTTPException(
            status_code=400,
            detail="Pathologic stage is required."
        )


    if not tumor_grade.strip():

        raise HTTPException(
            status_code=400,
            detail="Tumor grade is required."
        )


    # ========================================================
    # 5.2 CREATE TEMPORARY UPLOAD DIRECTORY
    # ========================================================

    import os
    import tempfile


    upload_directory = tempfile.mkdtemp(
        prefix="new_patient_"
    )


    gene_path = os.path.join(
        upload_directory,
        "gene_expression.csv"
    )


    mirna_path = os.path.join(
        upload_directory,
        "mirna.csv"
    )


    methylation_path = os.path.join(
        upload_directory,
        "methylation.csv"
    )


    try:

        # ====================================================
        # 5.3 SAVE UPLOADED FILES
        # ====================================================

        with open(
            gene_path,
            "wb"
        ) as buffer:

            content = await gene_expression.read()

            buffer.write(content)


        with open(
            mirna_path,
            "wb"
        ) as buffer:

            content = await mirna.read()

            buffer.write(content)


        with open(
            methylation_path,
            "wb"
        ) as buffer:

            content = await methylation.read()

            buffer.write(content)


        # ====================================================
        # 5.4 RUN NEW PATIENT PREDICTION
        # ====================================================

        result = predict_new_patient(

            patient_id=patient_id,

            age_at_diagnosis=age_at_diagnosis,

            pathologic_stage=pathologic_stage,

            tumor_grade=tumor_grade,

            gene_file=gene_path,

            mirna_file=mirna_path,

            methylation_file=methylation_path

        )


        # ====================================================
        # 5.5 RETURN RESULT
        # ====================================================

        return result


    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


    except Exception as e:

        traceback.print_exc()

        print(
            "New patient prediction error:",
            repr(e)
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "An internal prediction error occurred."
            )
        )


    finally:

        # ====================================================
        # 5.6 DELETE TEMPORARY FILES
        # ====================================================

        import shutil

        try:

            shutil.rmtree(
                upload_directory,
                ignore_errors=True
            )

        except Exception:

            pass