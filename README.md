# 📊 Student Result Analyzer

A command-line Python tool that ingests student marks from a CSV file and
produces a rich set of performance insights — subject toppers, grade
distribution, at-risk students, and more — using **Pandas** and **NumPy**.

---

## ✨ Features

| Insight | Description |
|---|---|
| **Overall Performance** | Ranked table of all students by average score |
| **Subject Statistics** | Mean, median, max, min, std deviation & pass rate per subject |
| **Subject Toppers** | Highest scorer in every subject |
| **Pass / Fail Summary** | Total passed, failed & pass percentage |
| **Grade Distribution** | Visual bar breakdown across A+ → F bands |
| **Top N Students** | Configurable leaderboard |
| **At-Risk Students** | Students falling below a configurable average threshold |
| **Correlation Matrix** | Inter-subject performance correlation |
| **CSV Export** | All insights exported to `outputs/` as separate CSV files |

---

## 🗂️ Project Structure

```
student-result-analyzer/
├── analyzer.py            # Core analysis engine
├── requirements.txt       # Python dependencies
├── data/
│   └── student_marks.csv  # Sample dataset (20 students, 5 subjects)
├── outputs/               # Auto-generated CSVs (git-ignored)
│   ├── overall_performance.csv
│   ├── subject_statistics.csv
│   ├── subject_toppers.csv
│   ├── grade_distribution.csv
│   ├── top_5_students.csv
│   ├── at_risk_students.csv
│   └── subject_correlation.csv
└── tests/
    └── test_analyzer.py   # Pytest unit tests (25+ test cases)
```

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/student-result-analyzer.git
cd student-result-analyzer
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the analyzer
```bash
# Use the included sample dataset
python analyzer.py

# Or pass your own CSV file
python analyzer.py path/to/your_marks.csv
```

---

## 📋 CSV Format

Your input CSV must have the following columns:

```
student_id, name, math, science, english, history, computer_science
S001, Alice, 88, 92, 76, 84, 95
...
```

> You can extend `SUBJECTS` in `analyzer.py` to support any set of subjects.

---

## 📈 Sample Output

```
════════════════════════════════════════════════════════════
  OVERALL STUDENT PERFORMANCE
════════════════════════════════════════════════════════════
     student_id            name  total  average grade  passed_all
rank
1          S004    Ananya Singh    472     94.4    A+        True
2          S014     Nisha Verma    460     92.0    A+        True
3          S008      Sneha Iyer    448     89.6     A        True
...

════════════════════════════════════════════════════════════
  SUBJECT-WISE STATISTICS
════════════════════════════════════════════════════════════
                   mean median  max  min std_dev pass_rate        topper
math              70.65   74.5   95   38   17.95     95.0%  Ananya Singh
science           72.35   73.0   98   42   16.75    100.0%  Ananya Singh
english           75.55   77.5   96   50   13.74    100.0%   Nisha Verma
...

════════════════════════════════════════════════════════════
  GRADE DISTRIBUTION
════════════════════════════════════════════════════════════
   A+  ██                        (2)
    A  ███████                   (7)
    B  ███                       (3)
    C  █████                     (5)
    D  █                         (1)
    F  ██                        (2)

════════════════════════════════════════════════════════════
  PASS / FAIL SUMMARY
════════════════════════════════════════════════════════════
  Total Students      : 20
  Passed              : 19
  Failed              : 1
  Pass Percentage     : 95.0
```

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

The test suite covers:
- Grade boundary logic
- CSV loading & validation
- Derived column correctness
- Ranking and sorting
- Pass/fail calculation accuracy
- At-risk threshold filtering

---

## ⚙️ Configuration

Open `analyzer.py` and adjust the constants at the top:

```python
PASS_MARK = 40          # Minimum marks to pass a subject
SUBJECTS  = [...]       # List of subject column names
GRADE_BOUNDARIES = {...} # Grade cutoffs (A+, A, B, C, D, F)
```

---

## 🛠️ Tech Stack

- **Python 3.8+**
- **Pandas** — data loading, aggregation, grouping
- **NumPy** — numerical operations
- **Pytest** — unit testing

---

## 📄 License

MIT License — free to use, modify, and distribute.
# My-Project-Student_Analyzer-
