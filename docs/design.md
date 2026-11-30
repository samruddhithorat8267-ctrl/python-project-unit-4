# Design and Technical Documentation

## Problem analysis

The system replaces scattered procedural operations with cohesive objects and explicit responsibilities. It supports student records, marks and grades, attendance tracking, academic reports, and persistent CSV storage.

### Requirements

- Add, search, list, update, and delete student records.
- Record examination and coursework marks, reject scores outside 0–100, and calculate average and letter grade.
- Record attendance by student, subject, and date; prevent duplicate daily entries and report attendance percentage.
- Preserve student, marks, and attendance data across application restarts.
- Report understandable validation, missing-record, and file/storage errors without crashing the menu.

### Design decisions

- A student roll number is the unique identifier (case-insensitive comparison).
- An overall marks average is the arithmetic mean of all recorded assessments.
- Grades: A+ (90–100), A (80–89.99), B (70–79.99), C (60–69.99), D (50–59.99), E (40–49.99), F (below 40). Coursework explicitly uses F below 40.
- Attendance percentage is present sessions divided by all recorded sessions. No records yields 0%.
- CSV files are human-readable, dependency-free storage for this classroom-sized application.

## Class diagram

```mermaid
classDiagram
    class Student {
      -str _roll_number
      -str _name
      -str _department
      -dict _marks
      +add_assessment(Assessment)
      +calculate_average() float
      +display_report() str
    }
    class Subject {
      +str name
      +str code
    }
    class Attendance {
      +str roll_number
      +str subject_name
      +date attended_on
      +bool present
    }
    class Assessment {
      <<abstract>>
      +str subject_name
      +str title
      +float score
      +grade str*
    }
    class Examination {
      +grade str
    }
    class Coursework {
      +grade str
    }
    class AcademicSystem {
      +add_student(...)
      +search_student(roll_number)
      +update_student(...)
      +delete_student(roll_number)
      +add_assessment(...)
      +record_attendance(...)
      +attendance_report(roll_number)
    }
    class CsvRepository {
      +load_students()
      +save_students(students)
      +load_attendance()
      +save_attendance(records)
    }
    Assessment <|-- Examination
    Assessment <|-- Coursework
    Student "1" *-- "0..*" Assessment : owns
    AcademicSystem "1" o-- "0..*" Student : manages
    AcademicSystem "1" o-- "0..*" Attendance : manages
    AcademicSystem --> CsvRepository : persists through
    Attendance --> Student : references roll number
    Assessment --> Subject : subject name
```

`Subject` is a validated domain value represented by its name in the CSV-backed MVP; assessments and attendance reference that subject name. A future version could promote subjects into a managed catalog with stable subject codes.

## Flowcharts

### Add student

```mermaid
flowchart TD
    A([Start]) --> B[/Enter roll number, name, department/]
    B --> C{Fields valid?}
    C -- No --> D[Show validation error] --> Z([Return to menu])
    C -- Yes --> E{Roll number already exists?}
    E -- Yes --> F[Show duplicate error] --> Z
    E -- No --> G[Create Student object]
    G --> H[Save students CSV]
    H --> I{Save succeeded?}
    I -- No --> J[Show storage error] --> Z
    I -- Yes --> K[Confirm addition] --> Z
```

### Search student

```mermaid
flowchart TD
    A([Start]) --> B[/Enter roll number/]
    B --> C[Search case-insensitively]
    C --> D{Student found?}
    D -- No --> E[Show missing-record message] --> Z([Return to menu])
    D -- Yes --> F[Build academic report]
    F --> G{Assessments available?}
    G -- No --> H[Report no marks] --> Z
    G -- Yes --> I[Show scores, grades, and average] --> Z
```

### Calculate grades

```mermaid
flowchart TD
    A([Start]) --> B[/Enter student, subject, title, type, score/]
    B --> C{Student exists?}
    C -- No --> D[Show missing-record error] --> Z([Return to menu])
    C -- Yes --> E{Score is 0 through 100?}
    E -- No --> F[Reject invalid marks] --> Z
    E -- Yes --> G{Assessment type valid?}
    G -- No --> H[Show type error] --> Z
    G -- Yes --> I[Create Examination or Coursework]
    I --> J[Polymorphically calculate grade]
    J --> K[Persist and display grade] --> Z
```

### Attendance tracking

```mermaid
flowchart TD
    A([Start]) --> B[/Enter roll, subject, present status, optional date/]
    B --> C{Student exists and inputs valid?}
    C -- No --> D[Show validation or missing-record error] --> Z([Return to menu])
    C -- Yes --> E{Duplicate for student, subject, date?}
    E -- Yes --> F[Reject duplicate] --> Z
    E -- No --> G[Create Attendance record]
    G --> H[Save attendance CSV]
    H --> I{Save succeeded?}
    I -- No --> J[Show storage error] --> Z
    I -- Yes --> K[Confirm attendance] --> Z
```

## Pseudocode

```text
START application
  LOAD students, marks, and attendance from CSV
  REPEAT
    DISPLAY menu
    READ choice
    IF choice is add:
      READ profile fields; validate; reject duplicate roll number
      CREATE Student; SAVE students and marks
    ELSE IF choice is search/report:
      FIND student by roll number or report missing record
      DISPLAY profile, each assessment, average, and grade
    ELSE IF choice is marks:
      FIND student; validate assessment type and score in [0, 100]
      CREATE corresponding Assessment subtype; calculate grade; SAVE
    ELSE IF choice is attendance:
      FIND student; validate date/status; reject duplicate session; SAVE
    ELSE IF choice is attendance report:
      COUNT present and total records; calculate present / total * 100
    ELSE IF choice is update/delete/list:
      APPLY requested student-record operation; SAVE related data
    ELSE IF choice is exit:
      STOP
    END IF
    DISPLAY expected validation/storage errors without terminating menu
  UNTIL exit
END
```

## Testing report

The automated suite in `tests/test_academic_system.py` covers functional behavior and expected failures:

| Area | Test coverage |
|---|---|
| Student management | Add, case-insensitive search, update, delete |
| Duplicate/missing records | Duplicate roll number rejected; deleted record not found |
| Marks and grades | Bounds checking, average, grade boundaries, subtype polymorphism |
| Encapsulation | Invalid property assignment rejected; marks snapshot cannot be mutated |
| Attendance | Percentage, duplicate session prevention, deletion cleanup |
| File handling | Student, assessment, and attendance data survive repository reload |

Run the suite with `python -m unittest discover -s tests -v`. Verified in Python 3.14.6: **7 tests passed**. Manual CLI user testing was not performed; for a submission, walk through add → marks → report → attendance → restart → search → delete and record the tester/date and observations.

## Exception handling report

| Condition | Handling |
|---|---|
| Blank roll/name/department/subject/title | `ValidationError`; user sees an error and returns to menu |
| Marks below 0 or above 100 | `ValidationError`; invalid assessment is not saved |
| Unknown assessment type | `ValidationError` with accepted type names |
| Missing student | `StudentNotFoundError`; report/action stops safely |
| Duplicate roll number or attendance session | `ValidationError`; existing data is retained |
| Invalid numeric marks/date/menu input | `ValueError` handled by CLI; user may retry |
| CSV permission, read, write, or malformed data issue | `StorageError` is raised with file context and reported to user |

## Limitations and future work

This teaching implementation is a single-user local application. Production use would require authentication, authorization, privacy controls, database transactions, audit logs, concurrent-update protection, backups, and formal data-retention policies. Candidate extensions include subject catalog management, per-subject averages, CSV export reports, and a graphical/web interface.