import tkinter as tk
from tkinter import messagebox, ttk

from aleyna import Course, Student


class StudentApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Student Management GUI")
        self.root.geometry("860x540")
        self.root.minsize(780, 480)

        self.students: list[Student] = []
        self.courses: list[Course] = []

        self._build_ui()
        self._load_sample_data()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # Two columns
        left = ttk.Frame(main)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        right = ttk.Frame(main)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # --- 1. Add Student ---
        s_frame = ttk.LabelFrame(left, text="Add Student", padding=8)
        s_frame.pack(fill=tk.X, pady=(0, 8))

        self.s_name = self._add_field(s_frame, "Name:", 0)
        self.s_email = self._add_field(s_frame, "Email:", 1)
        self.s_id = self._add_field(s_frame, "Student ID:", 2)
        self.s_dept = self._add_field(s_frame, "Department:", 3)

        ttk.Button(s_frame, text="Add Student", command=self.add_student).grid(
            row=4, column=0, columnspan=2, sticky=tk.EW, pady=(6, 0)
        )

        # --- 2. Add Course ---
        c_frame = ttk.LabelFrame(left, text="Add Course", padding=8)
        c_frame.pack(fill=tk.X, pady=(0, 8))

        self.c_code = self._add_field(c_frame, "Course Code:", 0)
        self.c_name = self._add_field(c_frame, "Course Name:", 1)
        self.c_credits = self._add_field(c_frame, "Credits:", 2)

        ttk.Button(c_frame, text="Add Course", command=self.add_course).grid(
            row=3, column=0, columnspan=2, sticky=tk.EW, pady=(6, 0)
        )

        # --- 3. Enroll & Assign Grade ---
        e_frame = ttk.LabelFrame(left, text="Enroll & Assign Grade", padding=8)
        e_frame.pack(fill=tk.X)

        ttk.Label(e_frame, text="Student:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.sel_student = ttk.Combobox(e_frame, state="readonly", width=25)
        self.sel_student.grid(row=0, column=1, sticky=tk.EW, pady=2, padx=(6, 0))
        self.sel_student.bind("<<ComboboxSelected>>", self._on_combobox_select)

        ttk.Label(e_frame, text="Course:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.sel_course = ttk.Combobox(e_frame, state="readonly", width=25)
        self.sel_course.grid(row=1, column=1, sticky=tk.EW, pady=2, padx=(6, 0))

        ttk.Button(e_frame, text="Enroll Course", command=self.enroll_course).grid(
            row=2, column=0, columnspan=2, sticky=tk.EW, pady=(6, 4)
        )

        ttk.Label(e_frame, text="Grade (0.0 - 4.0):").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.grade_entry = ttk.Entry(e_frame, width=12)
        self.grade_entry.grid(row=3, column=1, sticky=tk.EW, pady=2, padx=(6, 0))

        ttk.Button(e_frame, text="Assign Grade", command=self.assign_grade).grid(
            row=4, column=0, columnspan=2, sticky=tk.EW, pady=(6, 0)
        )

        e_frame.columnconfigure(1, weight=1)

        # --- Right Panel: Student List ---
        list_frame = ttk.LabelFrame(right, text="Students", padding=8)
        list_frame.pack(fill=tk.X, pady=(0, 8))

        self.student_listbox = tk.Listbox(list_frame, height=6)
        self.student_listbox.pack(fill=tk.X, expand=True)
        self.student_listbox.bind("<<ListboxSelect>>", self._on_list_select)

        # --- Right Panel: Selected Student Details ---
        info_frame = ttk.LabelFrame(right, text="Selected Student Details", padding=8)
        info_frame.pack(fill=tk.BOTH, expand=True)

        self.info_var = tk.StringVar(value="Select a student to view details.")
        ttk.Label(info_frame, textvariable=self.info_var, wraplength=480).pack(
            anchor=tk.W, pady=(0, 8)
        )

        columns = ("code", "name", "credits", "grade")
        self.course_tree = ttk.Treeview(
            info_frame, columns=columns, show="headings", height=8
        )
        self.course_tree.heading("code", text="Code")
        self.course_tree.heading("name", text="Course Name")
        self.course_tree.heading("credits", text="Credits")
        self.course_tree.heading("grade", text="Grade")

        self.course_tree.column("code", width=80, anchor=tk.CENTER)
        self.course_tree.column("name", width=230, anchor=tk.W)
        self.course_tree.column("credits", width=65, anchor=tk.CENTER)
        self.course_tree.column("grade", width=90, anchor=tk.CENTER)
        self.course_tree.pack(fill=tk.BOTH, expand=True)

        self.gpa_var = tk.StringVar(value="GPA: 0.00")
        ttk.Label(
            info_frame, textvariable=self.gpa_var, font=("Segoe UI", 10, "bold")
        ).pack(anchor=tk.E, pady=(8, 0))

        # Status bar
        self.status_var = tk.StringVar(value="Ready.")
        status_bar = ttk.Label(
            self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, padding=(8, 3)
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def _add_field(self, parent: ttk.LabelFrame, label: str, row: int) -> ttk.Entry:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, pady=2)
        entry = ttk.Entry(parent, width=27)
        entry.grid(row=row, column=1, sticky=tk.EW, pady=2, padx=(6, 0))
        parent.columnconfigure(1, weight=1)
        return entry

    def _load_sample_data(self):
        # Same sample data from aleyna.py
        c1 = Course("SV304", "Human Computer Interaction", 4)
        c2 = Course("AII201", "Artificial Intelligence", 3)
        self.courses.extend([c1, c2])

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
        self.students.append(student1)

        self._refresh_all(select_student_idx=0, select_course_idx=0)
        self.status_var.set("Loaded sample data from aleyna.py.")

    def _refresh_all(self, select_student_idx: int | None = None, select_course_idx: int | None = None):
        # Student listbox & combobox
        student_labels = [f"[{s.student_id}] {s.name}" for s in self.students]
        self.student_listbox.delete(0, tk.END)
        for s in self.students:
            self.student_listbox.insert(
                tk.END, f"[{s.student_id}] {s.name} — {s.department} (GPA: {s.calculate_gpa():.2f})"
            )

        self.sel_student["values"] = student_labels
        if select_student_idx is not None and 0 <= select_student_idx < len(self.students):
            self.sel_student.current(select_student_idx)
            self.student_listbox.selection_clear(0, tk.END)
            self.student_listbox.selection_set(select_student_idx)
            self._show_student_details(self.students[select_student_idx])

        # Course combobox
        course_labels = [str(c) for c in self.courses]
        self.sel_course["values"] = course_labels
        if select_course_idx is not None and 0 <= select_course_idx < len(self.courses):
            self.sel_course.current(select_course_idx)
        elif self.sel_course.current() == -1 and self.courses:
            self.sel_course.current(0)

    def _get_selected_student(self) -> Student | None:
        idx = self.sel_student.current()
        if idx < 0 or idx >= len(self.students):
            messagebox.showwarning("Selection Required", "Please select a student.")
            return None
        return self.students[idx]

    def _get_selected_course(self) -> Course | None:
        idx = self.sel_course.current()
        if idx < 0 or idx >= len(self.courses):
            messagebox.showwarning("Selection Required", "Please select a course.")
            return None
        return self.courses[idx]

    def _show_student_details(self, student: Student):
        self.info_var.set(student.get_info())
        for item in self.course_tree.get_children():
            self.course_tree.delete(item)
        for course, grade in student.courses.items():
            grade_text = f"{grade:.2f}" if grade is not None else "Not graded"
            self.course_tree.insert(
                "", tk.END, values=(course.course_code, course.course_name, course.credits, grade_text)
            )
        self.gpa_var.set(f"GPA: {student.calculate_gpa():.2f}")

    def _on_list_select(self, _event):
        sel = self.student_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        self.sel_student.current(idx)
        self._show_student_details(self.students[idx])

    def _on_combobox_select(self, _event):
        idx = self.sel_student.current()
        if 0 <= idx < len(self.students):
            self.student_listbox.selection_clear(0, tk.END)
            self.student_listbox.selection_set(idx)
            self._show_student_details(self.students[idx])

    def add_student(self):
        name = self.s_name.get().strip()
        email = self.s_email.get().strip()
        student_id = self.s_id.get().strip()
        department = self.s_dept.get().strip()

        if not all([name, email, student_id, department]):
            messagebox.showwarning("Missing Information", "Please fill in all student fields.")
            return

        if any(s.student_id == student_id for s in self.students):
            messagebox.showerror("Duplicate ID", f"Student ID '{student_id}' already exists.")
            return

        student = Student(name, email, student_id, department)
        self.students.append(student)

        for entry in (self.s_name, self.s_email, self.s_id, self.s_dept):
            entry.delete(0, tk.END)

        new_idx = len(self.students) - 1
        self._refresh_all(select_student_idx=new_idx, select_course_idx=self.sel_course.current())
        self.status_var.set(f"Added student: {student.name} ({student.student_id}).")

    def add_course(self):
        code = self.c_code.get().strip().upper()
        name = self.c_name.get().strip()
        credits_str = self.c_credits.get().strip()

        if not all([code, name, credits_str]):
            messagebox.showwarning("Missing Information", "Please fill in all course fields.")
            return

        try:
            credits_val = int(credits_str)
            if credits_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Credits", "Credits must be a positive integer.")
            return

        if any(c.course_code == code for c in self.courses):
            messagebox.showerror("Duplicate Course", f"Course code '{code}' already exists.")
            return

        course = Course(code, name, credits_val)
        self.courses.append(course)

        for entry in (self.c_code, self.c_name, self.c_credits):
            entry.delete(0, tk.END)

        new_idx = len(self.courses) - 1
        self._refresh_all(select_student_idx=self.sel_student.current(), select_course_idx=new_idx)
        self.status_var.set(f"Added course: {course}.")

    def enroll_course(self):
        student = self._get_selected_student()
        course = self._get_selected_course()
        if not student or not course:
            return

        if course in student.courses:
            messagebox.showinfo(
                "Already Enrolled",
                f"{student.name} is already enrolled in {course.course_code}.",
            )
            return

        student.enroll_course(course)
        self._refresh_all(
            select_student_idx=self.sel_student.current(),
            select_course_idx=self.sel_course.current(),
        )
        self.status_var.set(f"{student.name} enrolled in {course.course_code}.")

    def assign_grade(self):
        student = self._get_selected_student()
        course = self._get_selected_course()
        if not student or not course:
            return

        if course not in student.courses:
            messagebox.showerror(
                "Not Enrolled",
                f"{student.name} is not enrolled in {course.course_code}. Enroll first.",
            )
            return

        grade_str = self.grade_entry.get().strip().replace(",", ".")
        try:
            grade = float(grade_str)
            if not (0.0 <= grade <= 4.0):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Grade", "Grade must be a number between 0.0 and 4.0.")
            return

        student.assign_grade(course, grade)
        self.grade_entry.delete(0, tk.END)
        self._refresh_all(
            select_student_idx=self.sel_student.current(),
            select_course_idx=self.sel_course.current(),
        )
        self.status_var.set(
            f"Assigned grade {grade:.2f} to {student.name} for {course.course_code}."
        )


def main():
    root = tk.Tk()
    StudentApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
