"""Create the three CSVs for testing 'New patient' mode from one TCGA patient.
Run from the project root:  python make_sample_files.py
"""
import pandas as pd

PATIENT = "TCGA-A2-A1FX"


def export(path, out_name, nrows=None, tumour_only=False):
    header = pd.read_csv(path, sep="\t", nrows=0).columns
    matches = [c for c in header[1:] if c.startswith(PATIENT)
               and (not tumour_only or "-01" in c)]
    if not matches:
        raise SystemExit(f"{PATIENT} not found in {path}")
    data = pd.read_csv(path, sep="\t", nrows=nrows,
                       usecols=[header[0], matches[0]])
    data = data[[header[0], matches[0]]]
    data.columns = ["feature_id", "value"]
    data.to_csv(out_name, index=False)
    print("Saved", out_name, len(data))


export("data/TCGA-BRCA.gene_expression.tsv", "sample_gene.csv")
export("data/TCGA-BRCA.mirna.tsv", "sample_mirna.csv")
export("data/TCGA-BRCA.methylation450.tsv.gz", "sample_methylation.csv",
       nrows=10000, tumour_only=True)