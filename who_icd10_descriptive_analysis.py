"""
WHO ICD-10 (2019) Mapping & Multicenter Hospital Descriptive Analysis
=====================================================================
Maps hospital inpatient diagnoses to WHO ICD-10 (2019), builds Table 1
descriptive statistics across all variables, exports formatted Excel/CSV
tables, and generates 600 DPI publication-ready figures (PNG & PDF).
"""

import argparse
import re
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


EXACT_CODE_OVERRIDES = {
    "A91": "A97.2",    # WHO 2019 Severe Dengue
    "I50.23": "I50.0", # Congestive heart failure
}

PALETTE = ["#4472C4", "#B44A4A", "#2A8C82", "#7A69A6", "#D97724", "#3B7A57", "#5B9BD5", "#8C564B"]


def find_col(df: pd.DataFrame, candidates: list[str]):
    for c in candidates:
        if c in df.columns:
            return c
    return None


def shorten_text(val, width: int = 32) -> str:
    txt = re.sub(r"\s+", " ", str(val)).strip()
    return txt if len(txt) <= width else txt[: width - 3].rstrip() + "..."


def fmt_n_pct(n: int, denom: int) -> str:
    return "—" if denom == 0 else f"{int(n):,} ({100.0 * n / denom:.1f}%)"


def run_pipeline(patients_path: Path, icd10_path: Path, output_root: Path):
    if not patients_path.exists():
        raise FileNotFoundError(f"Missing patients file: {patients_path}")
    if not icd10_path.exists():
        raise FileNotFoundError(f"Missing WHO ICD-10 file: {icd10_path}")

    output_dir = output_root / "1.Characteristics_of_Patients"
    figure_dir = output_dir / "Figures"
    output_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)

    excel_output = output_dir / "Table_1_Six_Hospital_Descriptive_Statistics.xlsx"
    csv_output = output_dir / "Table_1_Six_Hospital_Descriptive_Statistics.csv"
    master_csv = output_root / "Master_Six_Hospital_WHO_ICD10_Dataset.csv"
    master_xlsx = output_root / "Master_Six_Hospital_WHO_ICD10_Dataset.xlsx"

    # 1. Load data
    patients = pd.read_csv(patients_path, low_memory=False)
    patients.columns = [re.sub(r"[^0-9a-zA-Z]+", "_", str(c).strip().lower()).strip("_") for c in patients.columns]

    icd = pd.read_csv(icd10_path, skiprows=3, low_memory=False)
    icd_cat = icd[icd["Classification Level"] == "category"].copy().reset_index(drop=True)
    icd_cat["ICD-10 Code"] = icd_cat["ICD-10 Code"].astype(str).str.strip().str.upper()

    who_lookup = icd_cat.set_index("ICD-10 Code")[
        ["Diagnosis / Classification Description", "Block / Group Code", "Block / Group", "Chapter Code", "Chapter"]
    ].to_dict(orient="index")

    # 2. Map to WHO ICD-10 (2019)
    code_col = find_col(patients, ["icd10_code", "icd_10_code", "icd_code", "icd10", "icd_codes"])
    diag_col = find_col(patients, ["diagnosis", "primary_diagnosis", "english_diagnosis", "clinical_diagnosis"])

    def map_from_code(raw_code):
        c = str(raw_code).strip().upper()
        if c in EXACT_CODE_OVERRIDES:
            return EXACT_CODE_OVERRIDES[c]
        if c in who_lookup:
            return c
        m4 = re.match(r"^([A-Z][0-9]{2}\.[0-9])", c)
        if m4 and m4.group(1) in who_lookup:
            return m4.group(1)
        m3 = re.match(r"^([A-Z][0-9]{2})", c)
        if m3 and m3.group(1) in who_lookup:
            return m3.group(1)
        return np.nan

    if code_col is not None:
        patients["who_icd10_code"] = patients[code_col].map(map_from_code)
    elif diag_col is not None:
        def extract_primary(text):
            t = str(text)
            m = re.search(r"\(1\)\s*(.*?)(?:\(2\)|$)", t)
            t = m.group(1) if m else t
            return re.sub(r"\s+", " ", t).strip().lower()

        uniq_diags = patients[diag_col].dropna().unique()
        cleaned_uniq = [extract_primary(d) for d in uniq_diags]
        who_descs = icd_cat["Diagnosis / Classification Description"].fillna("").str.lower().tolist()
        who_codes = icd_cat["ICD-10 Code"].tolist()

        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        X_who = vec.fit_transform(who_descs)
        X_diag = vec.transform(cleaned_uniq)
        best_idx = cosine_similarity(X_diag, X_who).argmax(axis=1)

        diag_to_code = {orig: who_codes[idx] for orig, idx in zip(uniq_diags, best_idx)}
        patients["who_icd10_code"] = patients[diag_col].map(diag_to_code)
    else:
        raise KeyError("Neither an ICD-10 code column nor a diagnosis text column was found.")

    def lookup_field(code, field):
        return who_lookup[code][field] if pd.notna(code) and code in who_lookup else np.nan

    patients["who_icd10_desc"] = patients["who_icd10_code"].map(lambda c: lookup_field(c, "Diagnosis / Classification Description"))
    patients["who_block_code"] = patients["who_icd10_code"].map(lambda c: lookup_field(c, "Block / Group Code"))
    patients["who_block_group"] = patients["who_icd10_code"].map(lambda c: lookup_field(c, "Block / Group"))
    patients["who_chapter_code"] = patients["who_icd10_code"].map(lambda c: lookup_field(c, "Chapter Code"))
    patients["who_chapter"] = patients["who_icd10_code"].map(lambda c: lookup_field(c, "Chapter"))
    patients["who_icd_label"] = patients["who_icd10_code"].fillna("") + " " + patients["who_icd10_desc"].fillna("")
    patients["who_chapter_label"] = patients["who_chapter_code"].fillna("") + ". " + patients["who_chapter"].fillna("")

    # 3. Derive standard variables
    hosp_col = find_col(patients, ["hospital_name", "hospital", "hospital_id"])
    if hosp_col is None:
        patients["hospital_name"] = "All Hospitals"
        hosp_col = "hospital_name"

    hospital_order = list(patients[hosp_col].value_counts().index)
    hospital_colours = {h: PALETTE[i % len(PALETTE)] for i, h in enumerate(hospital_order)}

    if "age" in patients.columns:
        patients["age_group"] = pd.cut(
            patients["age"],
            bins=[-np.inf, 18, 30, 45, 60, np.inf],
            labels=["<18", "18–29", "30–44", "45–59", "≥60"],
            right=False,
        ).astype(str)
    if "icu_admitted" in patients.columns:
        patients["icu_label"] = patients["icu_admitted"].map({1: "Yes", 0: "No"})
    if "is_deceased" in patients.columns:
        patients["deceased_label"] = patients["is_deceased"].map({1: "Yes", 0: "No"})
    if "readmission_30d" in patients.columns:
        patients["readm_label"] = patients["readmission_30d"].map({1: "Yes", 0: "No"})

    # 4. Build Table 1
    def make_cat_table(df, col, label, order=None):
        cats = order if order is not None else sorted(df[col].dropna().unique())
        ov_n = len(df)
        ov_vc = df[col].value_counts()
        h_den = df[hosp_col].value_counts()
        h_vc = df.groupby([hosp_col, col]).size()
        rows = []
        for cat in cats:
            r = {"Characteristic": label, "Category": cat, "Overall": fmt_n_pct(ov_vc.get(cat, 0), ov_n)}
            for h in hospital_order:
                r[h] = fmt_n_pct(h_vc.get((h, cat), 0), h_den.get(h, 0))
            rows.append(r)
        return pd.DataFrame(rows)

    def make_cont_table(df, col, label):
        def _fmt(s):
            if len(s) == 0:
                return "—"
            return f"{s.mean():.1f} ({s.std(ddof=1):.1f}) | {s.median():.1f} ({s.quantile(0.25):.1f}–{s.quantile(0.75):.1f})"
        r = {"Characteristic": label, "Category": "Mean (SD) | Median (IQR)", "Overall": _fmt(df[col].dropna())}
        for h in hospital_order:
            r[h] = _fmt(df.loc[df[hosp_col] == h, col].dropna())
        return pd.DataFrame([r])

    hosp_n = patients[hosp_col].value_counts()
    tables = [pd.DataFrame([{
        "Characteristic": "Admission records",
        "Category": "Total admissions",
        "Overall": f"{len(patients):,}",
        **{h: f"{int(hosp_n.get(h, 0)):,}" for h in hospital_order},
    }])]

    for col, label, order in [
        ("age_group", "Age group", ["<18", "18–29", "30–44", "45–59", "≥60"]),
        ("sex", "Sex", ["Male", "Female"]),
        ("department", "Department", None),
        ("icu_label", "ICU admitted", ["Yes", "No"]),
        ("discharge_outcome", "Discharge outcome", None),
        ("deceased_label", "In-hospital mortality", ["Yes", "No"]),
        ("readm_label", "30-day readmission", ["Yes", "No"]),
        ("who_chapter_label", "WHO ICD-10 Chapter", None),
    ]:
        if col in patients.columns:
            tables.append(make_cat_table(patients, col, label, order))

    for col, label in [
        ("age", "Age (years)"),
        ("length_of_stay_days", "Length of stay (days)"),
        ("comorbidity_count", "Comorbidity count"),
        ("charlson_index", "Charlson index"),
        ("systolic_bp", "Systolic BP (mmHg)"),
        ("heart_rate", "Heart rate (bpm)"),
        ("gcs_score", "GCS score"),
        ("serum_creatinine_mg_dl", "Serum creatinine (mg/dL)"),
        ("hemoglobin_g_dl", "Hemoglobin (g/dL)"),
        ("wbc_10e9_l", "WBC (10^9/L)"),
        ("total_cost_usd", "Total cost (USD)"),
    ]:
        if col in patients.columns:
            tables.append(make_cont_table(patients, col, label))

    table1 = pd.concat(tables, ignore_index=True)

    # 5. Generate figures
    def prep_plot(df, col):
        c = df.groupby([hosp_col, col], as_index=False).size().rename(columns={"size": "Frequency", col: "category"})
        c["Denominator"] = c.groupby(hosp_col)["Frequency"].transform("sum")
        c["Percentage"] = 100.0 * c["Frequency"] / c["Denominator"]
        return c

    def save_multi_hospital_plot(df, title, subtitle, filename, top_n=10, label_width=32):
        n_hosp = len(hospital_order)
        ncols = 2 if n_hosp > 1 else 1
        nrows = int(np.ceil(n_hosp / ncols))
        fig, axes = plt.subplots(nrows, ncols, figsize=(16, 5.2 * nrows), facecolor="white")
        axes = np.array(axes).flatten()

        for idx, hosp in enumerate(hospital_order):
            ax = axes[idx]
            sub = df[df[hosp_col] == hosp].sort_values("Frequency", ascending=False)
            if top_n:
                sub = sub.head(top_n)
            sub = sub.iloc[::-1]
            ax.set_title(hosp, fontsize=12, fontweight="bold", color="#17365D", pad=8,
                         bbox=dict(facecolor="#EAF0F6", edgecolor="none", pad=4))
            if sub.empty:
                ax.text(0.5, 0.5, "No data", ha="center", va="center")
                ax.axis("off")
                continue
            labels = [shorten_text(c, label_width) for c in sub["category"]]
            y_pos = np.arange(len(labels))
            bars = ax.barh(y_pos, sub["Percentage"], height=0.68, color=hospital_colours[hosp], edgecolor="white")
            max_pct = sub["Percentage"].max()
            ax.set_xlim(0, max_pct * 1.45 if max_pct > 0 else 10)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(labels, fontsize=9.5)
            ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0 if max_pct >= 6 else 1))
            ax.grid(axis="x", color="#E0E0E0", linewidth=0.5)
            ax.set_axisbelow(True)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            for bar, freq, pct in zip(bars, sub["Frequency"], sub["Percentage"]):
                ax.text(bar.get_width() + max_pct * 0.02, bar.get_y() + bar.get_height() / 2,
                        f"{int(freq):,} ({pct:.1f}%)", va="center", ha="left", fontsize=9.5)

        for extra_idx in range(n_hosp, len(axes)):
            axes[extra_idx].axis("off")

        fig.suptitle(title, fontsize=16, fontweight="bold", color="#17365D", x=0.02, y=0.985, ha="left")
        fig.text(0.02, 0.96, subtitle, fontsize=11, color="#4D4D4D", ha="left")
        plt.tight_layout(rect=[0.01, 0.02, 0.99, 0.95])
        fig.savefig(figure_dir / f"{filename}.png", dpi=600, facecolor="white")
        fig.savefig(figure_dir / f"{filename}.pdf", facecolor="white")
        plt.close(fig)

    plot_diag = prep_plot(patients, "who_icd_label")
    plot_grp = prep_plot(patients, "who_block_group")
    plot_chap = prep_plot(patients, "who_chapter_label")

    save_multi_hospital_plot(plot_diag, "Most Common WHO ICD-10 Diagnoses", "Top 10 diagnoses across hospitals", "Figure_1_WHO_ICD10_Diagnoses", top_n=10, label_width=36)
    save_multi_hospital_plot(plot_grp, "Most Common WHO ICD-10 Diagnostic Groups", "Top 10 blocks/groups across hospitals", "Figure_2_WHO_ICD10_Groups", top_n=10, label_width=32)
    save_multi_hospital_plot(plot_chap, "Distribution by WHO ICD-10 Chapter", "Major chapters across hospitals", "Figure_3_WHO_ICD10_Chapters", top_n=None, label_width=36)

    sheets_to_save = {
        "Table_1": table1,
        "WHO_ICD10_Diagnoses": plot_diag,
        "WHO_ICD10_Groups": plot_grp,
        "WHO_ICD10_Chapters": plot_chap,
    }

    if "department" in patients.columns:
        plot_dept = prep_plot(patients, "department")
        save_multi_hospital_plot(plot_dept, "Clinical Departments", "Admissions by department across hospitals", "Figure_4_Departments", top_n=None, label_width=28)
        sheets_to_save["Department_Frequencies"] = plot_dept

    if "is_deceased" in patients.columns:
        plot_mort = prep_plot(patients[patients["is_deceased"] == 1], "who_icd_label")
        save_multi_hospital_plot(plot_mort, "Leading Diagnoses Among In-Hospital Deaths", "Top 10 mortality diagnoses across hospitals", "Figure_5_Leading_Mortality_Diagnoses", top_n=10, label_width=36)
        sheets_to_save["Death_Diagnoses"] = plot_mort

    # 6. Export formatted Excel, CSV & Master Dataset
    wb = Workbook()
    wb.remove(wb.active)

    header_font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="17365D", end_color="17365D", fill_type="solid")
    body_font = Font(name="Arial", size=10)
    first_col_font = Font(name="Arial", size=10, bold=True)
    header_border = Border(bottom=Side(style="thin", color="17365D"))
    body_border = Border(bottom=Side(style="thin", color="D9E2F3"))

    for name, df in sheets_to_save.items():
        ws = wb.create_sheet(title=name)
        ws.views.sheetView[0].showGridLines = False
        ws.append(list(df.columns))
        for row in df.itertuples(index=False):
            ws.append(list(row))
        for col_idx in range(1, len(df.columns) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = header_border
        for row_idx in range(2, len(df) + 2):
            for col_idx in range(1, len(df.columns) + 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.font = first_col_font if col_idx == 1 else body_font
                cell.alignment = Alignment(vertical="center", wrap_text=True)
                cell.border = body_border
        ws.row_dimensions[1].height = 32
        ws.freeze_panes = "A2"
        ws.column_dimensions["A"].width = 30
        if len(df.columns) >= 2:
            ws.column_dimensions["B"].width = 38
        for col_idx in range(3, len(df.columns) + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 24

    wb.save(excel_output)
    table1.to_csv(csv_output, index=False, na_rep="")
    patients.to_csv(master_csv, index=False)
    patients.to_excel(master_xlsx, index=False, sheet_name="Master_Dataset")

    print(f"Completed: {len(patients):,} admissions mapped to WHO ICD-10 (2019).")
    print(f"Tables & figures saved to: {output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WHO ICD-10 Mapping & Multicenter Descriptive Analysis")
    parser.add_argument("--patients", type=Path, default=Path("data/patients-v3.csv"), help="Path to patients CSV")
    parser.add_argument("--icd10", type=Path, default=Path("data/who_icd10.csv"), help="Path to WHO ICD-10 CSV")
    parser.add_argument("--output", type=Path, default=Path("outputs"), help="Output directory")
    args = parser.parse_args()
    run_pipeline(args.patients, args.icd10, args.output)
