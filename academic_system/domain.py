"""Domain models for student, subject, assessment, and attendance data."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from types import MappingProxyType
from typing import Mapping


class AcademicError(Exception):
    """Base exception for expected academic-system errors."""


class ValidationError(AcademicError, ValueError):
    """Raised when input does not satisfy a domain rule."""


class StudentNotFoundError(AcademicError, LookupError):
    """Raised when a requested student does not exist."""


@dataclass
class Student:
    """A student record; fields are validated and exposed through properties."""

    _roll_number: str
    _name: str
    _department: str
    _marks: dict[str, list[Assessment]] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        self.roll_number = self._roll_number
        self.name = self._name
        self.department = self._department

    @property
    def roll_number(self) -> str:
        return self._roll_number

    @roll_number.setter
    def roll_number(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValidationError("Roll number cannot be empty.")
        self._roll_number = cleaned

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValidationError("Student name cannot be empty.")
        self._name = cleaned

    @property
    def department(self) -> str:
        return self._department

    @department.setter
    def department(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValidationError("Department cannot be empty.")
        self._department = cleaned

    @property
    def marks(self) -> Mapping[str, tuple[Assessment, ...]]:
        """Return a read-only snapshot so callers cannot bypass validation."""
        return MappingProxyType({subject: tuple(items) for subject, items in self._marks.items()})

    def add_assessment(self, assessment: Assessment) -> None:
        self._marks.setdefault(assessment.subject_name, []).append(assessment)

    def assessments(self) -> list[Assessment]:
        return [item for items in self._marks.values() for item in items]

    def calculate_average(self) -> float | None:
        scores = [item.score for item in self.assessments()]
        return sum(scores) / len(scores) if scores else None

    def display_report(self) -> str:
        average = self.calculate_average()
        lines = [f"Academic report: {self.name} ({self.roll_number})", f"Department: {self.department}"]
        if not self.assessments():
            lines.append("No marks recorded.")
        else:
            lines.append("Assessments:")
            lines.extend(
                f"  {item.subject_name} — {item.title}: {item.score:.1f}/100 ({item.grade})"
                for item in self.assessments()
            )
            lines.append(f"Overall average: {average:.2f}% | Grade: {grade_for(average or 0)}")
        return "\n".join(lines)


@dataclass(frozen=True)
class Subject:
    """A named academic subject."""

    name: str
    code: str = ""

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationError("Subject name cannot be empty.")


@dataclass(frozen=True)
class Attendance:
    """Attendance for one student on one date in one subject."""

    roll_number: str
    subject_name: str
    attended_on: date
    present: bool

    def __post_init__(self) -> None:
        if not self.roll_number.strip() or not self.subject_name.strip():
            raise ValidationError("Roll number and subject are required for attendance.")


@dataclass(frozen=True)
class Assessment(ABC):
    """Abstract assessment contract; subclasses define their own grade labels."""

    subject_name: str
    title: str
    score: float

    def __post_init__(self) -> None:
        if not self.subject_name.strip() or not self.title.strip():
            raise ValidationError("Subject and assessment title are required.")
        if not 0 <= float(self.score) <= 100:
            raise ValidationError("Marks must be between 0 and 100.")

    @property
    @abstractmethod
    def grade(self) -> str:
        """Return the assessment's grade label."""


@dataclass(frozen=True)
class Examination(Assessment):
    """Formal examination; grades use the standard percentage scale."""

    @property
    def grade(self) -> str:
        return grade_for(self.score)


@dataclass(frozen=True)
class Coursework(Assessment):
    """Coursework assessment with a pass threshold of 40 percent."""

    @property
    def grade(self) -> str:
        if self.score < 40:
            return "F"
        return grade_for(self.score)


def grade_for(score: float) -> str:
    """Map a validated percentage to a conventional letter grade."""
    if not 0 <= score <= 100:
        raise ValidationError("Marks must be between 0 and 100.")
    if score >= 90:
        return "A+"
    if score >= 80:
        return "A"
    if score >= 70:
        return "B"
    if score >= 60:
        return "C"
    if score >= 50:
        return "D"
    if score >= 40:
        return "E"
    return "F"