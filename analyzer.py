"""
Student Result Analyzer
========================
Analyzes student marks data from CSV files and generates comprehensive
performance insights using Pandas.

Author: Your Name
GitHub: https://github.com/yourusername/student-result-analyzer
"""

import pandas as pd
import numpy as np
import os
import sys
from pathlib import Path


# ── Configuration ──────────────────────────────────────────────────────────────
PASS_MARK = 40
SUBJECTS = ["math", "science", "english", "history", "computer_science"]
GRADE_BOUNDARIES = {
    "A+": 90, "A": 80, "B": 70, "C": 60, "D": 50, "F": 0
}
OUTPUT_DIR = Path("outputs")


# ── Helper Utilities ────────────────────────────────────────────────────────────

def assign_grade(avg: float) -> str:
    """Return letter grade for a given average score."""
    for grade, threshold in GRADE_BOUNDARIES.items():
        if avg >= threshold:
            return grade
    return "F"


def section_header(title: str) -> None:
    """Print a formatted section header to stdout."""
    width = 60
    print(f"\n{'═' * width}")
    print(f"  {title}")
    print(f"{'═' * width}")


# ── Core Analysis Functions ─────────────────────────────────────────────────────

def load_data(filepath: str) -> pd.DataFrame:
    """
    Load student marks from a CSV file.

    Parameters
    ----------
    filepath : str
        Path to the CSV file.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with an added 'total' and 'average' column.
    """
    df = pd.read_csv(filepath)

    required_cols = {"student_id", "name"} | set(SUBJECTS)
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    # Derived columns
    df["total"] = df[SUBJECTS].sum(axis=1)
    df["average"] = df[SUBJECTS].mean(axis=1).round(2)
    df["grade"] = df["average"].apply(assign_grade)
    df["passed_all"] = df[SUBJECTS].apply(lambda row: (row >= PASS_MARK).all(), axis=1)

    return df


def overall_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Return a ranked summary table of each student's overall performance."""
    summary = df[["student_id", "name", "total", "average", "grade", "passed_all"]].copy()
    summary = summary.sort_values("average", ascending=False).reset_index(drop=True)
    summary.index += 1  # 1-based rank
    summary.index.name = "rank"
    return summary


def subject_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute per-subject statistics: mean, max, min, std, pass rate."""
    stats = {}
    for subj in SUBJECTS:
        col = df[subj]
        stats[subj] = {
            "mean":      round(col.mean(), 2),
            "median":    round(col.median(), 2),
            "max":       col.max(),
            "min":       col.min(),
            "std_dev":   round(col.std(), 2),
            "pass_rate": f"{(col >= PASS_MARK).mean() * 100:.1f}%",
            "topper":    df.loc[col.idxmax(), "name"],
        }
    return pd.DataFrame(stats).T


def subject_toppers(df: pd.DataFrame) -> pd.DataFrame:
    """Return the top scorer for each subject."""
    rows = []
    for subj in SUBJECTS:
        idx = df[subj].idxmax()
        rows.append({
            "subject": subj.replace("_", " ").title(),
            "topper":  df.loc[idx, "name"],
            "score":   df.loc[idx, subj],
        })
    return pd.DataFrame(rows)


def pass_fail_summary(df: pd.DataFrame) -> dict:
    """Calculate overall pass/fail counts and percentage."""
    total = len(df)
    passed = df["passed_all"].sum()
    failed = total - passed
    return {
        "total_students": total,
        "passed":         int(passed),
        "failed":         int(failed),
        "pass_percentage": round((passed / total) * 100, 2),
    }


def grade_distribution(df: pd.DataFrame) -> pd.Series:
    """Count students in each grade band."""
    order = list(GRADE_BOUNDARIES.keys())
    return df["grade"].value_counts().reindex(order).fillna(0).astype(int)


def top_n_students(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Return the top N students by average score."""
    return (
        df[["name", "average", "grade"]]
        .sort_values("average", ascending=False)
        .head(n)
        .reset_index(drop=True)
    )


def at_risk_students(df: pd.DataFrame, threshold: float = 50.0) -> pd.DataFrame:
    """Identify students whose average is below a given threshold."""
    at_risk = df[df["average"] < threshold][["student_id", "name", "average", "grade"]]
    return at_risk.sort_values("average").reset_index(drop=True)


def subject_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """Return the correlation matrix across all subjects."""
    return df[SUBJECTS].corr().round(3)


# ── Report Generation ────────────────────────────────────────────────────────────

def print_report(df: pd.DataFrame) -> None:
    """Print a formatted analysis report to the console."""

    section_header("OVERALL STUDENT PERFORMANCE")
    print(overall_performance(df).to_string())

    section_header("SUBJECT-WISE STATISTICS")
    print(subject_statistics(df).to_string())

    section_header("SUBJECT TOPPERS")
    print(subject_toppers(df).to_string(index=False))

    section_header("PASS / FAIL SUMMARY")
    pf = pass_fail_summary(df)
    for key, val in pf.items():
        label = key.replace("_", " ").title()
        print(f"  {label:<20}: {val}")

    section_header("GRADE DISTRIBUTION")
    for grade, count in grade_distribution(df).items():
        bar = "█" * count
        print(f"  {grade:>3}  {bar:<25} ({count})")

    section_header("TOP 5 STUDENTS")
    print(top_n_students(df, 5).to_string())

    section_header("AT-RISK STUDENTS  (avg < 50)")
    at_risk = at_risk_students(df)
    if at_risk.empty:
        print("  ✅  No students below the threshold.")
    else:
        print(at_risk.to_string(index=False))

    section_header("SUBJECT CORRELATION MATRIX")
    print(subject_correlation(df).to_string())


def export_reports(df: pd.DataFrame) -> None:
    """Export analysis results to CSV files inside the outputs/ directory."""
    OUTPUT_DIR.mkdir(exist_ok=True)

    exports = {
        "overall_performance.csv":   overall_performance(df).reset_index(),
        "subject_statistics.csv":    subject_statistics(df).reset_index().rename(columns={"index": "subject"}),
        "subject_toppers.csv":       subject_toppers(df),
        "grade_distribution.csv":    grade_distribution(df).reset_index().rename(columns={"index": "grade", "grade": "count"}),
        "top_5_students.csv":        top_n_students(df, 5),
        "at_risk_students.csv":      at_risk_students(df),
        "subject_correlation.csv":   subject_correlation(df).reset_index(),
    }

    for filename, data in exports.items():
        path = OUTPUT_DIR / filename
        data.to_csv(path, index=False)
        print(f"  ✔  Exported → {path}")


# ── Entry Point ─────────────────────────────────────────────────────────────────

def main():
    filepath = sys.argv[1] if len(sys.argv) > 1 else "data/student_marks.csv"

    print(f"\n📂  Loading data from: {filepath}")
    df = load_data(filepath)
    print(f"✅  Loaded {len(df)} student records.\n")

    print_report(df)

    section_header("EXPORTING REPORTS")
    export_reports(df)

    print("\n🎉  Analysis complete!\n")


if __name__ == "__main__":
    main()
