"""
student.py

Defines the Student class -- a blueprint for ONE student.

Demonstrates:
    - Constructor (__init__)
    - Encapsulation (private attributes with @property getters/setters)
    - __str__ for readable printing
    - A static method for simple, stateless helper logic
    - Type hints
"""

from typing import Union


class Student:
    """Represents a single student and their grade record."""

    def __init__(
        self,
        student_id: str,
        name: str,
        gender: str,
        email: str,
        phone: str,
        age: int,
        subject: str,
        score: float,
    ) -> None:
        # Leading underscore = "private" attribute (convention in Python).
        # We don't stop other code from touching it directly, but the
        # underscore signals "please go through the property instead".
        self._student_id = student_id
        self._name = name
        self._gender = gender
        self._email = email
        self._phone = phone
        self._age = age
        self._subject = subject
        self._score = score

    # ------------------------------------------------------------------
    # Encapsulation: properties give us controlled access to attributes.
    # Right now the getters are simple, but if we ever needed to add
    # rules later (e.g. "score can never be set below 0"), we only
    # change it in ONE place -- the setter -- not everywhere it's used.
    # ------------------------------------------------------------------

    @property
    def student_id(self) -> str:
        return self._student_id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def gender(self) -> str:
        return self._gender

    @gender.setter
    def gender(self, value: str) -> None:
        self._gender = value

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        self._email = value

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        self._phone = value

    @property
    def age(self) -> int:
        return self._age

    @age.setter
    def age(self, value: int) -> None:
        self._age = value

    @property
    def subject(self) -> str:
        return self._subject

    @subject.setter
    def subject(self, value: str) -> None:
        self._subject = value

    @property
    def score(self) -> float:
        return self._score

    @score.setter
    def score(self, value: float) -> None:
        # A tiny bit of protective logic living exactly where it belongs:
        # inside the class that owns the data.
        if not (0 <= float(value) <= 100):
            raise ValueError("Score must be between 0 and 100.")
        self._score = float(value)

    @staticmethod
    def score_to_grade(score: Union[int, float]) -> str:
        """
        Static method: doesn't need 'self' because it doesn't depend on
        any particular Student instance -- it's a general-purpose rule
        that belongs conceptually to "students" as a topic.
        """
        if score >= 90:
            return "A"
        if score >= 80:
            return "B"
        if score >= 70:
            return "C"
        if score >= 60:
            return "D"
        return "F"

    def to_dict(self) -> dict:
        """Convert this Student into a plain dict -- handy for CSV/Pandas."""
        return {
            "student_id": self._student_id,
            "name": self._name,
            "gender": self._gender,
            "email": self._email,
            "phone": self._phone,
            "age": self._age,
            "subject": self._subject,
            "score": self._score,
        }

    def __str__(self) -> str:
        # __str__ controls what print(student) shows -- much friendlier
        # than the default "<Student object at 0x...>".
        grade = self.score_to_grade(self._score)
        return (
            f"[{self._student_id}] {self._name} ({self._gender}, age {self._age}) "
            f"- {self._subject}: {self._score} ({grade})"
        )
