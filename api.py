import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from aleyna import Course, Student


# --- In-memory storage with sample data from aleyna.py ---
courses: dict[str, Course] = {}
students: dict[str, Student] = {}


def load_sample_data():
    c1 = Course("SV304", "Human Computer Interaction", 4)
    c2 = Course("AII201", "Artificial Intelligence", 3)
    courses[c1.course_code] = c1
    courses[c2.course_code] = c2

    student1 = Student(
        name="Kerem Aykac",
        email="kerem@example.com",
        student_id="20231425",
        department="Software Engineering",
    )
    student1.enroll_course(c1)
    student1.enroll_course(c2)
    student1.assign_grade(c1, 3.5)
    student1.assign_grade(c2, 4.0)
    students[student1.student_id] = student1


def serialize_course(course: Course) -> dict:
    return {
        "course_code": course.course_code,
        "course_name": course.course_name,
        "credits": course.credits,
    }


def serialize_student(student: Student) -> dict:
    return {
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "department": student.department,
        "gpa": student.calculate_gpa(),
        "info": student.get_info(),
        "courses": [
            {
                "course_code": course.course_code,
                "course_name": course.course_name,
                "credits": course.credits,
                "grade": grade,
            }
            for course, grade in student.courses.items()
        ],
    }


class StudentAPIHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict | list):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict | None:
        length_header = self.headers.get("Content-Length", "0")
        try:
            length = int(length_header)
        except ValueError:
            self._send_json(400, {"error": "Invalid Content-Length header."})
            return None

        if length <= 0:
            self._send_json(400, {"error": "Request body is required (JSON)."})
            return None

        try:
            raw = self.rfile.read(length).decode("utf-8")
            data = json.loads(raw)
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "Invalid JSON body."})
            return None

        if not isinstance(data, dict):
            self._send_json(400, {"error": "JSON body must be an object."})
            return None
        return data

    def _path_parts(self) -> list[str]:
        path = urlparse(self.path).path.strip("/")
        return path.split("/") if path else []

    # ---------------- GET ----------------
    def do_GET(self):
        parts = self._path_parts()

        if not parts:
            self._send_json(
                200,
                {
                    "message": "Student Class API is running.",
                    "endpoints": {
                        "GET /students": "List all students",
                        "GET /students/<id>": "Get one student",
                        "POST /students": "Create a student",
                        "PUT /students/<id>": "Update student info",
                        "DELETE /students/<id>": "Delete a student",
                        "POST /students/<id>/enroll": "Enroll student in a course",
                        "PUT /students/<id>/grade": "Assign/update grade for a course",
                        "GET /courses": "List all courses",
                        "POST /courses": "Create a course",
                    },
                },
            )
            return

        if parts == ["students"]:
            self._send_json(200, [serialize_student(s) for s in students.values()])
            return

        if len(parts) == 2 and parts[0] == "students":
            student = students.get(parts[1])
            if not student:
                self._send_json(404, {"error": "Student not found."})
                return
            self._send_json(200, serialize_student(student))
            return

        if parts == ["courses"]:
            self._send_json(200, [serialize_course(c) for c in courses.values()])
            return

        self._send_json(404, {"error": "Endpoint not found."})

    # ---------------- POST ----------------
    def do_POST(self):
        parts = self._path_parts()

        # POST /students -> Create a student
        if parts == ["students"]:
            data = self._read_json()
            if data is None:
                return

            required = ("name", "email", "student_id", "department")
            if not all(str(data.get(field, "")).strip() for field in required):
                self._send_json(
                    400,
                    {"error": f"Required fields: {', '.join(required)}."},
                )
                return

            sid = str(data["student_id"]).strip()
            if sid in students:
                self._send_json(409, {"error": f"Student ID '{sid}' already exists."})
                return

            student = Student(
                name=str(data["name"]).strip(),
                email=str(data["email"]).strip(),
                student_id=sid,
                department=str(data["department"]).strip(),
            )
            students[sid] = student
            self._send_json(201, serialize_student(student))
            return

        # POST /courses -> Create a course
        if parts == ["courses"]:
            data = self._read_json()
            if data is None:
                return

            code = str(data.get("course_code", "")).strip().upper()
            name = str(data.get("course_name", "")).strip()
            if not code or not name or "credits" not in data:
                self._send_json(
                    400,
                    {"error": "Required fields: course_code, course_name, credits."},
                )
                return

            try:
                credits_val = int(data["credits"])
                if credits_val <= 0:
                    raise ValueError
            except (TypeError, ValueError):
                self._send_json(400, {"error": "Credits must be a positive integer."})
                return

            if code in courses:
                self._send_json(409, {"error": f"Course '{code}' already exists."})
                return

            course = Course(code, name, credits_val)
            courses[code] = course
            self._send_json(201, serialize_course(course))
            return

        # POST /students/<id>/enroll -> Enroll student in a course
        if len(parts) == 3 and parts[0] == "students" and parts[2] == "enroll":
            student = students.get(parts[1])
            if not student:
                self._send_json(404, {"error": "Student not found."})
                return

            data = self._read_json()
            if data is None:
                return

            code = str(data.get("course_code", "")).strip().upper()
            course = courses.get(code)
            if not course:
                self._send_json(404, {"error": f"Course '{code}' not found."})
                return

            if course in student.courses:
                self._send_json(
                    409,
                    {"error": f"{student.name} is already enrolled in {code}."},
                )
                return

            student.enroll_course(course)
            self._send_json(200, serialize_student(student))
            return

        self._send_json(404, {"error": "Endpoint not found."})

    # ---------------- PUT ----------------
    def do_PUT(self):
        parts = self._path_parts()

        # PUT /students/<id> -> Update student fields
        if len(parts) == 2 and parts[0] == "students":
            student = students.get(parts[1])
            if not student:
                self._send_json(404, {"error": "Student not found."})
                return

            data = self._read_json()
            if data is None:
                return

            for field in ("name", "email", "department"):
                if field in data:
                    value = str(data[field]).strip()
                    if not value:
                        self._send_json(400, {"error": f"Field '{field}' cannot be empty."})
                        return
                    setattr(student, field, value)

            self._send_json(200, serialize_student(student))
            return

        # PUT /students/<id>/grade -> Assign or update grade
        if len(parts) == 3 and parts[0] == "students" and parts[2] == "grade":
            student = students.get(parts[1])
            if not student:
                self._send_json(404, {"error": "Student not found."})
                return

            data = self._read_json()
            if data is None:
                return

            code = str(data.get("course_code", "")).strip().upper()
            course = courses.get(code)
            if not course:
                self._send_json(404, {"error": f"Course '{code}' not found."})
                return

            if course not in student.courses:
                self._send_json(
                    400,
                    {"error": f"{student.name} is not enrolled in {code}."},
                )
                return

            try:
                grade = float(data["grade"])
                if not (0.0 <= grade <= 4.0):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                self._send_json(400, {"error": "Grade must be a number between 0.0 and 4.0."})
                return

            student.assign_grade(course, grade)
            self._send_json(200, serialize_student(student))
            return

        self._send_json(404, {"error": "Endpoint not found."})

    # ---------------- DELETE ----------------
    def do_DELETE(self):
        parts = self._path_parts()

        # DELETE /students/<id> -> Delete a student
        if len(parts) == 2 and parts[0] == "students":
            sid = parts[1]
            if sid not in students:
                self._send_json(404, {"error": "Student not found."})
                return
            deleted = students.pop(sid)
            self._send_json(
                200,
                {"message": f"Student '{deleted.name}' ({sid}) deleted."},
            )
            return

        self._send_json(404, {"error": "Endpoint not found."})

    def log_message(self, format, *args):
        print(f"[API] {self.address_string()} - {format % args}")


def main(host: str = "127.0.0.1", port: int = 8000):
    load_sample_data()
    server = HTTPServer((host, port), StudentAPIHandler)
    print(f"Student API running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == "__main__":
    main()
