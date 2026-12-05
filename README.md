# WHO ICD-10 Mapping & Multicenter Hospital Descriptive Analysis

A reproducible Python pipeline that harmonizes hospital admission diagnoses to the **WHO ICD-10 (2019)** international classification and generates publication-ready **Table 1 descriptive statistics** (formatted Excel + CSV) and **600 DPI multi-hospital figures** (PNG + PDF).

## Overview

- **Cohort Size:** 41,000 inpatient admissions across 6 tertiary hospitals (2026-01-01 to 2026-12-31)
- **WHO ICD-10 (2019) Mapping:** 100% match rate across all 41,000 records, supporting both:
  - Direct ICD-10-CM to WHO ICD-10 (2019) harmonization (e.g., `A91` → `A97.2` Severe Dengue, `I50.23` → `I50.0` Congestive heart failure)
  - Automatic TF-IDF cosine similarity fallback for free-text diagnosis columns
- **Outputs:**
  - Formatted multi-sheet Excel workbook (`Table_1_Six_Hospital_Descriptive_Statistics.xlsx`)
  - CSV summary table (`Table_1_Six_Hospital_Descriptive_Statistics.csv`)
  - Five 600 DPI publication-ready figures (`PNG` + `PDF`):
    1. Top 10 WHO ICD-10 Diagnoses
    2. Top 10 WHO ICD-10 Diagnostic Groups / Blocks
    3. Distribution by WHO ICD-10 Chapter
    4. Clinical Departments
    5. Leading Diagnoses Among In-Hospital Deaths
  - Enriched master dataset (`Master_Six_Hospital_WHO_ICD10_Dataset.csv` & `.xlsx`)

## Repository Structure

```text
who-icd10-multicenter-descriptive-analysis/
├── data/
│   ├── patients-v3.csv          # Multicenter inpatient dataset (N = 41,000)
│   └── who_icd10.csv            # WHO ICD-10 Version 2019 classification database
├── src/
│   └── who_icd10_descriptive_analysis.py
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## Installation

```bash
git clone https://github.com/<your-username>/who-icd10-multicenter-descriptive-analysis.git
cd who-icd10-multicenter-descriptive-analysis
pip install -r requirements.txt
```

## Usage

Run directly from the repository root (uses `data/patients-v3.csv` and `data/who_icd10.csv` by default):

```bash
python src/who_icd10_descriptive_analysis.py
```

Or specify custom paths via command-line arguments:

```bash
python src/who_icd10_descriptive_analysis.py   --patients data/patients-v3.csv   --icd10 data/who_icd10.csv   --output outputs
```

## Key Summary Statistics (N = 41,000)

| Metric | Overall Value |
| :--- | :---: |
| Total Admissions | 41,000 |
| Age, Mean (SD) | 57.0 (17.8) years |
| Sex (Male) | 21,285 (51.9%) |
| Length of Stay, Median (IQR) | 23.0 (14.0–36.0) days |
| ICU Admission | 8,615 (21.0%) |
| In-Hospital Mortality | 2,260 (5.51%) |
| 30-Day Readmission | 4,566 (11.1%) |
| Leading WHO ICD-10 Chapter | Chapter IX: Circulatory system (21.9%) |
| Leading Mortality Diagnosis | `J18.9` Pneumonia, unspecified (11.2% of deaths) |

## License

MIT License. See `LICENSE` for details.
