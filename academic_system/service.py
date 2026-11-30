"""Application use cases, independent of the command-line interface."""

from __future__ import annotations

from datetime import date

from .domain import (Attendance, Coursework, Examination, Student, StudentNotFoundError,
                     ValidationError)
from .storage import CsvRepository


class AcademicSystem:
    """Coordinates student, marks, attendance, and persistence operations."""

    def __init__(self, repository: CsvRepository | None = None) -> None:
        self.repository = repository or CsvRepository()
        self.students = self.repository.load_students()
        self.attendance = self.repository.load_attendance()

    def add_student(self, roll_number: str, name: str, department: str) -> Student:
        if any(s.roll_number.casefold() == roll_number.strip().casefold() for s in self.students):
            raise ValidationError(f"Roll number '{roll_number}' already exists.")
        student = Student(roll_number, name, department)
        self.students.append(student)
        self._save_students()
        return student

    def search_student(self, roll_number: str) -> Student:
        student = next((s for s in self.students if s.roll_number.casefold() == roll_number.strip().casefold()), None)
        if student is None:
            raise StudentNotFoundError(f"No student found with roll number '{roll_number}'.")
        return student

    def list_students(self) -> list[Student]:
        return sorted(self.students, key=lambda s: s.roll_number.casefold())

    def update_student(self, roll_number: str, *, name: str | None = None,
                       department: str | None = None) -> Student:
        student = self.search_student(roll_number)
        if name is not None:
            student.name = name
        if department is not None:
            student.department = department
        self._save_students()
        return student

    def delete_student(self, roll_number: str) -> None:
        student = self.search_student(roll_number)
        self.students.remove(student)
        self.attendance = [a for a in self.attendance if a.roll_number != student.roll_number]
        self._save_students()
        self.repository.save_attendance(self.attendance)

    def add_assessment(self, roll_number: str, subject_name: str, title: str,
                       score: float, assessment_type: str = "examination") -> Examination | Coursework:
        student = self.search_student(roll_number)
        kind = assessment_type.strip().lower()
        if kind not in {"examination", "coursework"}:
            raise ValidationError("Assessment type must be 'examination' or 'coursework'.")
        cls = Examination if kind == "examination" else Coursework
        assessment = cls(subject_name, title, float(score))
        student.add_assessment(assessment)
        self._save_students()
        return assessment

    def record_attendance(self, roll_number: str, subject_name: str, present: bool,
                          attended_on: date | None = None) -> Attendance:
        student = self.search_student(roll_number)
        record = Attendance(student.roll_number, subject_name.strip(), attended_on or date.today(), bool(present))
        if any(a.roll_number == record.roll_number and a.subject_name.casefold() == record.subject_name.casefold()
               and a.attended_on == record.attended_on for a in self.attendance):
            raise ValidationError("Attendance for this student, subject, and date is already recorded.")
        self.attendance.append(record)
        self.repository.save_attendance(self.attendance)
        return record

    def attendance_report(self, roll_number: str) -> tuple[int, int, float]:
        student = self.search_student(roll_number)
        records = [a for a in self.attendance if a.roll_number == student.roll_number]
        present_count = sum(item.present for item in records)
        total = len(records)
        percentage = (present_count / total * 100) if total else 0.0
        return present_count, total, percentage

    def _save_students(self) -> None:
        self.repository.save_students(self.students)