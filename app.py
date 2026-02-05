from flask import Flask, render_template, request, send_file, abort, jsonify
import sqlite3
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)

def get_student(exam_number, name):
    conn = sqlite3.connect("students.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT name, math, arabic, english, total
        FROM students
        WHERE exam_number=? AND name=?
    """, (exam_number, name))
    data = cur.fetchone()
    conn.close()
    return data


@app.route("/", methods=["GET", "POST"])
def index():
    student = None
    error = None
    exam_number = ""
    name = ""

    if request.method == "POST":
        exam_number = request.form.get("exam_number", "").strip()
        name = request.form.get("name", "").strip()

        if not exam_number or not name:
            error = "Please enter all required fields"
        else:
            student = get_student(exam_number, name)
            if not student:
                error = "No result found for the given name or exam number"

    return render_template(
        "index.html",
        student=student,
        error=error,
        exam_number=exam_number,
        name=name
    )


@app.route('/api/check', methods=['POST'])
def api_check():
    # Support JSON (AJAX) and normal form data
    data = {}
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    exam_number = (data.get('exam_number') or '').strip()
    name = (data.get('name') or '').strip()

    if not exam_number or not name:
        return { 'success': False, 'error': 'Please enter all required fields' }, 400

    student = get_student(exam_number, name)
    if not student:
        return { 'success': False, 'error': 'No result found with that name or exam number' }, 404

    student_obj = {
        'name': student[0],
        'math': student[1],
        'arabic': student[2],
        'english': student[3],
        'total': student[4]
    }

    return { 'success': True, 'student': student_obj }


@app.route("/pdf", methods=["POST"])
def generate_pdf():
    exam_number = request.form["exam_number"]
    name = request.form["name"]

    student = get_student(exam_number, name)
    if not student:
        abort(403)

    file_name = f"result_{exam_number}.pdf"
    c = canvas.Canvas(file_name, pagesize=A4)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, 800, "Student Result")

    c.setFont("Helvetica", 12)
    c.drawString(100, 750, f"Name: {student[0]}")
    c.drawString(100, 720, f"Math: {student[1]}")
    c.drawString(100, 690, f"Arabic: {student[2]}")
    c.drawString(100, 660, f"English: {student[3]}")
    c.drawString(100, 630, f"Total: {student[4]}")

    c.save()
    return send_file(file_name, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
