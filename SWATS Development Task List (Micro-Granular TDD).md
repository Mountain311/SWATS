# **SWATS Development Task List (Micro-Granular TDD)**

Based on: SRS v23.3 (Complete Master)  
Methodology: Strict Test-Driven Development (Red-Green-Refactor)  
Architectural Style: Enterprise 3-Tier (Blueprint/Router -> Service -> Repository -> Database)

## **1. Environment & Infrastructure Setup**

* **Project Initialization**  
  * [x] Initialize Git repository (git init).  
  * [x] Create .gitignore (Python, Coverage, PyCharm/VSCode).  
  * [x] Create README.md with project scope.  
* **Dependency Management (Poetry)**  
  * [x] Install poetry.  
  * [x] Initialize pyproject.toml.  
  * [x] Add dependency: flask.  
  * [x] Add dependency: sqlalchemy.  
  * [x] Add dependency: pydantic.  
  * [x] Add dependency: alembic.  
  * [x] Add dependency: bcrypt.  
  * [x] Add dependency: pyjwt.  
  * [x] Add dependency: flask-smorest (OpenAPI).  
* **Development Tools Configuration**  
  * [x] Install dev-dependency: black.  
  * [x] Configure pyproject.toml for black (line-length 88).  
  * [x] Install dev-dependency: flake8.  
  * [x] Create .flake8 config file.  
  * [x] Install dev-dependency: mypy.  
  * [x] Configure mypy.ini (strict mode).  
* **Testing Suite Setup**  
  * [x] Install dev-dependency: pytest.  
  * [x] Install dev-dependency: pytest-cov.  
  * [x] Create pytest.ini configuration.  
* **Directory Structure Creation**  
  * [x] Create src/api (Blueprints).  
  * [x] Create src/core (Config/Security).  
  * [x] Create src/domain (Pydantic DTOs).  
  * [x] Create src/models (SQLAlchemy ORM).  
  * [x] Create src/repositories (Data Access).  
  * [x] Create src/services (Business Logic).  
  * [x] Create tests/unit.  
  * [x] Create tests/integration.  
  * [x] Create tests/e2e.  
* **Test Fixtures**  
  * [x] Create tests/conftest.py.  
  * [x] Define db_session fixture (scope=function).  
  * [x] Configure sqlite:///:memory: engine for tests.

## **2. Core Domain & Data Access Layer (OOP)**

* **Soft Delete Mechanism**  
  * [x] **(Red)** Create tests/unit/test_mixins.py: Test SoftDeleteMixin defaults is_active=True.  
  * [x] **(Green)** Implement src/models/mixins.py: Define SoftDeleteMixin class.  
  * [x] **(Refactor)** Add type hints to mixin.  
* **Base Domain Models**  
  * [x] **(Green)** Implement src/models/base.py (Declarative Base).  
  * [x] **(Green)** Implement src/models/config.py: SystemConfig model.  
  * [x] **(Green)** Implement src/models/user.py: User model (with SoftDeleteMixin).  
* **Academic Domain Models**  
  * [x] **(Green)** Implement src/models/student.py: Student model (FK -> User).  
  * [x] **(Green)** Implement src/models/course.py: Course model.  
  * [x] **(Green)** Implement src/models/module.py: Module model (FK -> Course).  
* **Tracking Domain Models**  
  * [x] **(Green)** Implement src/models/survey.py: WellbeingSurvey model.  
  * [x] **(Green)** Implement src/models/attendance.py: AttendanceRegister model.  
  * [x] **(Green)** Implement src/models/grade.py: ModuleGrade model.  
* **Repository Layer (Generics)**  
  * [x] **(Red)** Create tests/integration/test_base_repo.py: Test create, get_by_id.  
  * [x] **(Green)** Implement src/repositories/base.py: BaseRepository[T] abstract class.  
  * [x] **(Green)** Implement src/repositories/user_repository.py: UserRepository (Concrete).  
* **Database Migrations**  
  * [x] Initialize Alembic (alembic init migrations).  
  * [x] Configure alembic.ini to use src.models.  
  * [x] Generate 001_initial_schema migration.  
  * [x] Apply migration to local dev DB.

## **3. Authentication & Context Switching (FR-AUTH)**

* **Password Security**  
  * [x] **(Red)** Create tests/unit/test_password_service.py: Test regex validation logic.  
  * [x] **(Red)** Add test case: weakpass (should fail).  
  * [x] **(Red)** Add test case: StrongP@ss1 (should pass).  
  * [x] **(Green)** Implement src/core/security.py: PasswordService.hash_password using bcrypt.  
* **Login Logic (Multi-Role)**  
  * [x] **(Red)** Create tests/unit/test_auth_service.py: Test login with 2 roles.  
  * [x] **(Red)** Assert return value is {"status": "SELECT_CONTEXT", "roles": [...]}.  
  * [x] **(Red)** Add test: login with 1 role returns JWT.  
  * [x] **(Green)** Implement src/services/auth_service.py: login method.  
* **Token Generation**  
  * [x] **(Red)** Add test to test_auth_service.py: create_token includes scope.  
  * [x] **(Green)** Implement src/services/token_service.py: pyjwt encoding.  
  * [x] **(Green)** Implement AuthService.create_token using TokenService.  
* **RBAC Middleware**  
  * [x] **(Green)** Implement src/api/decorators.py: @requires_role decorator.

## **4. Wellbeing Survey Logic (FR-SURV)**

* **Skip Logic**  
  * [x] **(Red)** Create tests/unit/test_survey_service.py: Test skip_survey.  
  * [x] **(Red)** Assert survey.status == SKIPPED.  
  * [x] **(Red)** Assert student.consecutive_misses increases.  
  * [x] **(Green)** Implement src/services/survey_service.py: skip_survey.  
* **Submission Idempotency**  
  * [x] **(Red)** Add test: submit_response on existing survey updates record (no duplicate).  
  * [x] **(Green)** Implement src/repositories/survey_repository.py: upsert method.  
  * [x] **(Green)** Connect SurveyService.submit_response to upsert.  
* **Data Transfer Objects**  
  * [x] Define src/domain/survey.py: SurveyCreate DTO.  
  * [x] Define src/domain/survey.py: SurveyResponse DTO.

## **5. Attendance & Grading Logic (FR-ATT, FR-ACAD)**

* **CSV Import Conflict Handling**  
  * [x] **(Red)** Create tests/integration/test_attendance_import.py.  
  * [x] **(Red)** Setup: Insert MANUAL attendance record.  
  * [x] **(Red)** Action: Call import_csv with conflicting date.  
  * [x] **(Red)** Assert: DB record is unchanged.  
  * [x] **(Red)** Assert: Return object contains "Skipped" warning.  
  * [x] **(Green)** Implement src/repositories/attendance_repository.py: get_collision.  
  * [x] **(Green)** Implement src/services/attendance_service.py: Import logic with check.  
* **Module Leader Security**  
  * [x] **(Red)** Create tests/unit/test_grade_service.py: Test update_grade for unassigned module.  
  * [x] **(Red)** Assert PermissionError is raised.  
  * [x] **(Green)** Implement src/repositories/grade_repository.py: Filter by leader_id.  
  * [x] **(Green)** Implement src/services/grade_service.py.

## **6. The Algorithmic Risk Engine (FR-RISK)**

* **Risk Calculator Setup**  
  * [x] Define src/domain/risk.py: RiskWeightsDTO.  
  * [x] Create src/services/risk/calculator.py: RiskCalculator class.  
* **Driver Tests (Math)**  
  * [x] **(Red)** Create tests/unit/test_risk_calculator.py.  
  * [x] **(Red)** Test: test_critical_stress_driver (Stress 5.0 -> Driver CRITICAL_STRESS).  
  * [x] **(Red)** Test: test_disengagement_driver (Misses 4 -> Driver DISENGAGEMENT).  
  * [x] **(Red)** Test: test_silent_struggle (High Grade + High Stress -> Score > 60).  
* **Implementation**  
  * [x] **(Green)** Implement math logic in RiskCalculator.  
  * [x] **(Refactor)** Extract constants to config.  
* **Batch Job**  
  * [x] Create src/jobs/nightly_risk.py.  
  * [x] Implement student fetching loop.  
  * [x] Apply RiskCalculator to each student.  
  * [x] Bulk update results.

## **7. Dual-Privacy Visualization Engine (FR-VIS)**

* **Director View (Anonymized)**  
  * [x] **(Red)** Create tests/integration/test_analytics_privacy.py.  
  * [x] **(Red)** Call get_correlations(role="DIRECTOR").  
  * [x] **(Red)** Assert student_id is hashed.  
  * [x] **(Red)** Assert PII (Name/Email) is missing.  
  * [x] **(Green)** Implement src/services/anonymization_service.py: Hashing logic.  
  * [x] **(Green)** Implement src/services/analytics_service.py: Director flow.  
* **Officer View (Full)**  
  * [x] **(Red)** Add test: get_risk_list(role="OFFICER").  
  * [x] **(Red)** Assert PII is present.  
  * [x] **(Green)** Implement src/services/analytics_service.py: Officer flow.

## **8. User Administration & Deletion (FR-ADMIN)**

* **Soft Delete System**  
  * [x] **(Red)** Create tests/system/test_user_lifecycle.py.  
  * [x] **(Red)** Test soft_delete: is_active -> False.  
  * [x] **(Red)** Test login fails for soft-deleted user.  
  * [x] **(Green)** Implement AdminService.soft_delete_user.  
* **Hard Delete System**  
  * [x] **(Red)** Add test hard_delete: Create User + Cascading Data.  
  * [x] **(Red)** Call hard_delete.  
  * [x] **(Red)** Assert User is None.  
  * [x] **(Red)** Assert Surveys are None.  
  * [x] **(Green)** Implement AdminService.hard_delete_user.

## **9. API Integration, Documentation & Security**

* **Blueprint Wiring**  
  * [x] Implement src/api/auth.py (Routes).  
  * [x] Implement src/api/surveys.py (Routes).  
  * [x] Implement src/api/analytics.py (Routes).  
  * [x] Register Blueprints in src/app.py.  
* **OpenAPI Documentation**  
  * [x] Add doc decorators to Auth routes.  
  * [x] Add doc decorators to Survey routes.  
  * [x] Add doc decorators to Analytics routes.  
  * [x] Verify Swagger UI loads.  
* **Security Testing**  
  * [x] **(Red)** Create tests/security/test_sql_injection.py.  
  * [x] **(Red)** Attempt injection payload on Login endpoint.  
  * [x] **(Green)** Verify SQLAlchemy handles it (Pass).  
  * [x] **(Red)** Create tests/security/test_path_traversal.py.  
  * [x] **(Red)** Attempt ../ in URL params.  
  * [x] **(Green)** Verify 404/400 response (Pass).

## **10. User Import & Enrollment (FR-ADM, FR-ENR)**

* **User Import Logic**
  * [x] **(Red)** Create tests/integration/test_user_import.py.
  * [x] **(Red)** Test: Import CSV with "user,STUDENT".
  * [x] **(Red)** Assert: User created with password "resu".
  * [x] **(Green)** Implement AdminService.import_users.
* **Academic Enrollment**
  * [x] **(Red)** Create tests/integration/test_enrollment.py.
  * [x] **(Red)** Test: Enroll student in Module.
  * [x] **(Red)** Assert: student_modules table has record.
  * [x] **(Green)** Implement EnrollmentService.enroll_student_module.
  * [x] **(Green)** Implement src/models/enrollment.py: StudentModule model.

## **11. Enhanced Visualization (FR-VIS)**

* **Wellbeing History**
  * [x] **(Red)** Add test to test_analytics_service.py: get_student_details includes surveys.
  * [x] **(Red)** Assert: 'surveys' key exists in response.
  * [x] **(Green)** Update AnalyticsService.get_student_details.
  * [x] **(Green)** Update StudentDetailSchema in src/api/analytics.py.

## **12. Module Leader Attendance Recording (FR-ATT-06)**

* **Service Layer Implementation**
  * [x] **(Red)** Create tests/unit/test_attendance_recording.py.
  * [x] **(Red)** Test: submit_register verifies module leadership.
  * [x] **(Red)** Assert: PermissionError raised for non-leader.
  * [x] **(Green)** Implement AttendanceService.submit_register method.
  * [x] **(Green)** Add ModuleRepository injection to AttendanceService.
* **Integration Tests**
  * [x] **(Red)** Create tests/integration/test_attendance_session.py.
  * [x] **(Red)** Test: Submit attendance for all students in a module.
  * [x] **(Red)** Assert: Attendance records created with source=MANUAL.
  * [x] **(Red)** Test: Manual records override imported records.
  * [x] **(Green)** Verify submit_register creates/updates records correctly.
* **API Endpoint**
  * [x] **(Green)** Implement POST /attendance/submit-register endpoint.
  * [x] **(Green)** Add @requires_role("STAFF") decorator.
  * [x] **(Green)** Add SubmitRegisterSchema for request validation.
* **UI Implementation**
  * [x] **(Green)** Update leader.html with "Record Attendance" button.
  * [x] **(Green)** Implement attendance modal with student list.
  * [x] **(Green)** Add form submission logic to call API.

## **13. Module Leader Grade Modification (FR-ACAD-05)**

* **API Endpoint**
  * [x] **(Green)** Create src/api/grades.py with POST /grades/update endpoint.
  * [x] **(Green)** Add @requires_role("STAFF") decorator.
  * [x] **(Green)** Add UpdateGradeSchema for request validation.
  * [x] **(Green)** Register grades blueprint in src/app.py.
* **UI Implementation**
  * [x] **(Green)** Add "Edit Grade" button to leader dashboard table.
  * [x] **(Green)** Implement prompt-based grade input.
  * [x] **(Green)** Add API call to update grades with validation.
  * [x] **(Green)** Refresh dashboard after successful update.

## **14. Expanded Modification Permissions (Director/Officer)**

* **Backend Updates**
  * [x] **(Green)** Update requires_role to accept multiple roles.
  * [x] **(Green)** Update /grades/update to allow DIRECTOR.
  * [x] **(Green)** Add /attendance/update endpoint for STAFF, DIRECTOR, OFFICER.
  * [x] **(Green)** Update services to handle role-based logic (Director override).
* **UI Updates**
  * [x] **(Green)** Update analytics.html to allow DIRECTOR access.
  * [x] **(Green)** Add "Edit" buttons to Student Details modal.
  * [x] **(Green)** Implement updateGrade and updateAttendance in analytics.html.

## **15. Web Element Interaction Tests (UI)**

* **Dashboard Elements**
  * [x] **(Red)** Create tests/ui/test_web_elements.py.
  * [x] **(Red)** Test: Dashboard contains "Risk Analytics" button for Officer.
  * [x] **(Red)** Test: Admin Dashboard contains "Import Users" form.
  * [x] **(Green)** Verify elements exist in rendered templates.
  * [x] **(Red)** Test: Login Page elements (Username, Password).
  * [x] **(Red)** Test: Student Dashboard elements (Survey Button).
  * [x] **(Red)** Test: Leader Dashboard elements (Modules Button).
  * [x] **(Red)** Test: Survey Page elements (Inputs, Submit).
  * [x] **(Red)** Test: Enrollment Page elements (Forms, Buttons).