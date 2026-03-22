import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = "students.db"


class StudentManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("980x620")
        self.root.configure(padx=12, pady=12)

        self.create_database()
        self.create_variables()
        self.create_ui()
        self.reorder_and_resequence()
        self.load_students()

    def create_database(self):
        self.conn = sqlite3.connect(DB_NAME)
        self.cursor = self.conn.cursor()
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                roll_no TEXT UNIQUE NOT NULL,
                course TEXT NOT NULL,
                year TEXT NOT NULL,
                phone TEXT,
                email TEXT
            )
            """
        )
        self.conn.commit()

    def create_variables(self):
        self.name_var = tk.StringVar()
        self.roll_var = tk.StringVar()
        self.course_var = tk.StringVar()
        self.year_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.selected_student_id = None

    def create_ui(self):
        title = tk.Label(
            self.root,
            text="Student Management System",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=(0, 12))

        main_frame = tk.Frame(self.root)
        main_frame.pack(fill="both", expand=True)

        # Left form section
        form_frame = tk.LabelFrame(main_frame, text="Student Details", padx=12, pady=12)
        form_frame.pack(side="left", fill="y", padx=(0, 10))

        self.add_label_entry(form_frame, "Name", self.name_var, 0)
        self.add_label_entry(form_frame, "Roll No", self.roll_var, 1)
        self.add_label_entry(form_frame, "Course", self.course_var, 2)
        self.add_label_entry(form_frame, "Year", self.year_var, 3)
        self.add_label_entry(form_frame, "Phone", self.phone_var, 4)
        self.add_label_entry(form_frame, "Email", self.email_var, 5)

        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=12)

        tk.Button(button_frame, text="Add", width=12, command=self.add_student).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(button_frame, text="Update", width=12, command=self.update_student).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(button_frame, text="Delete", width=12, command=self.delete_student).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(button_frame, text="Clear", width=12, command=self.clear_fields).grid(row=1, column=1, padx=5, pady=5)

        # Right table section
        right_frame = tk.Frame(main_frame)
        right_frame.pack(side="right", fill="both", expand=True)

        search_frame = tk.Frame(right_frame)
        search_frame.pack(fill="x", pady=(0, 8))

        tk.Label(search_frame, text="Search by Name or Roll No:", font=("Arial", 11)).pack(side="left")
        tk.Entry(search_frame, textvariable=self.search_var, width=30).pack(side="left", padx=8)
        tk.Button(search_frame, text="Search", command=self.search_student).pack(side="left", padx=4)
        tk.Button(search_frame, text="Show All", command=self.load_students).pack(side="left")

        table_frame = tk.Frame(right_frame)
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "name", "roll_no", "course", "year", "phone", "email")
        self.student_table = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.student_table.heading(col, text=col.replace("_", " ").title())

        self.student_table.column("id", width=50, anchor="center")
        self.student_table.column("name", width=150)
        self.student_table.column("roll_no", width=100, anchor="center")
        self.student_table.column("course", width=120, anchor="center")
        self.student_table.column("year", width=80, anchor="center")
        self.student_table.column("phone", width=120, anchor="center")
        self.student_table.column("email", width=180)

        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.student_table.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.student_table.xview)
        self.student_table.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.student_table.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        self.student_table.bind("<ButtonRelease-1>", self.get_selected_row)

    def add_label_entry(self, parent, label_text, variable, row):
        tk.Label(parent, text=label_text, font=("Arial", 11)).grid(row=row, column=0, sticky="w", pady=6)
        tk.Entry(parent, textvariable=variable, width=28, font=("Arial", 11)).grid(row=row, column=1, pady=6, padx=8)

    def validate_inputs(self):
        name = self.name_var.get().strip()
        roll_no = self.roll_var.get().strip()
        course = self.course_var.get().strip()
        year = self.year_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()

        if not name or not roll_no or not course or not year:
            messagebox.showerror("Input Error", "Name, Roll No, Course, and Year are required.")
            return False

        if not all(ch.isalpha() or ch.isspace() for ch in name):
            messagebox.showerror("Invalid Name", "Name should contain only letters and spaces.")
            return False

        if not roll_no.isdigit():
            messagebox.showerror("Invalid Roll No", "Roll No should contain only numbers.")
            return False

        if not all(ch.isalpha() or ch.isspace() for ch in course):
            messagebox.showerror("Invalid Course", "Course should contain only letters and spaces.")
            return False

        if not year.isdigit() or len(year) != 4:
            messagebox.showerror("Invalid Year", "Year should be a 4-digit number.")
            return False

        if phone and (not phone.isdigit() or len(phone) != 10):
            messagebox.showerror("Invalid Phone", "Phone number must be exactly 10 digits.")
            return False

        if email and ("@" not in email or "." not in email.split("@")[-1]):
            messagebox.showerror("Invalid Email", "Please enter a valid email address.")
            return False

        return True

    def add_student(self):
        if not self.validate_inputs():
            return

        try:
            self.cursor.execute("SELECT COUNT(*) FROM students")
            next_id = self.cursor.fetchone()[0] + 1

            self.cursor.execute(
                "INSERT INTO students (id, name, roll_no, course, year, phone, email) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    next_id,
                    self.name_var.get().strip(),
                    self.roll_var.get().strip(),
                    self.course_var.get().strip(),
                    self.year_var.get().strip(),
                    self.phone_var.get().strip(),
                    self.email_var.get().strip(),
                ),
            )
            self.conn.commit()
            self.reorder_and_resequence()
            messagebox.showinfo("Success", "Student added successfully.")
            self.load_students()
            self.clear_fields()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate Roll No", "This roll number already exists.")

    def load_students(self):
        self.student_table.delete(*self.student_table.get_children())
        self.cursor.execute("SELECT * FROM students ORDER BY id ASC")
        for row in self.cursor.fetchall():
            self.student_table.insert("", "end", values=row)

    def get_selected_row(self, event):
        selected = self.student_table.focus()
        if not selected:
            return

        data = self.student_table.item(selected, "values")
        if not data:
            return

        self.selected_student_id = data[0]
        self.name_var.set(data[1])
        self.roll_var.set(data[2])
        self.course_var.set(data[3])
        self.year_var.set(data[4])
        self.phone_var.set(data[5])
        self.email_var.set(data[6])

    def update_student(self):
        if not self.selected_student_id:
            messagebox.showwarning("Select Student", "Please select a student record to update.")
            return

        if not self.validate_inputs():
            return

        try:
            self.cursor.execute(
                """
                UPDATE students
                SET name = ?, roll_no = ?, course = ?, year = ?, phone = ?, email = ?
                WHERE id = ?
                """,
                (
                    self.name_var.get().strip(),
                    self.roll_var.get().strip(),
                    self.course_var.get().strip(),
                    self.year_var.get().strip(),
                    self.phone_var.get().strip(),
                    self.email_var.get().strip(),
                    self.selected_student_id,
                ),
            )
            self.conn.commit()
            self.reorder_and_resequence()
            messagebox.showinfo("Updated", "Student record updated successfully.")
            self.load_students()
            self.clear_fields()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate Roll No", "This roll number already exists.")

    def delete_student(self):
        if not self.selected_student_id:
            messagebox.showwarning("Select Student", "Please select a student record to delete.")
            return

        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this student?")
        if confirm:
            self.cursor.execute("DELETE FROM students WHERE id = ?", (self.selected_student_id,))
            self.conn.commit()
            self.reorder_and_resequence()
            messagebox.showinfo("Deleted", "Student record deleted successfully.")
            self.load_students()
            self.clear_fields()

    def search_student(self):
        keyword = self.search_var.get().strip()
        self.student_table.delete(*self.student_table.get_children())

        self.cursor.execute(
            "SELECT * FROM students WHERE LOWER(name) = LOWER(?) OR roll_no = ? ORDER BY id ASC",
            (keyword, keyword),
        )
        results = self.cursor.fetchall()

        if not results:
            messagebox.showinfo("No Results", "No matching student record found.")
            return

        for row in results:
            self.student_table.insert("", "end", values=row)

    def reorder_and_resequence(self):
        self.cursor.execute(
            "SELECT id, name, roll_no, course, year, phone, email FROM students ORDER BY LOWER(name) ASC, roll_no ASC"
        )
        rows = self.cursor.fetchall()

        for index, row in enumerate(rows, start=1):
            old_id = row[0]
            self.cursor.execute(
                "UPDATE students SET id = ? WHERE id = ?",
                (-index, old_id),
            )

        for index in range(1, len(rows) + 1):
            self.cursor.execute(
                "UPDATE students SET id = ? WHERE id = ?",
                (index, -index),
            )

        self.conn.commit()

    def clear_fields(self):
        self.name_var.set("")
        self.roll_var.set("")
        self.course_var.set("")
        self.year_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.selected_student_id = None

    def __del__(self):
        try:
            self.conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementSystem(root)
    root.mainloop()
