"""
manager.py

Defines the StudentManager class -- manages a COLLECTION of Student objects.

Demonstrates:
    - Working with a list of custom objects
    - Add / search / update / delete logic
    - Custom exceptions with clear error messages
    - Handing data off to NumPy (statistics) and Pandas (tables/reports)
"""

from typing import List, Optional

import numpy as np
import pandas as pd

from models.student import Student


class StudentNotFoundError(Exception):
    """Raised when a lookup by student_id finds no match."""
    pass


class DuplicateStudentIDError(Exception):
    """Raised when trying to add a student_id that already exists."""
    pass


class StudentManager:
    """Owns the in-memory list of Student objects and all operations on it."""

    def __init__(self) -> None:
        self._students: List[Student] = []

    # ---------------- Core CRUD operations ----------------

    def add_student(self, student: Student) -> None:
        if self.find_by_id(student.student_id) is not None:
            raise DuplicateStudentIDError(
                f"Student ID '{student.student_id}' already exists."
            )
        self._students.append(student)

    def find_by_id(self, student_id: str) -> Optional[Student]:
        for s in self._students:
            if s.student_id == student_id:
                return s
        return None

    def search(self, keyword: str) -> List[Student]:
        """Case-insensitive search across ID, name, and subject."""
        keyword = keyword.lower()
        return [
            s for s in self._students
            if keyword in s.student_id.lower()
            or keyword in s.name.lower()
            or keyword in s.subject.lower()
        ]

    def update_student(self, student_id: str, **fields) -> Student:
        student = self.find_by_id(student_id)
        if student is None:
            raise StudentNotFoundError(f"No student found with ID '{student_id}'.")

        # **fields lets the caller update only what they want, e.g.:
        # manager.update_student("STD001", score=95, subject="Math")
        for key, value in fields.items():
            if hasattr(student, key):
                setattr(student, key, value)
        return student

    def delete_student(self, student_id: str) -> None:
        student = self.find_by_id(student_id)
        if student is None:
            raise StudentNotFoundError(f"No student found with ID '{student_id}'.")
        self._students.remove(student)

    def all_students(self) -> List[Student]:
        return list(self._students)

    def count(self) -> int:
        return len(self._students)

    def load_from_list(self, students: List[Student]) -> None:
        """Replace current in-memory data with data loaded from file_service."""
        self._students = list(students)

    # ---------------- Pandas: tables, sorting, filtering ----------------

    def to_dataframe(self) -> pd.DataFrame:
        """
        Why Pandas here instead of just printing a Python list:
            - One line (`DataFrame(...)`) gives us aligned columns,
              instead of hand-writing string formatting/padding.
            - Sorting/filtering becomes one line each (df.sort_values,
              boolean indexing) instead of writing loops by hand.
            - The same DataFrame can be exported straight to CSV/Excel
              for the "Export Report" feature.
        """
        if not self._students:
            return pd.DataFrame(columns=[
                "student_id", "name", "gender", "email",
                "phone", "age", "subject", "score",
            ])
        return pd.DataFrame([s.to_dict() for s in self._students])

    def sort_by(self, column: str, ascending: bool = True) -> pd.DataFrame:
        df = self.to_dataframe()
        return df.sort_values(by=column, ascending=ascending)

    def filter_by_subject(self, subject: str) -> pd.DataFrame:
        df = self.to_dataframe()
        return df[df["subject"].str.lower() == subject.lower()]

    def filter_by_min_score(self, min_score: float) -> pd.DataFrame:
        df = self.to_dataframe()
        return df[df["score"] >= min_score]

    # ---------------- NumPy: statistics ----------------

    def get_statistics(self) -> dict:
        """
        Why NumPy here instead of writing average/median/std by hand:
            - np.mean/median/std are well-tested, fast, and one line each.
            - Writing standard deviation manually is easy to get subtly
              wrong (population vs sample); NumPy makes the choice explicit.
        """
        if not self._students:
            return {
                "count": 0, "average": None, "highest": None,
                "lowest": None, "median": None, "std_dev": None,
            }

        scores = np.array([s.score for s in self._students], dtype=float)
        return {
            "count": int(scores.size),
            "average": float(np.mean(scores)),
            "highest": float(np.max(scores)),
            "lowest": float(np.min(scores)),
            "median": float(np.median(scores)),
            "std_dev": float(np.std(scores)),
        }
