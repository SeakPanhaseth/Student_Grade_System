"""
helper.py

Small, general-purpose formatting/display helpers used across the app.
Kept deliberately simple -- if a function here needs its own state or
grows complicated, it belongs in a different module instead.
"""


def print_divider(char: str = "-", length: int = 60) -> None:
    print(char * length)


def print_title(title: str) -> None:
    print_divider("=")
    print(title.center(60))
    print_divider("=")


def pause() -> None:
    input("\nPress Enter to continue...")


def safe_int_input(prompt: str) -> int:
    """
    Keeps asking until the user types a valid whole number.
    Demonstrates a small reusable input-validation loop with
    exception handling (ValueError from int()).
    """
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Please enter a whole number (e.g. 20).")


def safe_float_input(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw)
        except ValueError:
            print("Please enter a valid number (e.g. 85.5).")
