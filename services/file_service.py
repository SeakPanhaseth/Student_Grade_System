"""
file_service.py

Handles all reading/writing of student data to disk.

Demonstrates:
    - csv module (read/write rows)
    - pathlib (check/create files and folders safely)
    - json module (optional export format)
    - Exception handling around file I/O (missing file, bad data,
      permission errors) so the program never crashes on a bad file
    - Pandas used for the "Export Report" feature

main.py and manager.py never open files directly -- they always come
through here. If we ever swapped CSV for a database, only this file
would need to change.
"""

import csv
import json
from pathlib import Path
from typing import List

import pandas as pd

from models.student import Student

DATA_DIR = Path("data")
DATA_FILE = DATA_DIR / "students.csv"
REPORTS_DIR = Path("reports")

CSV_HEADERS = [
    "student_id", "name", "gender", "email",
    "phone", "age", "subject", "score",
]


def ensure_data_file_exists() -> None:
    """
    Creates data/students.csv (with header row) if it doesn't exist yet.
    Called once at program startup so later reads never fail with
    "file not found".
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)


def load_students_from_csv() -> List[Student]:
    """
    Reads students.csv and converts each row into a Student object.
    Wrapped in try/except/finally so a corrupted or missing file gives
    a clear message instead of crashing the whole program.
    """
    students: List[Student] = []
    ensure_data_file_exists()

    try:
        with open(DATA_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    students.append(Student(
                        student_id=row["student_id"],
                        name=row["name"],
                        gender=row["gender"],
                        email=row["email"],
                        phone=row["phone"],
                        age=int(row["age"]),
                        subject=row["subject"],
                        score=float(row["score"]),
                    ))
                except (ValueError, KeyError) as row_error:
                    # One bad row shouldn't stop the whole file from loading --
                    # skip it and tell the user which row was the problem.
                    print(f"Skipping invalid row {row}: {row_error}")
    except OSError as e:
        print(f"Could not read data file: {e}")
    finally:
        print(f"Loaded {len(students)} student record(s) from {DATA_FILE}.")

    return students


def save_students_to_csv(students: List[Student]) -> None:
    """Writes the full student list back to students.csv, overwriting it."""
    ensure_data_file_exists()
    try:
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()
            for s in students:
                writer.writerow(s.to_dict())
        print(f"Saved {len(students)} student record(s) to {DATA_FILE}.")
    except OSError as e:
        print(f"Could not save data file: {e}")


def export_students_to_json(students: List[Student], filename: str = "students_export.json") -> None:
    """Optional JSON export -- useful if this data needs to go to a web app later."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / filename
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump([s.to_dict() for s in students], f, indent=4)
        print(f"Exported JSON report to {path}.")
    except OSError as e:
        print(f"Could not write JSON report: {e}")


def export_report(df: pd.DataFrame, filename: str = "report.csv") -> None:
    """
    Exports a Pandas DataFrame (e.g. sorted/filtered student data, or
    statistics) to the reports/ folder. Using df.to_csv() here is far
    less code than writing our own CSV export loop by hand.
    """
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / filename
    try:
        df.to_csv(path, index=False)
        print(f"Report exported to {path}.")
    except OSError as e:
        print(f"Could not write report: {e}")
