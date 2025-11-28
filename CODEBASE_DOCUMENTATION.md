# SWATS Codebase Documentation

This document provides a detailed overview of the Student Wellbeing Analytics & Tracking System (SWATS) codebase. It outlines the file structure and describes the purpose, classes, and functions within each file.

## 1. File Structure

```
src/
├── api/                    # API Routes (Blueprints)
│   ├── admin.py            # User management endpoints
│   ├── analytics.py        # Risk and Academic analytics endpoints
│   ├── attendance.py       # Attendance submission and updates
│   ├── auth.py             # Login and Context Switching
│   ├── decorators.py       # @requires_role decorator
│   ├── enrollment.py       # Course/Module enrollment endpoints
│   ├── grades.py           # Grade management endpoints
│   ├── modules.py          # Module Leader dashboard endpoints
│   ├── surveys.py          # Student survey endpoints
│   └── ui.py               # Frontend HTML rendering routes
├── core/                   # Core infrastructure
│   └── security.py         # Password hashing and validation
├── models/                 # SQLAlchemy Database Models
│   ├── attendance.py       # AttendanceRegister model
│   ├── base.py             # Base declarative model
│   ├── course.py           # Course model
│   ├── enrollment.py       # StudentModule association
│   ├── grade.py            # ModuleGrade model
│   ├── mixins.py           # SoftDeleteMixin
│   ├── module.py           # Module model
│   ├── student.py          # Student model
│   ├── survey.py           # WellbeingSurvey model
│   └── user.py             # User model
├── repositories/           # Data Access Layer
│   ├── base.py             # Generic BaseRepository
│   ├── attendance_repository.py
│   ├── grade_repository.py
│   ├── module_repository.py
│   ├── student_repository.py
│   ├── survey_repository.py
│   └── user_repository.py
├── services/               # Business Logic Layer
│   ├── admin_service.py    # User creation/deletion logic
│   ├── analytics_service.py# Risk calculation and data aggregation
│   ├── anonymization_service.py # PII removal and hashing
│   ├── attendance_service.py # Attendance rules and import
│   ├── auth_service.py     # Authentication logic
│   ├── enrollment_service.py # Enrollment logic
│   ├── grade_service.py    # Grade updates
│   ├── module_service.py   # Module dashboard logic
│   ├── survey_service.py   # Survey submission/skipping
│   └── token_service.py    # JWT generation/decoding
└── templates/              # HTML Templates (Jinja2)
    ├── academic_analytics.html
    ├── admin.html
    ├── analytics.html
    ├── base.html
    ├── dashboard.html
    ├── enrollment.html
    ├── leader.html
    ├── login.html
    └── survey.html
```

## 2. Detailed File Breakdown

### 2.1 Core (`src/core`)

#### `security.py`
Handles security-related functions, primarily password management.
*   **Class `PasswordService`**:
    *   `validate_password(password: str)`: Enforces regex policy (8+ chars, 1 letter, 1 number, 1 special).
    *   `hash_password(password: str) -> str`: Hashes password using Bcrypt.
    *   `verify_password(plain: str, hashed: str) -> bool`: Verifies password against hash.

### 2.2 Models (`src/models`)
Defines the database schema using SQLAlchemy.

*   **`user.py`**:
    *   **Class `User`**: Represents a system user.
        *   Fields: `user_id`, `username`, `password_hash`, `roles` (JSON), `first_name`, `last_name`.
        *   Inherits `SoftDeleteMixin`.
*   **`student.py`**:
    *   **Class `Student`**: Extends User for student-specific data.
        *   Fields: `student_id` (FK), `course_code`, `current_risk_score`, `consecutive_misses`.
*   **`course.py`**:
    *   **Class `Course`**: Represents an academic course (e.g., "Computer Science").
        *   Fields: `course_code`, `name`, `director_user_id`.
*   **`module.py`**:
    *   **Class `Module`**: Represents a module (e.g., "CS101").
        *   Fields: `module_code`, `course_code`, `leader_user_id`.
*   **`attendance.py`**:
    *   **Class `AttendanceRegister`**: A single attendance record.
        *   Fields: `student_id`, `module_code`, `session_date`, `status` (PRESENT/ABSENT), `source` (MANUAL/IMPORT).
*   **`grade.py`**:
    *   **Class `ModuleGrade`**: A final grade for a module.
        *   Fields: `student_id`, `module_code`, `final_grade`.
*   **`survey.py`**:
    *   **Class `WellbeingSurvey`**: Weekly wellbeing check-in.
        *   Fields: `week`, `year`, `status` (PENDING/COMPLETED/SKIPPED), `stress` (1-5), `sleep` (0-24).
*   **`enrollment.py`**:
    *   **Class `StudentModule`**: Many-to-Many link between Student and Module.

### 2.3 Repositories (`src/repositories`)
Abstracts database queries.

*   **`base.py`**:
    *   **Class `BaseRepository[T]`**: Generic CRUD operations.
        *   `create(obj)`, `get_by_id(id)`, `save(obj)`, `delete(obj)`.
*   **`user_repository.py`**:
    *   `get_by_username(username)`: Fetches user by unique username.
*   **`attendance_repository.py`**:
    *   `get_collision(student_id, module_code, date)`: Checks for existing records to prevent duplicates.
    *   `get_by_student_module(...)`: Fetches history for a student in a module.
*   **`module_repository.py`**:
    *   `get_by_leader(leader_id)`: Fetches modules assigned to a specific staff member.
*   **`survey_repository.py`**:
    *   `get_by_student_week(...)`: Fetches a specific weekly survey.

### 2.4 Services (`src/services`)
Contains the business logic of the application.

*   **`auth_service.py`**:
    *   `login(username, password, role)`: Authenticates user, verifies password, checks role, and issues JWT. Handles "Context Selection" for multi-role users.
*   **`analytics_service.py`**:
    *   `get_correlations(role, user_id)`: Returns anonymized data for Directors (Bubble Chart).
    *   `get_risk_list(role, user_id)`: Returns "At Risk" students. Full names for Officers, anonymized for Directors.
    *   `get_student_details(student_id)`: Aggregates Grades, Attendance, and Surveys for a detailed view.
    *   `get_academic_list(user_id)`: Returns academic-only data (No Risk Scores) for Directors.
*   **`survey_service.py`**:
    *   `submit_response(...)`: Updates survey to COMPLETED with stress/sleep data.
    *   `skip_survey(...)`: Updates survey to SKIPPED and increments `consecutive_misses`.
*   **`attendance_service.py`**:
    *   `submit_register(...)`: Bulk upsert of attendance records for a lecture. Enforces "Manual Wins" logic.
    *   `import_attendance(...)`: CSV import logic.
*   **`admin_service.py`**:
    *   `create_user(...)`: Creates User and optional Student record.
    *   `soft_delete_user(...)`: Sets `is_active=False`.
*   **`anonymization_service.py`**:
    *   `anonymize_student(...)`: Removes PII and optionally hashes Student ID.
*   **`token_service.py`**:
    *   `create_token(...)`: Generates HS256 JWT.
    *   `decode_token(...)`: Validates and decodes JWT.

### 2.5 API (`src/api`)
Flask-Smorest Blueprints defining REST endpoints.

*   **`auth.py`**: `/auth/login` (POST).
*   **`analytics.py`**:
    *   `/analytics/correlations` (GET): Director view.
    *   `/analytics/risk-list` (GET): Officer/Director view.
    *   `/analytics/student/<id>` (GET): Detailed view.
*   **`surveys.py`**:
    *   `/surveys/` (POST): Submit survey.
    *   `/surveys/<id>/skip` (POST): Skip survey.
*   **`admin.py`**:
    *   `/admin/users` (POST): Create user.
    *   `/admin/users/import` (POST): Bulk CSV import.
*   **`attendance.py`**:
    *   `/attendance/submit-register` (POST): Leader register submission.
    *   `/attendance/import` (POST): Officer CSV import.
*   **`enrollment.py`**:
    *   `/enrollment/course` (POST): Assign student to course.
    *   `/enrollment/module` (POST): Assign student to module.
*   **`ui.py`**:
    *   Maps routes like `/login`, `/dashboard`, `/admin` to their respective HTML templates.

### 2.6 Templates (`src/templates`)
Jinja2 HTML files for the frontend.

*   **`base.html`**: Layout template with common `<head>` and scripts.
*   **`login.html`**: Login form with Context Switcher.
*   **`dashboard.html`**: Student dashboard (Radar chart, Survey).
*   **`analytics.html`**: Risk Analytics (Bubble chart, Risk List).
*   **`academic_analytics.html`**: Academic Analytics (Grades, Attendance, No Risk).
*   **`admin.html`**: User management and imports.
*   **`leader.html`**: Module Leader dashboard (My Modules, Register).
*   **`enrollment.html`**: Director enrollment interface.
