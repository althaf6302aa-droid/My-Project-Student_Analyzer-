"""
Unit tests for Student Result Analyzer
"""

import pytest
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from analyzer import (
    load_data,
    overall_performance,
    subject_statistics,
    subject_toppers,
    pass_fail_summary,
    grade_distribution,
    top_n_students,
    at_risk_students,
    assign_grade,
    SUBJECTS,
)

# ── Fixtures ────────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_df():
    return load_data("data/student_marks.csv")


# ── assign_grade ────────────────────────────────────────────────────────────────

class TestAssignGrade:
    def test_a_plus(self):    assert assign_grade(95) == "A+"
    def test_a(self):         assert assign_grade(85) == "A"
    def test_b(self):         assert assign_grade(75) == "B"
    def test_c(self):         assert assign_grade(65) == "C"
    def test_d(self):         assert assign_grade(55) == "D"
    def test_f(self):         assert assign_grade(30) == "F"
    def test_boundary_90(self): assert assign_grade(90) == "A+"
    def test_boundary_80(self): assert assign_grade(80) == "A"


# ── load_data ───────────────────────────────────────────────────────────────────

class TestLoadData:
    def test_loads_correct_row_count(self, sample_df):
        assert len(sample_df) == 20

    def test_derived_columns_exist(self, sample_df):
        for col in ["total", "average", "grade", "passed_all"]:
            assert col in sample_df.columns

    def test_total_is_sum_of_subjects(self, sample_df):
        expected = sample_df[SUBJECTS].sum(axis=1)
        pd.testing.assert_series_equal(sample_df["total"], expected, check_names=False)

    def test_average_is_correct(self, sample_df):
        expected = sample_df[SUBJECTS].mean(axis=1).round(2)
        pd.testing.assert_series_equal(sample_df["average"], expected, check_names=False)

    def test_missing_column_raises(self, tmp_path):
        bad_csv = tmp_path / "bad.csv"
        bad_csv.write_text("student_id,name,math\nS001,Alice,80\n")
        with pytest.raises(ValueError, match="missing required columns"):
            load_data(str(bad_csv))


# ── overall_performance ─────────────────────────────────────────────────────────

class TestOverallPerformance:
    def test_returns_all_students(self, sample_df):
        result = overall_performance(sample_df)
        assert len(result) == len(sample_df)

    def test_sorted_descending(self, sample_df):
        result = overall_performance(sample_df)
        averages = result["average"].tolist()
        assert averages == sorted(averages, reverse=True)

    def test_rank_starts_at_one(self, sample_df):
        result = overall_performance(sample_df)
        assert result.index[0] == 1


# ── subject_statistics ──────────────────────────────────────────────────────────

class TestSubjectStatistics:
    def test_all_subjects_present(self, sample_df):
        stats = subject_statistics(sample_df)
        for subj in SUBJECTS:
            assert subj in stats.index

    def test_mean_within_range(self, sample_df):
        stats = subject_statistics(sample_df)
        for subj in SUBJECTS:
            mean = float(stats.loc[subj, "mean"])
            assert 0 <= mean <= 100

    def test_pass_rate_format(self, sample_df):
        stats = subject_statistics(sample_df)
        for subj in SUBJECTS:
            assert stats.loc[subj, "pass_rate"].endswith("%")


# ── subject_toppers ─────────────────────────────────────────────────────────────

class TestSubjectToppers:
    def test_one_topper_per_subject(self, sample_df):
        toppers = subject_toppers(sample_df)
        assert len(toppers) == len(SUBJECTS)

    def test_topper_score_is_max(self, sample_df):
        toppers = subject_toppers(sample_df)
        for _, row in toppers.iterrows():
            subj_key = row["subject"].lower().replace(" ", "_")
            assert row["score"] == sample_df[subj_key].max()


# ── pass_fail_summary ───────────────────────────────────────────────────────────

class TestPassFailSummary:
    def test_total_equals_dataframe_length(self, sample_df):
        pf = pass_fail_summary(sample_df)
        assert pf["total_students"] == len(sample_df)

    def test_passed_plus_failed_equals_total(self, sample_df):
        pf = pass_fail_summary(sample_df)
        assert pf["passed"] + pf["failed"] == pf["total_students"]

    def test_pass_percentage_range(self, sample_df):
        pf = pass_fail_summary(sample_df)
        assert 0 <= pf["pass_percentage"] <= 100


# ── grade_distribution ──────────────────────────────────────────────────────────

class TestGradeDistribution:
    def test_grade_counts_sum_to_total(self, sample_df):
        dist = grade_distribution(sample_df)
        assert dist.sum() == len(sample_df)

    def test_no_negative_counts(self, sample_df):
        dist = grade_distribution(sample_df)
        assert (dist >= 0).all()


# ── top_n_students ──────────────────────────────────────────────────────────────

class TestTopNStudents:
    def test_returns_correct_count(self, sample_df):
        assert len(top_n_students(sample_df, 5)) == 5
        assert len(top_n_students(sample_df, 3)) == 3

    def test_sorted_by_average(self, sample_df):
        top = top_n_students(sample_df, 5)
        avgs = top["average"].tolist()
        assert avgs == sorted(avgs, reverse=True)


# ── at_risk_students ────────────────────────────────────────────────────────────

class TestAtRiskStudents:
    def test_all_below_threshold(self, sample_df):
        at_risk = at_risk_students(sample_df, threshold=50.0)
        assert (at_risk["average"] < 50.0).all()

    def test_no_at_risk_with_zero_threshold(self, sample_df):
        at_risk = at_risk_students(sample_df, threshold=0)
        assert len(at_risk) == 0
