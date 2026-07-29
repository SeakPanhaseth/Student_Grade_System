"""
validator.py

Pure validation functions using regular expressions (re module).
No classes, no state -- just "does this string match the expected shape?"

Demonstrates:
    - Regex for email, phone, and student ID validation
    - A custom exception for clear, specific error messages
"""

import re

# Compiling patterns once at module load time (not inside every function
# call) is slightly more efficient and keeps the rules in one visible place.

# Standard email shape: something@something.something
EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}$")

# Phone rule used here: starts with 0, followed by 8-9 more digits
# (matches common Cambodian mobile formats, e.g. 012345678, 0987654321)
PHONE_PATTERN = re.compile(r"^0\d{8,9}$")

# Student ID rule used here: "STD" followed by exactly 3 digits, e.g. STD001
STUDENT_ID_PATTERN = re.compile(r"^STD\d{3}$")


class ValidationError(Exception):
    """Raised when user input fails a validation rule."""
    pass


def validate_email(email: str) -> bool:
    return bool(EMAIL_PATTERN.match(email))


def validate_phone(phone: str) -> bool:
    return bool(PHONE_PATTERN.match(phone))


def validate_student_id(student_id: str) -> bool:
    return bool(STUDENT_ID_PATTERN.match(student_id))


def validate_all(student_id: str, email: str, phone: str) -> None:
    """
    Runs all three checks and raises ValidationError with a specific,
    human-readable message on the FIRST failure it finds. Called from
    main.py before a Student object is ever created.
    """
    if not validate_student_id(student_id):
        raise ValidationError(
            f"Invalid student ID '{student_id}'. Expected format: STD### (e.g. STD001)."
        )
    if not validate_email(email):
        raise ValidationError(f"Invalid email address: '{email}'.")
    if not validate_phone(phone):
        raise ValidationError(
            f"Invalid phone number '{phone}'. Expected format: 0XXXXXXXX (9-10 digits)."
        )
