"""
main.py

The entry point of the program:
    python main.py

Displays the main menu and wires together models, services, and utils.
Kept "thin" on purpose -- it calls functions from other files rather
than containing business logic itself. Top-level try/except ensures
an unexpected error shows a friendly message instead of crashing.
"""

from models.student import Student
from models.manager import StudentManager, StudentNotFoundError, DuplicateStudentIDError
from services import file_service
from services.weather_service import get_weather_by_city, WeatherServiceError
from utils.validator import validate_all, ValidationError
from utils.helper import print_title, print_divider, pause, safe_int_input, safe_float_input

manager = StudentManager()


def add_student() -> None:
    print_title("Add Student")
    student_id = input("Student ID (e.g. STD001): ").strip()
    name = input("Name: ").strip()
    gender = input("Gender: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone (e.g. 012345678): ").strip()
    age = safe_int_input("Age: ")
    subject = input("Subject: ").strip()
    score = safe_float_input("Score (0-100): ")

    try:
        validate_all(student_id, email, phone)
        student = Student(student_id, name, gender, email, phone, age, subject, score)
        manager.add_student(student)
        print(f"\nStudent '{name}' added successfully.")
    except (ValidationError, DuplicateStudentIDError, ValueError) as e:
        print(f"\nCould not add student: {e}")
    finally:
        pause()


def view_students() -> None:
    print_title("All Students")
    df = manager.to_dataframe()
    if df.empty:
        print("No students found.")
    else:
        print(df.to_string(index=False))
    pause()


def search_student() -> None:
    print_title("Search Student")
    keyword = input("Enter ID, name, or subject to search: ").strip()
    results = manager.search(keyword)
    if not results:
        print("No matching students found.")
    else:
        for s in results:
            print(s)
    pause()


def update_student() -> None:
    print_title("Update Student")
    student_id = input("Enter Student ID to update: ").strip()
    try:
        student = manager.find_by_id(student_id)
        if student is None:
            raise StudentNotFoundError(f"No student found with ID '{student_id}'.")

        print(f"Current record: {student}")
        print("Leave a field blank to keep it unchanged.")

        name = input(f"Name [{student.name}]: ").strip()
        subject = input(f"Subject [{student.subject}]: ").strip()
        score_raw = input(f"Score [{student.score}]: ").strip()

        updates = {}
        if name:
            updates["name"] = name
        if subject:
            updates["subject"] = subject
        if score_raw:
            updates["score"] = float(score_raw)

        manager.update_student(student_id, **updates)
        print("\nStudent updated successfully.")
    except (StudentNotFoundError, ValueError) as e:
        print(f"\nCould not update student: {e}")
    finally:
        pause()


def delete_student() -> None:
    print_title("Delete Student")
    student_id = input("Enter Student ID to delete: ").strip()
    try:
        manager.delete_student(student_id)
        print(f"\nStudent '{student_id}' deleted.")
    except StudentNotFoundError as e:
        print(f"\nCould not delete student: {e}")
    finally:
        pause()


def save_data() -> None:
    print_title("Save Data")
    file_service.save_students_to_csv(manager.all_students())
    pause()


def load_data() -> None:
    print_title("Load Data")
    students = file_service.load_students_from_csv()
    manager.load_from_list(students)
    pause()


def student_statistics() -> None:
    print_title("Student Statistics")
    stats = manager.get_statistics()
    if stats["count"] == 0:
        print("No students available for statistics.")
    else:
        print(f"Number of students : {stats['count']}")
        print(f"Average score      : {stats['average']:.2f}")
        print(f"Highest score      : {stats['highest']:.2f}")
        print(f"Lowest score       : {stats['lowest']:.2f}")
        print(f"Median score       : {stats['median']:.2f}")
        print(f"Standard deviation : {stats['std_dev']:.2f}")
    pause()


def weather_information() -> None:
    print_title("Weather Information")
    city = input("Enter city name: ").strip()
    try:
        weather = get_weather_by_city(city)
        print(f"\nCity        : {weather['city']}")
        print(f"Temperature : {weather['temperature_c']} °C")
        print(f"Humidity    : {weather['humidity_percent']}%")
        print(f"Wind Speed  : {weather['wind_speed_kmh']} km/h")
        print(f"Condition   : {weather['condition']}")
        print(f"As of       : {weather['as_of']}")
    except WeatherServiceError as e:
        print(f"\nCould not fetch weather: {e}")
    finally:
        pause()


def export_report() -> None:
    print_title("Export Report")
    df = manager.to_dataframe()
    if df.empty:
        print("No data to export.")
    else:
        file_service.export_report(df, filename="student_report.csv")
    pause()


MENU_ACTIONS = {
    "1": add_student,
    "2": view_students,
    "3": search_student,
    "4": update_student,
    "5": delete_student,
    "6": save_data,
    "7": load_data,
    "8": student_statistics,
    "9": weather_information,
    "10": export_report,
}


def show_menu() -> None:
    print_title("Student Grade Management System")
    print("1. Add Student")
    print("2. View Students")
    print("3. Search Student")
    print("4. Update Student")
    print("5. Delete Student")
    print("6. Save Data")
    print("7. Load Data")
    print("8. Student Statistics")
    print("9. Weather Information")
    print("10. Export Report")
    print("0. Exit")
    print_divider()


def main() -> None:
    # Load existing data automatically on startup so the user doesn't
    # have to remember to press "7" first.
    manager.load_from_list(file_service.load_students_from_csv())

    while True:
        try:
            show_menu()
            choice = input("Select an option: ").strip()

            if choice == "0":
                print("Goodbye!")
                break

            action = MENU_ACTIONS.get(choice)
            if action is None:
                print("Invalid option. Please try again.")
                pause()
            else:
                action()
        except KeyboardInterrupt:
            print("\nProgram interrupted. Exiting safely.")
            break
        except Exception as e:
            # Last line of defense: catches anything unexpected so the
            # whole program never crashes with a raw traceback.
            print(f"\nUnexpected error: {e}")
            pause()


if __name__ == "__main__":
    main()
