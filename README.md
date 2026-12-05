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

## Table 1. Characteristics of Patients Across Six Hospitals (N = 41,000)

| Characteristic | Category | Overall | Apex Tertiary Medical Center | National Specialist & Trauma Hospital | Beacon Regional Referral Hospital | Harborview Teaching Hospital | Valley General & Specialty Hospital | Crestwood Medical & Surgical Center |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Admission records** | Total admissions | 41,000 | 10,000 | 10,000 | 6,500 | 6,500 | 4,000 | 4,000 |
| **Age group** | <18 | 626 (1.5%) | 136 (1.4%) | 159 (1.6%) | 98 (1.5%) | 112 (1.7%) | 53 (1.3%) | 68 (1.7%) |
| **Age group** | 18–29 | 1,926 (4.7%) | 446 (4.5%) | 475 (4.8%) | 317 (4.9%) | 269 (4.1%) | 213 (5.3%) | 206 (5.2%) |
| **Age group** | 30–44 | 7,278 (17.8%) | 1,773 (17.7%) | 1,814 (18.1%) | 1,145 (17.6%) | 1,130 (17.4%) | 713 (17.8%) | 703 (17.6%) |
| **Age group** | 45–59 | 12,879 (31.4%) | 3,146 (31.5%) | 3,121 (31.2%) | 2,095 (32.2%) | 2,077 (32.0%) | 1,228 (30.7%) | 1,212 (30.3%) |
| **Age group** | ≥60 | 18,291 (44.6%) | 4,499 (45.0%) | 4,431 (44.3%) | 2,845 (43.8%) | 2,912 (44.8%) | 1,793 (44.8%) | 1,811 (45.3%) |
| **Sex** | Male | 21,285 (51.9%) | 5,246 (52.5%) | 5,176 (51.8%) | 3,379 (52.0%) | 3,434 (52.8%) | 2,038 (51.0%) | 2,012 (50.3%) |
| **Sex** | Female | 19,715 (48.1%) | 4,754 (47.5%) | 4,824 (48.2%) | 3,121 (48.0%) | 3,066 (47.2%) | 1,962 (49.0%) | 1,988 (49.7%) |
| **Department** | Cardiology | 8,186 (20.0%) | 2,013 (20.1%) | 1,956 (19.6%) | 1,308 (20.1%) | 1,319 (20.3%) | 789 (19.7%) | 801 (20.0%) |
| **Department** | Internal Medicine | 13,202 (32.2%) | 3,269 (32.7%) | 3,262 (32.6%) | 2,066 (31.8%) | 2,040 (31.4%) | 1,286 (32.1%) | 1,279 (32.0%) |
| **Department** | Nephrology & Critical Care | 4,871 (11.9%) | 1,127 (11.3%) | 1,225 (12.2%) | 765 (11.8%) | 825 (12.7%) | 481 (12.0%) | 448 (11.2%) |
| **Department** | Pulmonology | 7,399 (18.0%) | 1,789 (17.9%) | 1,819 (18.2%) | 1,167 (18.0%) | 1,151 (17.7%) | 721 (18.0%) | 752 (18.8%) |
| **Department** | Surgery & Trauma | 7,342 (17.9%) | 1,802 (18.0%) | 1,738 (17.4%) | 1,194 (18.4%) | 1,165 (17.9%) | 723 (18.1%) | 720 (18.0%) |
| **ICU admitted** | Yes | 8,615 (21.0%) | 2,082 (20.8%) | 2,104 (21.0%) | 1,362 (21.0%) | 1,422 (21.9%) | 822 (20.6%) | 823 (20.6%) |
| **ICU admitted** | No | 32,385 (79.0%) | 7,918 (79.2%) | 7,896 (79.0%) | 5,138 (79.0%) | 5,078 (78.1%) | 3,178 (79.5%) | 3,177 (79.4%) |
| **Discharge outcome** | Against Medical Advice | 1,176 (2.9%) | 304 (3.0%) | 289 (2.9%) | 176 (2.7%) | 180 (2.8%) | 115 (2.9%) | 112 (2.8%) |
| **Discharge outcome** | Died | 2,260 (5.5%) | 555 (5.5%) | 517 (5.2%) | 357 (5.5%) | 381 (5.9%) | 233 (5.8%) | 217 (5.4%) |
| **Discharge outcome** | Discharged Home | 34,111 (83.2%) | 8,296 (83.0%) | 8,343 (83.4%) | 5,418 (83.4%) | 5,404 (83.1%) | 3,327 (83.2%) | 3,323 (83.1%) |
| **Discharge outcome** | Transferred / Referred | 3,453 (8.4%) | 845 (8.4%) | 851 (8.5%) | 549 (8.4%) | 535 (8.2%) | 325 (8.1%) | 348 (8.7%) |
| **In-hospital mortality** | Yes | 2,260 (5.5%) | 555 (5.5%) | 517 (5.2%) | 357 (5.5%) | 381 (5.9%) | 233 (5.8%) | 217 (5.4%) |
| **In-hospital mortality** | No | 38,740 (94.5%) | 9,445 (94.5%) | 9,483 (94.8%) | 6,143 (94.5%) | 6,119 (94.1%) | 3,767 (94.2%) | 3,783 (94.6%) |
| **30-day readmission** | Yes | 4,566 (11.1%) | 1,108 (11.1%) | 1,091 (10.9%) | 740 (11.4%) | 713 (11.0%) | 447 (11.2%) | 467 (11.7%) |
| **30-day readmission** | No | 36,434 (88.9%) | 8,892 (88.9%) | 8,909 (89.1%) | 5,760 (88.6%) | 5,787 (89.0%) | 3,553 (88.8%) | 3,533 (88.3%) |
| **WHO ICD-10 Chapter** | I. Certain infectious and parasitic diseases | 4,991 (12.2%) | 1,202 (12.0%) | 1,259 (12.6%) | 803 (12.4%) | 744 (11.4%) | 482 (12.1%) | 501 (12.5%) |
| **WHO ICD-10 Chapter** | II. Neoplasms | 2,717 (6.6%) | 674 (6.7%) | 662 (6.6%) | 440 (6.8%) | 411 (6.3%) | 262 (6.5%) | 268 (6.7%) |
| **WHO ICD-10 Chapter** | IV. Endocrine, nutritional and metabolic diseases | 5,055 (12.3%) | 1,274 (12.7%) | 1,193 (11.9%) | 802 (12.3%) | 801 (12.3%) | 496 (12.4%) | 489 (12.2%) |
| **WHO ICD-10 Chapter** | IX. Diseases of the circulatory system | 8,981 (21.9%) | 2,139 (21.4%) | 2,146 (21.5%) | 1,459 (22.4%) | 1,452 (22.3%) | 897 (22.4%) | 888 (22.2%) |
| **WHO ICD-10 Chapter** | X. Diseases of the respiratory system | 6,945 (16.9%) | 1,647 (16.5%) | 1,747 (17.5%) | 1,089 (16.8%) | 1,122 (17.3%) | 649 (16.2%) | 691 (17.3%) |
| **WHO ICD-10 Chapter** | XI. Diseases of the digestive system | 6,297 (15.4%) | 1,540 (15.4%) | 1,546 (15.5%) | 991 (15.2%) | 994 (15.3%) | 621 (15.5%) | 605 (15.1%) |
| **WHO ICD-10 Chapter** | XIV. Diseases of the genitourinary system | 1,858 (4.5%) | 417 (4.2%) | 489 (4.9%) | 270 (4.2%) | 312 (4.8%) | 183 (4.6%) | 187 (4.7%) |
| **WHO ICD-10 Chapter** | XIX. Injury, poisoning and certain other consequences of external causes | 4,156 (10.1%) | 1,107 (11.1%) | 958 (9.6%) | 646 (9.9%) | 664 (10.2%) | 410 (10.2%) | 371 (9.3%) |
| **Age (years)** | Mean (SD) \| Median (IQR) | 57.0 (17.8) \| 57.0 (45.0–69.0) | 57.2 (17.7) \| 57.0 (45.0–69.0) | 57.0 (18.0) \| 57.0 (45.0–69.0) | 56.7 (17.6) \| 57.0 (45.0–69.0) | 57.1 (17.6) \| 57.0 (45.0–69.0) | 57.1 (18.0) \| 57.0 (45.0–69.0) | 57.0 (18.2) \| 57.0 (45.0–69.0) |
| **Length of stay (days)** | Mean (SD) \| Median (IQR) | 27.2 (18.8) \| 23.0 (14.0–36.0) | 26.5 (18.4) \| 22.0 (13.0–35.0) | 26.4 (18.5) \| 22.0 (13.0–35.0) | 27.7 (19.0) \| 23.0 (14.0–37.0) | 27.5 (18.7) \| 23.0 (14.0–36.0) | 28.1 (19.2) \| 23.0 (14.0–37.2) | 28.6 (19.7) \| 24.5 (14.0–38.0) |
| **Comorbidity count** | Mean (SD) \| Median (IQR) | 2.8 (1.5) \| 3.0 (2.0–4.0) | 2.8 (1.5) \| 3.0 (2.0–4.0) | 2.8 (1.5) \| 3.0 (2.0–4.0) | 2.8 (1.5) \| 3.0 (2.0–4.0) | 2.8 (1.4) \| 3.0 (2.0–4.0) | 2.8 (1.5) \| 3.0 (2.0–4.0) | 2.8 (1.4) \| 3.0 (2.0–4.0) |
| **Charlson index** | Mean (SD) \| Median (IQR) | 2.6 (1.9) \| 2.0 (1.0–4.0) | 2.7 (1.9) \| 2.0 (1.0–4.0) | 2.6 (1.9) \| 2.0 (1.0–4.0) | 2.6 (1.9) \| 2.0 (1.0–4.0) | 2.6 (1.9) \| 2.0 (1.0–4.0) | 2.7 (1.9) \| 2.0 (1.0–4.0) | 2.7 (1.9) \| 2.0 (1.0–4.0) |
| **Systolic BP (mmHg)** | Mean (SD) \| Median (IQR) | 123.0 (22.0) \| 123.0 (108.0–138.0) | 123.2 (22.0) \| 123.0 (108.0–138.0) | 122.9 (22.0) \| 123.0 (108.0–138.0) | 122.8 (22.0) \| 123.0 (108.0–137.0) | 123.0 (22.1) \| 123.0 (108.0–138.0) | 123.2 (22.0) \| 123.0 (108.0–138.0) | 122.8 (22.0) \| 123.0 (108.0–138.0) |
| **Heart rate (bpm)** | Mean (SD) \| Median (IQR) | 90.1 (17.9) \| 90.0 (78.0–102.0) | 90.0 (17.9) \| 90.0 (78.0–102.0) | 90.1 (18.1) \| 90.0 (78.0–102.0) | 90.0 (17.8) \| 90.0 (78.0–102.0) | 90.1 (17.9) \| 90.0 (78.0–102.0) | 90.3 (18.0) \| 91.0 (78.0–103.0) | 90.1 (18.0) \| 90.0 (78.0–102.0) |
| **GCS score** | Mean (SD) \| Median (IQR) | 13.7 (1.5) \| 14.0 (13.0–15.0) | 13.7 (1.5) \| 14.0 (13.0–15.0) | 13.7 (1.5) \| 14.0 (13.0–15.0) | 13.7 (1.6) \| 14.0 (13.0–15.0) | 13.7 (1.5) \| 14.0 (13.0–15.0) | 13.7 (1.5) \| 14.0 (13.0–15.0) | 13.7 (1.5) \| 14.0 (13.0–15.0) |
| **Serum creatinine (mg/dL)** | Mean (SD) \| Median (IQR) | 1.4 (0.8) \| 1.2 (0.8–1.7) | 1.4 (0.8) \| 1.2 (0.8–1.7) | 1.4 (0.8) \| 1.2 (0.8–1.7) | 1.4 (0.8) \| 1.2 (0.8–1.7) | 1.3 (0.8) \| 1.1 (0.8–1.7) | 1.4 (0.8) \| 1.1 (0.8–1.7) | 1.4 (0.8) \| 1.2 (0.8–1.7) |
| **Hemoglobin (g/dL)** | Mean (SD) \| Median (IQR) | 11.6 (2.2) \| 11.6 (10.1–13.1) | 11.6 (2.2) \| 11.6 (10.2–13.1) | 11.6 (2.2) \| 11.6 (10.1–13.1) | 11.6 (2.2) \| 11.5 (10.2–13.1) | 11.6 (2.2) \| 11.6 (10.1–13.1) | 11.6 (2.2) \| 11.7 (10.2–13.1) | 11.6 (2.2) \| 11.7 (10.1–13.1) |
| **WBC (10^9/L)** | Mean (SD) \| Median (IQR) | 10.2 (4.8) \| 9.2 (6.8–12.5) | 10.1 (4.7) \| 9.1 (6.8–12.3) | 10.2 (4.7) \| 9.2 (6.8–12.5) | 10.2 (4.9) \| 9.2 (6.8–12.6) | 10.2 (4.8) \| 9.2 (6.8–12.5) | 10.2 (4.9) \| 9.1 (6.7–12.6) | 10.1 (4.8) \| 9.2 (6.7–12.4) |
| **Total cost (USD)** | Mean (SD) \| Median (IQR) | 16543.9 (15972.2) \| 11766.2 (6634.0–20589.6) | 15990.5 (15167.5) \| 11377.1 (6554.4–19958.4) | 16129.8 (15729.5) \| 11290.0 (6436.0–20103.8) | 16815.0 (16198.4) \| 12042.9 (6735.4–21030.5) | 16911.8 (16238.1) \| 12087.0 (6839.1–21088.5) | 17012.6 (16182.3) \| 11924.9 (6842.6–21172.0) | 17455.2 (17384.6) \| 12625.8 (6816.9–20806.7) |

![Figure 1](Figure_1_WHO_ICD10_Diagnoses.png)
<img width="1653" height="1009" alt="image" src="https://github.com/user-attachments/assets/69a6c316-3a6d-4133-b92c-662ca89bbc89" />

![Figure 2](Figure_2_WHO_ICD10_Groups.png)
<img width="9600" height="9360" alt="Figure_1_WHO_ICD10_Diagnoses" src="https://github.com/user-attachments/assets/f5b31c0a-ae96-4c19-a9a1-8e351c767eba" />

![Figure 3](Figure_3_WHO_ICD10_Chapters.png)
<img width="9600" height="9360" alt="Figure_2_WHO_ICD10_Groups" src="https://github.com/user-attachments/assets/ede14b17-b2d8-4d8e-b544-cd49b0e6e1bb" />

![Figure 4](Figure_4_Departments.png)
<img width="9600" height="9360" alt="Figure_3_WHO_ICD10_Chapters" src="https://github.com/user-attachments/assets/d7a5b34e-1df0-4b63-b114-1851036e399b" />

![Figure 5](Figure_5_Leading_Mortality_Diagnoses.png)
<img width="9600" height="9360" alt="Figure_4_Departments" src="https://github.com/user-attachments/assets/46e8fa75-0810-446f-b700-7505e29956aa" />

