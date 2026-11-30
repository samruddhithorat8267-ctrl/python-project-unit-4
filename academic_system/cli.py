"""Interactive text menu for the Student Academic Management System."""

from __future__ import annotations

from datetime import date

from .domain import AcademicError
from .service import AcademicSystem
from .storage import StorageError


class AcademicCli:
    """Small CLI adapter that keeps input/output separate from business rules."""

    def __init__(self, system: AcademicSystem | None = None) -> None:
        self.system = system or AcademicSystem()

    def run(self) -> None:
        print("\nStudent Academic Management System")
        while True:
            print("\n1 Add student  2 List students  3 Search/report  4 Update student")
            print("5 Delete student  6 Enter marks  7 Record attendance  8 Attendance report  0 Exit")
            choice = input("Choose an option: ").strip()
            try:
                if choice == "0":
                    print("Goodbye.")
                    return
                self._dispatch(choice)
            except (AcademicError, StorageError, ValueError) as exc:
                print(f"Error: {exc}")

    def _dispatch(self, choice: str) -> None:
        if choice == "1":
            student = self.system.add_student(input("Roll number: "), input("Name: "), input("Department: "))
            print(f"Added {student.name} ({student.roll_number}).")
        elif choice == "2":
            students = self.system.list_students()
            if not students:
                print("No student records yet.")
            for student in students:
                print(f"{student.roll_number} | {student.name} | {student.department}")
        elif choice == "3":
            print(self.system.search_student(input("Roll number: ")).display_report())
        elif choice == "4":
            roll = input("Roll number: ")
            name = input("New name (blank to keep): ").strip() or None
            department = input("New department (blank to keep): ").strip() or None
            print(f"Updated {self.system.update_student(roll, name=name, department=department).name}.")
        elif choice == "5":
            self.system.delete_student(input("Roll number to delete: "))
            print("Student and related attendance deleted.")
        elif choice == "6":
            roll = input("Roll number: ")
            subject = input("Subject: ")
            title = input("Assessment title: ")
            kind = input("Type (examination/coursework) [examination]: ").strip() or "examination"
            assessment = self.system.add_assessment(roll, subject, title, float(input("Marks (0-100): ")), kind)
            print(f"Saved. Grade: {assessment.grade}")
        elif choice == "7":
            roll = input("Roll number: ")
            subject = input("Subject: ")
            present = input("Present? (y/n): ").strip().lower()
            if present not in {"y", "n"}:
                raise ValueError("Enter y or n.")
            raw_date = input("Date YYYY-MM-DD (blank for today): ").strip()
            recorded = date.fromisoformat(raw_date) if raw_date else date.today()
            self.system.record_attendance(roll, subject, present == "y", recorded)
            print("Attendance recorded.")
        elif choice == "8":
            present, total, percentage = self.system.attendance_report(input("Roll number: "))
            print(f"Attendance: {present}/{total} present ({percentage:.1f}%).")
        else:
            print("Choose one of the listed options.")


def main() -> None:
    try:
        AcademicCli().run()
    except StorageError as exc:
        print(f"Unable to start because of a storage problem: {exc}")
