# Student Academic Management System

A console-based Python application demonstrating object-oriented software development. It manages student profiles, examination/coursework marks, grades, and attendance. Data is saved locally as CSV files and reloaded when the application starts.

## Requirements

- Python 3.10 or later
- No third-party packages

## Run

Open a terminal in the project directory and run:

```text
python -m academic_system
```

The first write creates `data/students.csv`, `data/marks.csv`, and `data/attendance.csv`. Choose a number from the menu; enter `0` to exit. Marks use a 0–100 percentage scale. Attendance dates use `YYYY-MM-DD`.

## Test

```text
python -m unittest discover -s tests -v
```

## OOP concepts demonstrated

- **Encapsulation:** `Student` validates profile fields and exposes marks as a read-only snapshot.
- **Abstraction:** `Assessment` is an abstract base class defining the `grade` contract.
- **Inheritance:** `Examination` and `Coursework` inherit from `Assessment`.
- **Polymorphism:** each assessment subtype implements its own `grade` property.
- **Composition:** `Student` owns assessments; `AcademicSystem` coordinates students, attendance, and the repository.
- **Separation of concerns:** domain models, service/use cases, CSV persistence, and CLI are separate modules.

## Project layout

- `academic_system/domain.py` — validated models and grade rules
- `academic_system/service.py` — system operations and business rules
- `academic_system/storage.py` — CSV loading/saving and storage errors
- `academic_system/cli.py` — interactive menu
- `tests/test_academic_system.py` — functional, exception, and persistence tests
- `docs/design.md` — problem analysis, UML, flowcharts, pseudocode, and reports

Records are stored in the local `data/` directory. Back up these CSV files to preserve data. This learning project does not include authentication or concurrent-user locking and should not be used for sensitive production records without additional security controls.