"""
app.py

The BACKEND of the web version of this project, built with Flask.

Important teaching point: this file does NOT reimplement any student
logic. It reuses the exact same models/, services/, and utils/ modules
that the console app (main.py) uses. Flask's job here is only to:
    1. Receive an HTTP request from the browser (frontend)
    2. Call the existing backend logic (Student, StudentManager,
       file_service, weather_service, validator)
    3. Send back an HTML page (rendered from templates/) as the response

This demonstrates a classic "frontend / backend" split:
    Frontend = templates/*.html + static/css/style.css (what the browser shows)
    Backend  = this file + models/ + services/ + utils/ (the logic and data)
"""

from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory

from models.student import Student
from models.manager import StudentManager, StudentNotFoundError, DuplicateStudentIDError
from services import file_service
from services.weather_service import get_weather_by_city, WeatherServiceError
from utils.validator import validate_all, ValidationError

app = Flask(__name__)
app.secret_key = "student-project-dev-key"  # needed so flash() messages work

# Same StudentManager class as the console app -- loaded once when the
# server starts, kept in memory, and re-saved to CSV after every change.
manager = StudentManager()
manager.load_from_list(file_service.load_students_from_csv())


@app.route("/")
def index():
    """Dashboard: student table + quick stats."""
    students = manager.all_students()
    stats = manager.get_statistics()
    return render_template("index.html", students=students, stats=stats)


@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        try:
            student_id = request.form["student_id"].strip()
            name = request.form["name"].strip()
            gender = request.form["gender"].strip()
            email = request.form["email"].strip()
            phone = request.form["phone"].strip()
            age = int(request.form["age"])
            subject = request.form["subject"].strip()
            score = float(request.form["score"])

            validate_all(student_id, email, phone)
            student = Student(student_id, name, gender, email, phone, age, subject, score)
            manager.add_student(student)
            file_service.save_students_to_csv(manager.all_students())

            flash(f"Student '{name}' added successfully.", "success")
            return redirect(url_for("index"))
        except (ValidationError, DuplicateStudentIDError, ValueError) as e:
            flash(str(e), "error")

    return render_template("add_student.html")


@app.route("/students/<student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    student = manager.find_by_id(student_id)
    if student is None:
        flash(f"No student found with ID '{student_id}'.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            updates = {
                "name": request.form["name"].strip(),
                "subject": request.form["subject"].strip(),
                "score": float(request.form["score"]),
            }
            manager.update_student(student_id, **updates)
            file_service.save_students_to_csv(manager.all_students())
            flash("Student updated successfully.", "success")
            return redirect(url_for("index"))
        except (StudentNotFoundError, ValueError) as e:
            flash(str(e), "error")

    return render_template("edit_student.html", student=student)


@app.route("/students/<student_id>/delete", methods=["POST"])
def delete_student(student_id):
    try:
        manager.delete_student(student_id)
        file_service.save_students_to_csv(manager.all_students())
        flash(f"Student '{student_id}' deleted.", "success")
    except StudentNotFoundError as e:
        flash(str(e), "error")
    return redirect(url_for("index"))


@app.route("/search")
def search():
    keyword = request.args.get("q", "").strip()
    results = manager.search(keyword) if keyword else []
    return render_template("search.html", keyword=keyword, results=results)


@app.route("/statistics")
def statistics():
    stats = manager.get_statistics()
    return render_template("statistics.html", stats=stats)


@app.route("/weather", methods=["GET", "POST"])
def weather():
    weather_data = None
    error = None
    if request.method == "POST":
        city = request.form.get("city", "").strip()
        try:
            weather_data = get_weather_by_city(city)
        except WeatherServiceError as e:
            error = str(e)
    return render_template("weather.html", weather=weather_data, error=error)


@app.route("/export")
def export():
    df = manager.to_dataframe()
    if not df.empty:
        file_service.export_report(df, filename="student_report.csv")
        flash("Report exported. Use the download link below.", "success")
    else:
        flash("No data to export.", "error")
    return redirect(url_for("index"))


@app.route("/reports/<path:filename>")
def download_report(filename):
    """Lets the browser download a file from the reports/ folder."""
    reports_dir = Path(__file__).parent / "reports"
    return send_from_directory(reports_dir, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
