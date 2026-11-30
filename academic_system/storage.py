"""CSV persistence with defensive handling of filesystem and data errors."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from .domain import Attendance, Coursework, Examination, Student


class StorageError(Exception):
    """Raised when CSV data cannot be read or written safely."""


class CsvRepository:
    """Persist students, assessments, and attendance in separate CSV files."""

    STUDENT_FIELDS = ["roll_number", "name", "department"]
    MARK_FIELDS = ["roll_number", "type", "subject_name", "title", "score"]
    ATTENDANCE_FIELDS = ["roll_number", "subject_name", "attended_on", "present"]

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.students_file = self.data_dir / "students.csv"
        self.marks_file = self.data_dir / "marks.csv"
        self.attendance_file = self.data_dir / "attendance.csv"

    def _read(self, path: Path, fields: list[str]) -> list[dict[str, str]]:
        if not path.exists():
            return []
        try:
            with path.open("r", newline="", encoding="utf-8") as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != fields:
                    raise StorageError(f"Unexpected or missing CSV headers in {path}.")
                return [dict(row) for row in reader]
        except (OSError, csv.Error) as exc:
            raise StorageError(f"Could not read {path}: {exc}") from exc

    def _write(self, path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
        except (OSError, csv.Error) as exc:
            raise StorageError(f"Could not write {path}: {exc}") from exc

    def load_students(self) -> list[Student]:
        try:
            students = [Student(row["roll_number"], row["name"], row["department"])
                        for row in self._read(self.students_file, self.STUDENT_FIELDS)]
            for row in self._read(self.marks_file, self.MARK_FIELDS):
                student = next((item for item in students if item.roll_number == row["roll_number"]), None)
                if student is None:
                    continue
                assessment_type = row["type"]
                cls = Examination if assessment_type == "examination" else Coursework
                student.add_assessment(cls(row["subject_name"], row["title"], float(row["score"])))
            return students
        except (KeyError, ValueError) as exc:
            raise StorageError(f"Invalid student or marks data: {exc}") from exc

    def save_students(self, students: list[Student]) -> None:
        self._write(self.students_file, self.STUDENT_FIELDS, [
            {"roll_number": s.roll_number, "name": s.name, "department": s.department} for s in students
        ])
        marks: list[dict[str, object]] = []
        for student in students:
            for assessment in student.assessments():
                kind = "examination" if isinstance(assessment, Examination) else "coursework"
                marks.append({"roll_number": student.roll_number, "type": kind,
                              "subject_name": assessment.subject_name, "title": assessment.title,
                              "score": assessment.score})
        self._write(self.marks_file, self.MARK_FIELDS, marks)

    def load_attendance(self) -> list[Attendance]:
        try:
            return [Attendance(row["roll_number"], row["subject_name"],
                               date.fromisoformat(row["attended_on"]), row["present"].lower() == "true")
                    for row in self._read(self.attendance_file, self.ATTENDANCE_FIELDS)]
        except (KeyError, ValueError) as exc:
            raise StorageError(f"Invalid attendance data: {exc}") from exc

    def save_attendance(self, records: list[Attendance]) -> None:
        self._write(self.attendance_file, self.ATTENDANCE_FIELDS, [
            {"roll_number": item.roll_number, "subject_name": item.subject_name,
             "attended_on": item.attended_on.isoformat(), "present": str(item.present).lower()}
            for item in records
        ])