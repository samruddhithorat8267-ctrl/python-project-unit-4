"""Functional, persistence, and exception tests for the academic system."""

import tempfile
import unittest
from datetime import date
from pathlib import Path

from academic_system.domain import (Coursework, Examination, StudentNotFoundError,
                                    ValidationError, grade_for)
from academic_system.service import AcademicSystem
from academic_system.storage import CsvRepository


class AcademicSystemTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.system = AcademicSystem(CsvRepository(Path(self.temp_dir.name) / "data"))

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_search_update_and_delete_student(self) -> None:
        student = self.system.add_student("S-01", "Asha Rao", "Computer Science")
        self.assertIs(self.system.search_student("s-01"), student)
        self.system.update_student("S-01", name="Asha R.")
        self.assertEqual("Asha R.", self.system.search_student("S-01").name)
        self.system.delete_student("S-01")
        with self.assertRaises(StudentNotFoundError):
            self.system.search_student("S-01")

    def test_duplicate_roll_number_is_rejected(self) -> None:
        self.system.add_student("S-01", "Asha", "CS")
        with self.assertRaises(ValidationError):
            self.system.add_student("s-01", "Another", "Math")

    def test_assessments_validate_marks_average_and_grade(self) -> None:
        student = self.system.add_student("S-01", "Asha", "CS")
        exam = self.system.add_assessment("S-01", "Math", "Midterm", 84, "examination")
        coursework = self.system.add_assessment("S-01", "Math", "Project", 35, "coursework")
        self.assertIsInstance(exam, Examination)
        self.assertIsInstance(coursework, Coursework)
        self.assertEqual("A", exam.grade)
        self.assertEqual("F", coursework.grade)
        self.assertEqual(59.5, student.calculate_average())
        with self.assertRaises(ValidationError):
            self.system.add_assessment("S-01", "Math", "Invalid", 101)

    def test_assessment_polymorphism_and_grade_boundaries(self) -> None:
        self.assertEqual("A+", Examination("Science", "Final", 90).grade)
        self.assertEqual("F", Coursework("Science", "Quiz", 39.9).grade)
        self.assertEqual("E", Coursework("Science", "Quiz", 40).grade)
        self.assertEqual("F", grade_for(0))
        self.assertEqual("A+", grade_for(100))

    def test_attendance_report_duplicate_protection_and_delete_cleanup(self) -> None:
        self.system.add_student("S-01", "Asha", "CS")
        day = date(2026, 11, 30)
        self.system.record_attendance("S-01", "Math", True, day)
        self.system.record_attendance("S-01", "Math", False, date(2026, 12, 1))
        self.assertEqual((1, 2, 50.0), self.system.attendance_report("S-01"))
        with self.assertRaises(ValidationError):
            self.system.record_attendance("S-01", "Math", True, day)
        self.system.delete_student("S-01")
        self.assertEqual([], self.system.attendance)

    def test_csv_data_survives_reopening(self) -> None:
        self.system.add_student("S-02", "Dev Shah", "Physics")
        self.system.add_assessment("S-02", "Physics", "Final", 91)
        self.system.record_attendance("S-02", "Physics", True, date(2026, 11, 30))
        reopened = AcademicSystem(CsvRepository(Path(self.temp_dir.name) / "data"))
        student = reopened.search_student("S-02")
        self.assertEqual("Dev Shah", student.name)
        self.assertEqual(91.0, student.calculate_average())
        self.assertEqual((1, 1, 100.0), reopened.attendance_report("S-02"))

    def test_student_fields_are_encapsulated_and_validated(self) -> None:
        student = self.system.add_student("S-03", "Mina", "Biology")
        with self.assertRaises(ValidationError):
            student.name = "  "
        with self.assertRaises(TypeError):
            student.marks["Biology"] = ()  # type: ignore[index]


if __name__ == "__main__":
    unittest.main()