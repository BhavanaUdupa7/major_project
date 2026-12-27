import { useEffect, useRef, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

/* ============================================================
   MODEL CONSTANTS
============================================================ */

/* Used only if the API does not send Risk_Cutoff */
const MODEL_RISK_CUTOFF = 0.9076006547341499;

/* ============================================================
   PAM50 SUBTYPES
============================================================ */

const SUBTYPES = [
  {
    key: "lumA",
    label: "Luminal A",
    short: "LumA",
    match: ["luma", "luminal a"],
    color: "#3A5FA6",
  },
  {
    key: "lumB",
    label: "Luminal B",
    short: "LumB",
    match: ["lumb", "luminal b"],
    color: "#7CADDE",
  },
  {
    key: "her2",
    label: "HER2-enriched",
    short: "HER2",
    match: ["her2"],
    color: "#D96C88",
  },
  {
    key: "basal",
    label: "Basal-like",
    short: "Basal",
    match: ["basal"],
    color: "#A8324B",
  },
  {
    key: "normal",
    label: "Normal-like",
    short: "Normal",
    match: ["normal"],
    color: "#3E8F68",
  },
];

/* ============================================================
   SUBTYPE MATCHING
============================================================ */

function matchSubtype(raw) {
  if (!raw) return null;

  const norm = String(raw)
    .toLowerCase()
    .replace(/[\s-_]/g, "");

  return (
    SUBTYPES.find((subtype) =>
      subtype.match.some((match) =>
        norm.includes(match.replace(/[\s-_]/g, ""))
      )
    ) || null
  );
}

/* ============================================================
   AGE FORMATTER
============================================================ */

function formatAge(value) {
  if (
    value === null ||
    value === undefined ||
    value === ""
  ) {
    return "Not reported";
  }

  const number = Number(value);

  if (Number.isNaN(number)) {
    return value;
  }

  // New-patient backend receives raw TCGA-style age at diagnosis
  // in days. Existing patient profiles may already contain years.
  if (number > 200) {
    return `${Math.round(number / 365.25)} years`;
  }

  return `${number} years`;
}

/* ============================================================
   FILE SIZE FORMATTER
============================================================ */

function formatFileSize(bytes) {
  if (!bytes) return "0 KB";

  const units = ["B", "KB", "MB", "GB"];
  const index = Math.floor(
    Math.log(bytes) / Math.log(1024)
  );

  return `${(bytes / Math.pow(1024, index)).toFixed(
    index === 0 ? 0 : 1
  )} ${units[index]}`;
}

/* ============================================================
   MAIN APP
============================================================ */

function App() {
  /* ----------------------------------------------------------
     MODE
  ---------------------------------------------------------- */

  const [mode, setMode] = useState("existing");

  /* ----------------------------------------------------------
     EXISTING TCGA PATIENT
  ---------------------------------------------------------- */

  const [patientId, setPatientId] =
    useState("TCGA-A2-A1FX");

  /* ----------------------------------------------------------
     NEW PATIENT
  ---------------------------------------------------------- */

  const [newPatientId, setNewPatientId] =
    useState("");

  const [newAge, setNewAge] =
    useState("");

  const [newStage, setNewStage] =
    useState("");

  const [newGrade, setNewGrade] =
    useState("");

  const [geneFile, setGeneFile] =
    useState(null);

  const [mirnaFile, setMirnaFile] =
    useState(null);

  const [methylationFile, setMethylationFile] =
    useState(null);

  /* ----------------------------------------------------------
     COMMON STATE
  ---------------------------------------------------------- */

  const [result, setResult] =
    useState(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const resultsRef = useRef(null);

  /* ==========================================================
     SCROLL TO RESULTS
  ========================================================== */

  useEffect(() => {
    if (result && resultsRef.current) {
      setTimeout(() => {
        resultsRef.current.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }, 120);
    }
  }, [result]);

  /* ==========================================================
     EXISTING TCGA ANALYSIS
  ========================================================== */

  const analyzeExistingPatient = async () => {
    const id = patientId.trim();

    if (!id) {
      setError(
        "Enter a TCGA patient identifier to continue."
      );
      setResult(null);
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_URL}/predict/${encodeURIComponent(id)}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Unable to analyze this TCGA patient."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err.message ||
          "Unable to reach the prediction server."
      );
    } finally {
      setLoading(false);
    }
  };

  /* ==========================================================
     NEW PATIENT ANALYSIS
  ========================================================== */

  const analyzeNewPatient = async () => {
    if (!newPatientId.trim()) {
      setError("Enter a patient ID.");
      return;
    }

    if (!newAge || Number(newAge) <= 0) {
      setError("Enter a valid age at diagnosis.");
      return;
    }

    if (!newStage.trim()) {
      setError("Enter the clinical/pathologic stage.");
      return;
    }

    if (!newGrade.trim()) {
      setError("Enter the tumor grade.");
      return;
    }

    if (!geneFile) {
      setError("Upload the gene expression CSV file.");
      return;
    }

    if (!mirnaFile) {
      setError("Upload the miRNA CSV file.");
      return;
    }

    if (!methylationFile) {
      setError("Upload the methylation CSV file.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const formData = new FormData();

      formData.append(
        "patient_id",
        newPatientId.trim()
      );

      /*
       * Frontend accepts age in YEARS.
       *
       * Backend/model expects TCGA-style
       * age_at_diagnosis in DAYS.
       */
      const ageInDays =
        Number(newAge) * 365.25;

      formData.append(
        "age_at_diagnosis",
        String(ageInDays)
      );

      formData.append(
        "pathologic_stage",
        newStage.trim()
      );

      formData.append(
        "tumor_grade",
        newGrade.trim()
      );

      formData.append(
        "gene_expression",
        geneFile
      );

      formData.append(
        "mirna",
        mirnaFile
      );

      formData.append(
        "methylation",
        methylationFile
      );

      const response = await fetch(
        `${API_URL}/predict/new`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Unable to analyze the new patient."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err.message ||
          "Unable to reach the prediction server."
      );
    } finally {
      setLoading(false);
    }
  };

  /* ==========================================================
     RESET NEW PATIENT FORM
  ========================================================== */

  const resetNewPatient = () => {
    setNewPatientId("");
    setNewAge("");
    setNewStage("");
    setNewGrade("");
    setGeneFile(null);
    setMirnaFile(null);
    setMethylationFile(null);
    setResult(null);
    setError("");
  };

  /* ==========================================================
     KEYBOARD HANDLER
  ========================================================== */

  const handleKeyDown = (event) => {
    if (event.key !== "Enter") return;

    if (mode === "existing") {
      analyzeExistingPatient();
    } else {
      analyzeNewPatient();
    }
  };

  /* ==========================================================
     MODE CHANGE
  ========================================================== */

  const changeMode = (newMode) => {
    setMode(newMode);
    setResult(null);
    setError("");
  };

  /* ==========================================================
     RESULT DATA
  ========================================================== */

  const profile =
    result?.Patient_Profile;

  const analysis =
    result?.Analysis_Results;

  const models =
    result?.Model_Details;

  const activeSubtype =
    matchSubtype(
      analysis?.PAM50_Subtype
    );

  const riskGroup =
    analysis?.Risk_Group;

  const riskScore =
    typeof analysis?.Risk_Score === "number"
      ? analysis.Risk_Score
      : Number(analysis?.Risk_Score);

  const isHighRisk =
    riskGroup === "High Risk";

  const validation =
    result?.Input_Validation;

  /* ==========================================================
     RENDER
  ========================================================== */

  return (
    <div className="app">

      {/* ======================================================
          HEADER
      ====================================================== */}

      <header className="site-header">

        <div className="brand">

          <svg
            className="brand-mark"
            viewBox="0 0 64 64"
            aria-hidden="true"
          >
            <circle
              cx="26"
              cy="24"
              r="16"
              fill="var(--hematoxylin)"
              opacity="0.85"
            />

            <circle
              cx="40"
              cy="24"
              r="16"
              fill="var(--eosin)"
              opacity="0.75"
            />

            <circle
              cx="33"
              cy="38"
              r="16"
              fill="var(--ink)"
              opacity="0.55"
            />
          </svg>

          <div className="brand-text">

            <span className="eyebrow">
              Computational oncology
            </span>

            <h1>
              Multi-Omics Breast Cancer Atlas
            </h1>

          </div>

        </div>

        <div className="header-actions">

          <div className="header-status">
            <span className="status-dot" />
            Prediction API
          </div>

          <div className="header-tag">
            Research preview
          </div>

        </div>

      </header>

      {/* ======================================================
          HERO
      ====================================================== */}

      <section className="hero">

        <div
          className="hero-nuclei"
          aria-hidden="true"
        >
          <svg
            viewBox="0 0 900 360"
            preserveAspectRatio="xMidYMid slice"
          >
            <defs>
              <filter id="nucleiBlur" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur stdDeviation="14" />
              </filter>
            </defs>
            <g filter="url(#nucleiBlur)">
              {NUCLEI.map((nucleus, index) => (
                <circle
                  key={index}
                  cx={nucleus.x}
                  cy={nucleus.y}
                  r={nucleus.r}
                  fill={nucleus.c}
                  opacity={nucleus.o}
                />
              ))}
            </g>
          </svg>
        </div>

        <div className="hero-copy">

          <span className="eyebrow eyebrow-light">
            Multi-omics prediction platform
          </span>

          <h2>
            {mode === "existing" ? (
              <>
                Read a tumor's molecular signature
              </>
            ) : (
              <>
                Analyze a new patient's molecular signature
              </>
            )}
          </h2>

          <p>
            {mode === "existing" ? (
              <>
                Explore an existing TCGA breast cancer
                case using PAM50 molecular subtype
                classification and Cox-based survival
                risk stratification.
              </>
            ) : (
              <>
                Upload standardized gene expression,
                miRNA and methylation profiles together
                with clinical information to generate
                research predictions.
              </>
            )}
          </p>

          <div className="hero-metrics">

            <div>
              <strong>72,541</strong>
              <span>Molecular features</span>
            </div>

            <div>
              <strong>500</strong>
              <span>Selected PAM50 features</span>
            </div>

            <div>
              <strong>5</strong>
              <span>PAM50 subtypes</span>
            </div>

          </div>

        </div>

        {/* ====================================================
            ANALYSIS INSTRUMENT
        ==================================================== */}

        <div className="instrument">

          {/* MODE SWITCH */}

          <div className="mode-switch">

            <button
              type="button"
              className={
                mode === "existing"
                  ? "mode-button active"
                  : "mode-button"
              }
              onClick={() =>
                changeMode("existing")
              }
              disabled={loading}
            >
              <span className="mode-icon">
                ◉
              </span>

              <span>
                Existing TCGA
              </span>
            </button>

            <button
              type="button"
              className={
                mode === "new"
                  ? "mode-button active"
                  : "mode-button"
              }
              onClick={() =>
                changeMode("new")
              }
              disabled={loading}
            >
              <span className="mode-icon">
                +
              </span>

              <span>
                New patient
              </span>
            </button>

          </div>

          {/* ==================================================
              EXISTING TCGA FORM
          ================================================== */}

          {mode === "existing" && (

            <div className="existing-form">

              <div className="form-heading">
                <div>
                  <span className="section-kicker">
                    TCGA lookup
                  </span>

                  <h3>
                    Analyze an existing case
                  </h3>
                </div>

                <span className="form-badge">
                  TCGA-BRCA
                </span>
              </div>

              <label htmlFor="patient-id">
                Patient identifier
              </label>

              <div className="instrument-row">

                <div className="input-with-icon">

                  <span className="input-icon">
                    #
                  </span>

                  <input
                    id="patient-id"
                    type="text"
                    value={patientId}
                    onChange={(event) =>
                      setPatientId(
                        event.target.value
                      )
                    }
                    onKeyDown={handleKeyDown}
                    placeholder="TCGA-XX-XXXX"
                    disabled={loading}
                    spellCheck={false}
                  />

                </div>

                <button
                  className="primary-button"
                  onClick={
                    analyzeExistingPatient
                  }
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <span className="spinner" />
                      Analyzing
                    </>
                  ) : (
                    <>Run analysis</>
                  )}
                </button>

              </div>

              <div className="hint-row">

                <span>
                  Example:
                  <strong>
                    TCGA-A2-A1FX
                  </strong>
                </span>

                <span>
                  PAM50 + Cox
                </span>

              </div>

            </div>

          )}

          {/* ==================================================
              NEW PATIENT FORM
          ================================================== */}

          {mode === "new" && (

            <div className="new-patient-form">

              <div className="form-heading">

                <div>
                  <span className="section-kicker">
                    New analysis
                  </span>

                  <h3>
                    Patient &amp; molecular data
                  </h3>
                </div>

                <span className="form-badge">
                  CSV input
                </span>

              </div>

              {/* PATIENT INFORMATION */}

              <div className="form-section">

                <div className="form-section-heading">
                  <span className="section-number">
                    01
                  </span>

                  <div>
                    <strong>
                      Patient information
                    </strong>

                    <small>
                      Clinical variables required by
                      the risk model
                    </small>
                  </div>
                </div>

                <div className="clinical-grid">

                  <div className="field-group full">

                    <label htmlFor="new-patient-id">
                      Patient ID
                    </label>

                    <input
                      id="new-patient-id"
                      type="text"
                      value={newPatientId}
                      onChange={(event) =>
                        setNewPatientId(
                          event.target.value
                        )
                      }
                      placeholder="e.g. PATIENT-001"
                      disabled={loading}
                      spellCheck={false}
                    />

                  </div>

                  <div className="field-group">

                    <label htmlFor="new-age">
                      Age at diagnosis
                    </label>

                    <div className="input-suffix">

                      <input
                        id="new-age"
                        type="number"
                        min="1"
                        max="120"
                        value={newAge}
                        onChange={(event) =>
                          setNewAge(
                            event.target.value
                          )
                        }
                        placeholder="61"
                        disabled={loading}
                      />

                      <span>
                        years
                      </span>

                    </div>

                  </div>

                  <div className="field-group">

                    <label htmlFor="new-stage">
                      Clinical / pathologic stage
                    </label>

                    <input
                      id="new-stage"
                      type="text"
                      list="stage-options"
                      value={newStage}
                      onChange={(event) =>
                        setNewStage(
                          event.target.value
                        )
                      }
                      placeholder="Stage IIIA"
                      disabled={loading}
                    />

                    <datalist id="stage-options">
                      {[
                        "I", "IA", "IB", "II", "IIA", "IIB",
                        "III", "IIIA", "IIIB", "IIIC", "IV", "X",
                      ].map((stage) => (
                        <option
                          key={stage}
                          value={`Stage ${stage}`}
                        />
                      ))}
                    </datalist>

                  </div>

                  <div className="field-group full">

                    <label htmlFor="new-grade">
                      Tumor grade
                    </label>

                    <input
                      id="new-grade"
                      type="text"
                      value={newGrade}
                      onChange={(event) =>
                        setNewGrade(
                          event.target.value
                        )
                      }
                      placeholder="Grade 2"
                      disabled={loading}
                    />

                  </div>

                </div>

              </div>

              {/* OMICS UPLOADS */}

              <div className="form-section">

                <div className="form-section-heading">

                  <span className="section-number">
                    02
                  </span>

                  <div>
                    <strong>
                      Multi-omics data
                    </strong>

                    <small>
                      Upload all three standardized
                      molecular profiles
                    </small>
                  </div>

                </div>

                <div className="upload-grid">

                  <FileUpload
                    label="Gene expression"
                    description="60,660 gene features"
                    icon="DNA"
                    file={geneFile}
                    setFile={setGeneFile}
                    disabled={loading}
                  />

                  <FileUpload
                    label="miRNA"
                    description="1,881 miRNA features"
                    icon="RNA"
                    file={mirnaFile}
                    setFile={setMirnaFile}
                    disabled={loading}
                  />

                  <FileUpload
                    label="Methylation"
                    description="10,000 methylation features"
                    icon="M"
                    file={methylationFile}
                    setFile={setMethylationFile}
                    disabled={loading}
                  />

                </div>

                <div className="upload-note">

                  <span className="info-icon">
                    i
                  </span>

                  <div>
                    <strong>
                      Required format
                    </strong>

                    <span>
                      CSV files containing
                      <code>feature_id,value</code>
                      with the same feature
                      representation used during
                      model training.
                    </span>
                  </div>

                </div>

              </div>

              {/* ACTIONS */}

              <div className="new-patient-actions">

                <button
                  type="button"
                  className="secondary-button"
                  onClick={resetNewPatient}
                  disabled={loading}
                >
                  Reset
                </button>

                <button
                  type="button"
                  className="primary-button large"
                  onClick={analyzeNewPatient}
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <span className="spinner" />
                      Processing multi-omics data
                    </>
                  ) : (
                    <>Analyze new patient</>
                  )}
                </button>

              </div>

            </div>

          )}

          {/* ERROR */}

          {error && (

            <div
              className="error-message"
              role="alert"
            >

              <div className="error-icon">
                !
              </div>

              <div>
                <strong>
                  Analysis could not be completed
                </strong>

                <p>
                  {error}
                </p>
              </div>

              <button
                type="button"
                onClick={() =>
                  setError("")
                }
                aria-label="Dismiss error"
              >
                ×
              </button>

            </div>

          )}

        </div>

      </section>

      {/* CHROMOSOME DIVIDER */}

      <div
        className="ideogram"
        aria-hidden="true"
      />

      {/* ======================================================
          RESULTS
      ====================================================== */}

      <main
        className="container"
        ref={resultsRef}
      >

        {!result && !loading && (

          <section className="empty-state">

            <div className="empty-icon">
              ✦
            </div>

            <span className="section-kicker">
              Analysis workspace
            </span>

            <h3>
              Your molecular report will appear here
            </h3>

            <p>
              Run an existing TCGA analysis or upload
              a new patient's standardized multi-omics
              profiles to generate the report.
            </p>

            <div className="empty-features">

              <span>
                PAM50 subtype
              </span>

              <span>
                Cox risk score
              </span>

              <span>
                Input validation
              </span>

            </div>

          </section>

        )}

        {loading && (

          <section className="processing-card">

            <div className="processing-spinner">
              <span />
            </div>

            <div>
              <span className="section-kicker">
                Computing
              </span>

              <h3>
                Processing molecular profile
              </h3>

              <p>
                Applying preprocessing, feature
                selection and trained prediction
                pipelines.
              </p>
            </div>

          </section>

        )}

        {result && (

          <div className="results">

            {/* =================================================
                REPORT HEADER
            ================================================= */}

            <section className="report-intro">

              <div>

                <span className="section-kicker">
                  Analysis report
                </span>

                <h2>
                  Multi-omics prediction results
                </h2>

                <p>
                  Computational characterization of
                  the submitted breast cancer profile.
                </p>

              </div>

              <div className="report-id">

                <span>
                  Patient
                </span>

                <strong>
                  {result.Patient_ID}
                </strong>

              </div>

            </section>

            {/* =================================================
                PATIENT PROFILE
            ================================================= */}

            <section className="report-card">

              <header className="report-head">

                <div>
                  <span className="eyebrow">
                    Specimen label
                  </span>

                  <h3>
                    Patient profile
                  </h3>
                </div>

              </header>

              <div className="profile-grid">

                <Field
                  label="Patient ID"
                  value={result.Patient_ID}
                  mono
                />

                <Field
                  label="Age at diagnosis"
                  value={formatAge(
                    profile?.Age_at_Diagnosis
                  )}
                />

                <Field
                  label="Gender"
                  value={profile?.Gender}
                  capitalize
                />

                <Field
                  label="Clinical stage"
                  value={profile?.Clinical_Stage}
                />

                <Field
                  label="Tumor grade"
                  value={profile?.Tumor_Grade}
                />

                <Field
                  label="Sample type"
                  value={profile?.Sample_Type}
                />

                <Field
                  label="Tissue type"
                  value={profile?.Tissue_Type}
                />

                <Field
                  label="Specimen type"
                  value={profile?.Specimen_Type}
                />

              </div>

            </section>

            {/* =================================================
                ANALYSIS RESULTS
            ================================================= */}

            <section className="report-card results-card">

              <header className="report-head">

                <div>
                  <span className="eyebrow">
                    Model readout
                  </span>

                  <h3>
                    Analysis results
                  </h3>
                </div>

              </header>

              <div className="readout-grid">

                {/* PAM50 */}

                <div className="result-panel subtype-panel">

                  <div className="result-panel-top">

                    <span className="result-label">
                      Intrinsic molecular subtype
                    </span>

                    <span className="result-tag">
                      PAM50
                    </span>

                  </div>

                  <div
                    className="subtype-value"
                    style={{
                      color:
                        activeSubtype?.color ??
                        "var(--ink)",
                    }}
                  >
                    {analysis?.PAM50_Subtype ??
                      "—"}
                  </div>

                  <p className="result-description">
                    Molecular classification based on
                    the tumor's multi-omics signature.
                  </p>

                  <div className="subtype-legend">

                    {SUBTYPES.map((subtype) => (

                      <div
                        key={subtype.key}
                        className={
                          activeSubtype?.key ===
                          subtype.key
                            ? "subtype-item active"
                            : "subtype-item"
                        }
                      >

                        <span
                          className="dot"
                          style={{
                            background:
                              subtype.color,
                          }}
                        />

                        <span>
                          {subtype.label}
                        </span>

                        {activeSubtype?.key ===
                          subtype.key && (
                          <span className="current-mark">
                            Current
                          </span>
                        )}

                      </div>

                    ))}

                  </div>

                </div>

                {/* RISK */}

                <div className="result-panel risk-panel">

                  <div className="result-panel-top">

                    <span className="result-label">
                      Cox risk assessment
                    </span>

                    <span className="result-tag">
                      Survival model
                    </span>

                  </div>

                  <div className="risk-score">
                    {Number.isFinite(riskScore)
                      ? riskScore.toFixed(4)
                      : "—"}
                  </div>

                  <span className="result-sub">
                    Relative risk score
                  </span>

                  <div className="risk-threshold">

                    <div className="threshold-track">

                      <div
                        className={
                          isHighRisk
                            ? "threshold-half low"
                            : "threshold-half low selected"
                        }
                      >
                        <span>
                          Low risk
                        </span>
                      </div>

                      <div
                        className={
                          isHighRisk
                            ? "threshold-half high selected"
                            : "threshold-half high"
                        }
                      >
                        <span>
                          High risk
                        </span>
                      </div>

                      <div className="threshold-line">
                        <span>
                          cutoff
                        </span>
                      </div>

                      <div
                        className={
                          isHighRisk
                            ? "threshold-marker high"
                            : "threshold-marker low"
                        }
                        style={{
                          left: isHighRisk ? "76%" : "24%",
                        }}
                      />

                    </div>

                  </div>

                  <div className="risk-result-row">

                    <div>
                      <span className="cutoff-label">
                        Model cutoff
                      </span>

                      <strong>
                        {Number(
                          analysis?.Risk_Cutoff ??
                            MODEL_RISK_CUTOFF
                        ).toFixed(4)}
                      </strong>
                    </div>

                    <div
                      className={
                        isHighRisk
                          ? "risk-chip high"
                          : "risk-chip low"
                      }
                    >
                      <span className="risk-chip-dot" />
                      {riskGroup ??
                        "Unknown"}
                    </div>

                  </div>

                  <p className="result-description">
                    The Cox model produces a relative
                    risk score. The displayed risk group
                    is determined using the predefined
                    model cutoff.
                  </p>

                </div>

              </div>

            </section>

            {/* =================================================
                INTERPRETATION
            ================================================= */}

            <section className="interpretation-card">

              <div className="interpretation-icon">
                ✦
              </div>

              <div>

                <span className="section-kicker">
                  Result interpretation
                </span>

                <h3>
                  What do these results mean?
                </h3>

                <div className="interpretation-grid">

                  <div>

                    <strong>
                      PAM50 subtype
                    </strong>

                    <p>
                      The PAM50 classifier assigns the
                      molecular profile to one of five
                      intrinsic breast cancer subtypes.
                    </p>

                  </div>

                  <div>

                    <strong>
                      Cox risk group
                    </strong>

                    <p>
                      The survival model converts the
                      multi-omics profile into a relative
                      risk score and classifies it using
                      the model's predefined cutoff.
                    </p>

                  </div>

                </div>

                <div className="interpretation-note">
                  <span>Research context</span>
                  These outputs are computational predictions
                  from the trained project models and should
                  not be interpreted as a clinical diagnosis
                  or treatment recommendation.
                </div>

              </div>

            </section>

            {/* =================================================
                INPUT VALIDATION
            ================================================= */}

            {validation && (

              <section className="report-card">

                <header className="report-head">

                  <div>
                    <span className="eyebrow">
                      Upload verification
                    </span>

                    <h3>
                      Input validation
                    </h3>
                  </div>

                  <span className="validation-status">
                    <span className="status-dot" />
                    {validation.valid
                      ? "Validated"
                      : "Attention required"}
                  </span>

                </header>

                <div className="validation-grid">

                  <ValidationMetric
                    label="Expected features"
                    value={
                      validation.expected_pam50_features
                    }
                  />

                  <ValidationMetric
                    label="Uploaded features"
                    value={
                      validation.uploaded_features
                    }
                  />

                  <ValidationMetric
                    label="Missing features"
                    value={
                      validation.missing_features
                    }
                    positive={
                      validation.missing_features ===
                      0
                    }
                  />

                  <ValidationMetric
                    label="Extra features"
                    value={
                      validation.extra_features
                    }
                    positive={
                      validation.extra_features ===
                      0
                    }
                  />

                </div>

                {validation.valid && (

                  <div className="validation-success">

                    <span>
                      ✓
                    </span>

                    <div>
                      <strong>
                        Multi-omics input passed
                        validation
                      </strong>

                      <p>
                        All expected PAM50 feature
                        identifiers were present and
                        no unexpected features were
                        detected.
                      </p>
                    </div>

                  </div>

                )}

              </section>

            )}

            {/* =================================================
                MODEL METHODOLOGY
            ================================================= */}

            <section className="report-card">

              <header className="report-head">

                <div>
                  <span className="eyebrow">
                    Pipelines
                  </span>

                  <h3>
                    Model methodology
                  </h3>
                </div>

              </header>

              <div className="model-grid">

                <PipelineCard
                  title="Survival risk model"
                  subtitle="PCA → Cox"
                  steps={
                    models?.Risk_Model
                  }
                />

                <PipelineCard
                  title="PAM50 subtype model"
                  subtitle="Feature selection → Logistic Regression"
                  steps={
                    models?.PAM50_Model
                  }
                />

              </div>

              <div className="method-flow">

                <div className="flow-step">
                  <span>01</span>
                  <strong>
                    Multi-omics
                  </strong>
                  <small>
                    Gene expression, miRNA,
                    methylation &amp; clinical data
                  </small>
                </div>

                <div className="flow-arrow">
                  →
                </div>

                <div className="flow-step">
                  <span>02</span>
                  <strong>
                    Preprocessing
                  </strong>
                  <small>
                    Imputation, scaling and
                    feature filtering
                  </small>
                </div>

                <div className="flow-arrow">
                  →
                </div>

                <div className="flow-step">
                  <span>03</span>
                  <strong>
                    ML models
                  </strong>
                  <small>
                    PAM50 classification and
                    Cox risk stratification
                  </small>
                </div>

              </div>

            </section>

            {/* =================================================
                DISCLAIMER
            ================================================= */}

            <div className="disclaimer">

              <div className="disclaimer-icon">
                !
              </div>

              <div>

                <strong>
                  Research and educational use
                </strong>

                <p>
                  This application is a research
                  demonstration of multi-omics machine
                  learning. Predictions are not intended
                  for clinical diagnosis, prognosis or
                  treatment decisions.
                </p>

              </div>

            </div>

          </div>

        )}

      </main>

      {/* ======================================================
          FOOTER
      ====================================================== */}

      <footer className="site-footer">

        <div className="footer-inner">

          <div>

            <strong>
              Multi-Omics Breast Cancer Atlas
            </strong>

            <span>
              Computational oncology research project
            </span>

          </div>

          <div className="footer-meta">

            <span>
              TCGA-BRCA
            </span>

            <span>
              PAM50
            </span>

            <span>
              PCA · Cox
            </span>

          </div>

        </div>

      </footer>

    </div>
  );
}

/* ============================================================
   FILE UPLOAD COMPONENT
============================================================ */

function FileUpload({
  label,
  description,
  icon,
  file,
  setFile,
  disabled,
}) {
  const [dragging, setDragging] =
    useState(false);

  const handleFile = (selectedFile) => {
    if (!selectedFile) return;

    if (
      !selectedFile.name
        .toLowerCase()
        .endsWith(".csv")
    ) {
      return;
    }

    setFile(selectedFile);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragging(false);

    const selectedFile =
      event.dataTransfer.files?.[0];

    handleFile(selectedFile);
  };

  return (
    <div
      className={
        dragging
          ? "upload-card dragging"
          : file
          ? "upload-card selected"
          : "upload-card"
      }
      onDragOver={(event) => {
        event.preventDefault();

        if (!disabled) {
          setDragging(true);
        }
      }}
      onDragLeave={() =>
        setDragging(false)
      }
      onDrop={handleDrop}
    >

      <div className="upload-card-header">

        <div className="upload-icon">
          {icon}
        </div>

        <div>

          <strong>
            {label}
          </strong>

          <span>
            {description}
          </span>

        </div>

        {file && (
          <span className="file-check">
            ✓
          </span>
        )}

      </div>

      <label className="file-select">

        <input
          type="file"
          accept=".csv,text/csv"
          disabled={disabled}
          onChange={(event) => {
            const selectedFile =
              event.target.files?.[0] ||
              null;

            handleFile(selectedFile);
          }}
        />

        <span>
          {file
            ? "Replace CSV"
            : "Choose CSV file"}
        </span>

      </label>

      {file ? (

        <div className="selected-file">

          <span className="selected-file-icon">
            ✓
          </span>

          <div>

            <strong>
              {file.name}
            </strong>

            <span>
              {formatFileSize(file.size)}
            </span>

          </div>

        </div>

      ) : (

        <span className="upload-hint">
          or drag &amp; drop your CSV here
        </span>

      )}

    </div>
  );
}

/* ============================================================
   PROFILE FIELD
============================================================ */

function Field({
  label,
  value,
  mono,
  capitalize,
}) {
  return (
    <div className="profile-item">

      <span>
        {label}
      </span>

      <strong
        className={`
          ${mono ? "mono" : ""}
          ${capitalize ? "capitalize" : ""}
        `}
      >
        {value ??
          "Not reported"}
      </strong>

    </div>
  );
}

/* ============================================================
   VALIDATION METRIC
============================================================ */

function ValidationMetric({
  label,
  value,
  positive,
}) {
  return (
    <div className="validation-metric">

      <span>
        {label}
      </span>

      <strong
        className={
          positive
            ? "positive"
            : ""
        }
      >
        {value}
      </strong>

    </div>
  );
}

/* ============================================================
   PIPELINE CARD
============================================================ */

function PipelineCard({
  title,
  subtitle,
  steps,
}) {
  return (
    <div className="model-card">

      <div className="model-card-header">

        <div>

          <div className="model-title">
            {title}
          </div>

          <span className="model-subtitle">
            {subtitle}
          </span>

        </div>

        <span className="model-symbol">
          ML
        </span>

      </div>

      <div className="pipeline">

        {steps?.map(
          (step, index) => (

            <div
              className="pipeline-step"
              key={index}
            >

              <div className="step-number">
                {index + 1}
              </div>

              <div className="step-content">
                {step}
              </div>

            </div>

          )
        )}

      </div>

    </div>
  );
}

/* ============================================================
   HERO BACKGROUND NUCLEI
============================================================ */

const NUCLEI = [
  {
    x: 60,
    y: 60,
    r: 26,
    c: "#F1D9E0",
    o: 0.22,
  },
  {
    x: 160,
    y: 140,
    r: 16,
    c: "#E48CA6",
    o: 0.3,
  },
  {
    x: 260,
    y: 50,
    r: 12,
    c: "#F1D9E0",
    o: 0.18,
  },
  {
    x: 340,
    y: 170,
    r: 30,
    c: "#9A6FC0",
    o: 0.22,
  },
  {
    x: 430,
    y: 80,
    r: 14,
    c: "#E48CA6",
    o: 0.26,
  },
  {
    x: 520,
    y: 200,
    r: 21,
    c: "#F1D9E0",
    o: 0.2,
  },
  {
    x: 600,
    y: 60,
    r: 17,
    c: "#9A6FC0",
    o: 0.24,
  },
  {
    x: 690,
    y: 160,
    r: 26,
    c: "#E48CA6",
    o: 0.2,
  },
  {
    x: 780,
    y: 70,
    r: 13,
    c: "#F1D9E0",
    o: 0.24,
  },
  {
    x: 840,
    y: 220,
    r: 19,
    c: "#9A6FC0",
    o: 0.18,
  },
  {
    x: 120,
    y: 260,
    r: 14,
    c: "#E48CA6",
    o: 0.18,
  },
  {
    x: 480,
    y: 300,
    r: 23,
    c: "#F1D9E0",
    o: 0.16,
  },
  {
    x: 720,
    y: 300,
    r: 17,
    c: "#9A6FC0",
    o: 0.2,
  },
];

export default App;