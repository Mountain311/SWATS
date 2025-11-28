# **Software Requirements Specification (SRS)**

Project: Student Wellbeing Analytics & Tracking System (SWATS)  
Version: 23.4 (Reorganized & Expanded)  
Framework: Flask / Python  
Compliance: GDPR (Privacy), WCAG 2.1 (Accessibility)

## **1. Introduction**

The SWATS system correlates academic engagement data (Attendance, Grades) with voluntary student wellbeing data (Stress, Sleep). It utilizes a multi-factor **Algorithmic Risk Engine** to identify "Silent Struggle" students while strictly enforcing a **Dual-Privacy Architecture** that protects student identity from academic staff.

## **2. User Roles & Actors**

| Actor | Role ID | Access Level |
| :---- | :---- | :---- |
| **Student** | ROLE\_STUDENT | Own Profile, Survey Interface, Personal Radar Chart. |
| **Wellbeing Officer** | ROLE\_OFFICER | **Super Admin.** Unanonymized Risk Data, User Management, System Config. |
| **Course Director** | ROLE\_DIRECTOR | Course-Level Analytics (Anonymized), Academic Data (Unanonymized). |
| **Module Leader** | ROLE\_LEADER | Module-Level Registers & Grades. **Restricted to assigned modules.** No access to Wellbeing/Risk data. |
| **System Bot** | SYSTEM | Automated Cron Jobs (Risk Calculation, Survey Gen). |

## **3. Functional Requirements (FR)**

### **3.1 Authentication & Session Management**

* **FR-AUTH-01 (Login):** The system shall provide a secure login interface where users authenticate using their unique username (University ID) and password. Authentication attempts must be validated against the active user directory within the database. Upon successful verification of credentials and active status, the system will initiate a user session. **(Must Have)**  
* **FR-AUTH-02 (Role Context):** To handle users with complex permissions (e.g., a professor who is both a Course Director for "Computer Science" and a Module Leader for "CS-101"), the system shall interrupt the standard login flow with a mandatory **"Context Selection"** screen. The user must explicitly select which role they wish to assume for the current session (e.g., "Login as Director" vs. "Login as Leader"). This selection dictates the scope of their access rights and prevents privilege leakage between conflicting roles. **(Must Have)**  
* **FR-AUTH-03 (Session Token):** Upon successful authentication and role selection (if applicable), the system shall issue a cryptographically signed **JWT (JSON Web Token)**. This token will embed the user's identity (User ID) and the specifically selected scope (Role), serving as the secure authorization bearer for all subsequent API requests. The token must be signed with a secure server-side secret to prevent tampering. **(Must Have)**  
* **FR-AUTH-04 (Logout):** The system shall provide a clearly accessible logout function available from any page. Invoking this function will strictly invalidate the client-side session state, typically by clearing the stored JWT from local storage or secure cookies, effectively terminating the user's access and requiring re-authentication to proceed. **(Must Have)**  
* **FR-AUTH-05 (Session Timeout):** To enhance security against unattended workstations, the system shall enforce a strict session timeout policy. JWTs will automatically expire after **60 minutes of inactivity**, requiring the user to re-authenticate to continue accessing the system. This mitigates the risk of unauthorized access from abandoned sessions in public labs or offices. **(Should Have)**  
* **FR-AUTH-06 (Password Security):** The system shall enforce a robust password complexity policy for all new password creations or updates. Passwords must strictly conform to the Regex: ^(?=.\*\[A-Za-z\])(?=.\*\\d)(?=.\*\[@$\!%\*\#?&\])\[A-Za-z\\d@$\!%\*\#?&\]{8,}$. This ensures a minimum length of 8 characters and mandates a mix of uppercase/lowercase letters, numbers, and special characters to resist dictionary attacks. **(Must Have)**  
* **FR-AUTH-07 (Brute Force Protection):** To defend against online password guessing attacks, the authentication service shall implement a response delay mechanism. Any failed login attempt will trigger a deliberate **1-second server-side delay** before returning the failure response. This "tarpitting" technique significantly disrupts the timing and efficiency of automated brute-force scripts. **(Could Have)**  
* **FR-AUTH-08 (Module Isolation):** The system shall strictly enforce data isolation for ROLE\_LEADER users at the database query level. Queries executed by a Module Leader must be automatically filtered to return data **only** for modules where the modules.leader\_user\_id explicitly matches the current user's ID. This "Row-Level Security" approach ensures leaders cannot inadvertently or maliciously access grades or attendance for modules they do not manage. **(Must Have)**

### **3.2 User Administration**

* **FR-ADM-01 (Soft Delete):** The system shall provide the Wellbeing Officer with the capability to "Archive" a user account. This action performs a "soft delete" by setting the user's is\_active flag to False in the database. The user's data (historical grades, attendance) remains in the system for reporting integrity, but the user is immediately prevented from logging in or accessing any resources. **(Must Have)**  
* **FR-ADM-02 (Hard Delete):** The system shall provide the Wellbeing Officer with a destructive "Permanently Delete" function. This action triggers a cascading delete operation, physically removing the user record and all associated dependent data (Surveys, Grades, Attendance records) from the database. This feature is critical for compliance with "Right to be Forgotten" (GDPR) regulations and must be guarded by a confirmation dialog. **(Must Have)**  
* **FR-ADM-03 (Bulk Import):** The system shall support the bulk creation of user accounts via a CSV file upload interface. The system must parse the uploaded CSV, validate the structure against the required schema (User ID, Name, Email, Role, First Name, Last Name), and create corresponding user records in the database. **(Must Have)**  
* **FR-ADM-04 (Import Validation):** During bulk import, the system shall rigorously validate each CSV row before processing. Any row missing a mandatory email address must be **rejected entirely**. Instead of failing the whole file, the system shall generate and return a specific error log detailing which rows failed and the reason (e.g., "Row 45: Missing Email"), ensuring data quality is maintained from entry. **(Must Have)**
* **FR-ADM-05 (Default Password):** When creating users via Bulk Import, the system shall automatically generate a default password for each user by **reversing their username** (e.g., "john" -> "nhoj"). This provides a predictable initial credential that can be communicated to users for their first login. **(Must Have)**

### **3.3 Wellbeing Surveys (Voluntary)**

* **FR-SURV-01 (Generation):** The system shall utilize an automated background process (System Bot) to generate a PENDING survey record for every active student on a weekly basis. The specific timing of this generation (e.g., Monday at 09:00) is determined by the schedule defined in the system\_config table, decoupling the logic from the codebase. **(Must Have)**  
* **FR-SURV-02 (Holiday Pause):** To maintain data relevance and avoid "survey fatigue," the generation logic shall intelligently check the academic\_calendar. Survey generation will be **automatically paused** if the scheduled date falls within a designated "Reading Week" or "Holiday" period, ensuring students are only surveyed during active term time. **(Should Have)**  
* **FR-SURV-03 (Input Constraints):** The system shall enforce strict validation on all survey responses. Inputs for Stress must be restricted to integer values between **1 (Low)** and **5 (High)**, and Sleep inputs must be integers between **0** and **24**. This ensures data consistency for the analytical engine and prevents outliers from skewing risk calculations. **(Must Have)**  
* **FR-SURV-04 (Skip Logic):** Recognizing student autonomy, the system shall explicitly allow students to "Skip" a pending survey via a dedicated button. This action updates the survey status to SKIPPED in the database, acknowledging the student's choice without forcing participation or leaving the record indefinitely pending. **(Must Have)**  
* **FR-SURV-05 (Miss Counter):** Upon a student skipping a survey (or ignoring it until expiry), the system shall automatically increment the student's consecutive\_misses counter. This metric serves as a critical input for the Risk Engine to identify patterns of disengagement or withdrawal. **(Must Have)**  
* **FR-SURV-06 (Editability):** The system shall allow students to revisit and update their responses for a survey marked as COMPLETED within the current week. This operation will perform a database UPDATE, ensuring idempotency (the record is modified, not duplicated) and allowing students to correct accidental entries or update their status if their wellbeing changes. **(Must Have)**

### **3.4 Attendance Management**

* **FR-ATT-01 (Manual Register):** The system shall provide Module Leaders with a digital register interface. To maximize efficiency during lectures, the view shall default all enrolled students to a PRESENT status, requiring the Leader to take action only for exceptions (absences), significantly speeding up the roll-call process. **(Must Have)**  
* **FR-ATT-02 (Status Toggling):** The register interface shall allow Leaders to toggle the attendance status of individual students between PRESENT and ABSENT with a simple interaction, updating the record in real-time. **(Must Have)**  
* **FR-ATT-03 (CSV Import):** The system shall provide Course Directors with the ability to upload bulk attendance data via CSV files, facilitating the integration of attendance records from external sources or legacy systems. **(Must Have)**  
* **FR-ATT-04 (Conflict Resolution):** The system shall implement a **"Manual Wins"** conflict resolution strategy. When processing a CSV upload, if a manually entered attendance record already exists for a specific Student/Date/Module combination, the system shall **strictly ignore** the CSV row to preserve the integrity of the manually verified data. **(Must Have)**  
* **FR-ATT-05 (Conflict Warning):** Following a CSV import where conflicts were detected and rows were skipped, the system shall generate and display a summary report listing the "Skipped Rows." This provides transparency to the user regarding which data was not imported due to pre-existing manual entries. **(Should Have)**
* **FR-ATT-06 (Session Recording):** The system shall provide Module Leaders with the ability to create a new lecture session and record attendance for all enrolled students. The interface shall present a list of all students enrolled in the module with selectable status options (Present/Absent). The leader must specify a session date, and upon submission, the system shall create or update attendance records with source=MANUAL for all students. The system shall verify the user is the authorized leader of the module before allowing submission. **(Must Have)**

### **3.5 Academic Data**

* **FR-ACAD-01 (Single Grade):** The system architecture shall support a simplified grading model where exactly one final\_grade (a floating-point number) is stored per module for each student. This serves the V1.0 scope of tracking overall module performance without the complexity of sub-assessments. **(Must Have)**  
* **FR-ACAD-02 (Grade Overwrite):** The system shall handle grade updates by overwriting the existing final\_grade value if a new grade is uploaded or entered for the same module/student pair. This ensures the system always reflects the most current academic standing without creating duplicate grade history records in V1.0. **(Must Have)**  
* **FR-ACAD-03 (Discontinuous Blocks):** To accommodate flexible academic schedules, the system shall allow Course Directors to define multiple, non-contiguous start\_date and end\_date blocks for a single module (e.g., a module that runs in Autumn, pauses for Winter, and resumes in Spring). **(Must Have)**  
* **FR-ACAD-04 (Leader Grading):** The system shall explicitly empower ROLE\_LEADER users to input or update grades manually for students enrolled in their assigned modules via a secure interface. This decentralized grading capability ensures data currency at the source. **(Must Have)**
* **FR-ACAD-05 (Grade Modification UI):** The system shall provide Module Leaders with an inline grade editing interface within the Module Dashboard. Leaders shall be able to click an "Edit Grade" button for any enrolled student, enter a new grade value (0-100), and submit the change. The system shall verify the leader's authorization before processing the update. **(Must Have)**

### **3.6 Academic Enrollment**

* **FR-ENR-01 (Course Enrollment):** The system shall allow Course Directors to assign a student to a specific Course (e.g., "Computer Science"). This association links the student to the course curriculum. **(Must Have)**
* **FR-ENR-02 (Module Enrollment):** The system shall allow Course Directors to enroll students into specific Modules (e.g., "CS101"). This explicit relationship is required for attendance tracking and grading. A student can be enrolled in multiple modules. **(Must Have)**

### **3.7 Algorithmic Risk Engine**

* **FR-RISK-01 (Calculation Trigger):** The system shall execute the risk calculation algorithm as a scheduled nightly job (e.g., via a system cron or scheduler). This batch process evaluates the latest data for all active students to update their risk profiles daily without impacting daytime performance. **(Must Have)**  
* **FR-RISK-02 (Weighted Formula):** The system shall compute a normalized RiskScore (on a scale of 0-100) for each student. This calculation uses a configurable weighted formula that combines metrics for Stress, Sleep, Attendance, Grade, and Consecutive Misses (Disengagement), allowing the institution to tune the sensitivity of the risk model. **(Must Have)**  
* **FR-RISK-03 (Driver Identification):** The system shall analyze the components of the risk score to identify the **"Primary Driver"** of risk. If a specific normalized metric (e.g., Stress) exceeds a critical threshold (\>0.8), it is flagged as the primary cause (e.g., CRITICAL\_STRESS) to guide specific intervention strategies. **(Must Have)**  
* **FR-RISK-04 (Flagging):** Based on the calculated RiskScore, the system shall automatically assign a risk flag to students for easy identification. A score greater than **75** triggers a "Red" flag (Critical Risk), while a score greater than **50** triggers an "Amber" flag (Warning/At Risk). **(Must Have)**

### **3.8 Analytics & Visualization**

* **FR-VIS-01 (Director Privacy):** The system shall enforce strict privacy for Course Directors by **hashing** Student IDs and completely removing Name and Email fields when serving correlation data (e.g., bubble charts). This allows for trend analysis without compromising individual student privacy regarding sensitive wellbeing data. **(Must Have)**  
* **FR-VIS-02 (Officer View):** The system shall provide the Wellbeing Officer with a privileged view of **Unanonymized** data. This includes **Real Full Names** (First Last) mapped directly to Risk Scores, Stress levels, and Sleep data, enabling targeted support interventions for specific students. **(Must Have)**  
* **FR-VIS-03 (Leader Isolation):** The system shall actively block access to sensitive wellbeing data for Module Leaders. Any attempt by a ROLE\_LEADER to access a Wellbeing endpoint (API or UI) must result in a strict 403 Forbidden response to maintain data confidentiality. **(Must Have)**  
* **FR-VIS-04 (Personal Radar):** The system shall generate a personalized Radar Chart data endpoint for students. This visualization compares their individual wellbeing and academic metrics against the anonymized Cohort Average, providing self-reflective insights. **(Should Have)**  
* **FR-VIS-05 (Risk Export):** The system shall provide the Wellbeing Officer with the functionality to export the current "At Risk" student list as a CSV file. This facilitates offline analysis and the management of support workflows outside the platform. **(Must Have)**
* **FR-VIS-06 (Wellbeing History):** The system shall provide the Wellbeing Officer with a detailed view of a student's historical wellbeing data. This includes a chronological table of weekly **Stress Levels** and **Sleep Hours**, displayed alongside academic metrics, to identify trends over time. **(Must Have)**
* **FR-VIS-07 (Director Course Restriction):** The system shall strictly restrict Course Directors to viewing analytics **only** for students enrolled in the Course they are assigned to manage (e.g., via `director_user_id` on the Course model). Access to data from other courses must be filtered out at the service level. **(Must Have)**
* **FR-VIS-08 (Split Analytics Views):** The system shall provide distinct, dedicated dashboards for **"Risk Analytics"** (focusing on Wellbeing, Stress, Risk Scores) and **"Academic Analytics"** (focusing on Grades, Attendance, Performance). This separation ensures that users can focus on specific domains without data overload and supports the dual-privacy model. **(Must Have)**

## **4. Non-Functional Requirements (FURPS+)**

### **4.1 Functionality (Security & Safety)**

* **NFR-SEC-01 (SQL Injection):** To ensure database integrity and security, all database interactions must be constructed using the SQLAlchemy ORM or strictly parameterized queries. Raw SQL string concatenation is strictly prohibited to prevent SQL injection vulnerabilities. **(Must Have)**  
* **NFR-SEC-02 (XSS Prevention):** The API shall implement robust input sanitization for all user-generated content. Special characters and script tags must be escaped or stripped before storage or rendering to prevent Cross-Site Scripting (XSS) attacks. **(Must Have)**  
* **NFR-SEC-03 (URL Traversal):** The system shall rigorously validate all URL path parameters (such as IDs). Inputs must be validated as integers or UUIDs, and any sequence containing directory traversal characters (e.g., ../) must be rejected to prevent unauthorized file system access. **(Must Have)**  
* **NFR-SEC-04 (Encryption):** To protect sensitive authentication credentials, all user passwords must be hashed and stored using the **Bcrypt** algorithm. Storing passwords in plain text is strictly forbidden. **(Must Have)**  
* **NFR-SEC-05 (Audit):** Critical destructive actions, specifically Hard Deletes, must be auditable. The system shall log details of the action (User ID, Timestamp, Target ID) to a secure text file or a dedicated audit\_log database table before execution. **(Should Have)**

### **4.2 Usability**

* **NFR-USE-01 (Error Messages):** The API shall communicate errors clearly and consistently by returning structured JSON responses (e.g., { "error": "Conflict", "code": 409, "message": "..." }). This replaces generic HTML 500 error stacks, aiding in debugging and client-side error handling. **(Must Have)**  
* **NFR-USE-02 (Context Clarity):** The user interface for multi-role users must provide immediate visual feedback on the active role. The "Context Switcher" must explicitly display which Role (e.g., "Director View") is currently active to prevent mode confusion. **(Must Have)**  
* **NFR-USE-03 (Accessibility):** The frontend design, particularly for Risk Flags, must adhere to WCAG 2.1 accessibility standards. Information conveyed by color (Red/Amber) must also be distinguishable by other means, such as icons or text labels, to support users with color vision deficiencies. **(Should Have)**

### **4.3 Reliability**

* **NFR-REL-01 (Idempotency):** Critical API endpoints, such as Survey Submission and Risk Calculation, must be idempotent. Repeated identical requests must result in the same system state and not produce duplicate data records or side effects. **(Must Have)**  
* **NFR-REL-02 (Data Integrity):** The Soft Delete mechanism must maintain referential integrity. A "Deleted" (inactive) user record must still serve as a valid foreign key for their historical grades, attendance, and survey responses, ensuring historical reporting remains accurate. **(Must Have)**

### **4.4 Performance**

* **NFR-PERF-01 (Risk Engine):** The Risk Engine batch process must be performant enough to calculate risk scores for a cohort of 2,000 students in under 60 seconds. This ensures the nightly job completes within a reasonable maintenance window. **(Must Have)**  
* **NFR-PERF-02 (Payload Size):** Data visualization endpoints, particularly for the Bubble Chart, must be optimized. Data aggregation must be performed database-side (using SQL GROUP BY and AVG) to minimize network transfer, keeping response payloads under 500KB for responsiveness. **(Must Have)**

### **4.5 Supportability**

* **NFR-SUP-01 (Configurability):** System parameters such as Risk Calculation Weights and Cron Job Schedules must be configurable via the system\_config database table. This allows administrators to tune the system without requiring code changes or redeployment. **(Should Have)**  
* **NFR-SUP-02 (Testing):** The development process must maintain a high standard of code quality, enforced by a comprehensive test suite. The codebase must achieve and maintain greater than 90% Test Coverage, verified via Pytest execution. **(Must Have)**

### **4.6 Constraints (+)**

* **CON-01 (Tech Stack):** Backend must be **Flask** (Python 3.10+).  
* **CON-02 (Database):** **PostgreSQL** 15+ (Production), SQLite (Test).  
* **CON-03 (ORM):** **SQLAlchemy** is mandatory.

## **5. Database Schema (Schema Definition)**

### **5.1 Tables**

* system\_config (PK: config\_key, JSONB: config\_value)  
* users (PK: user\_id, String: username, String: password\_hash, JSONB: roles, Bool: is\_active, String: first\_name, String: last\_name)  
* students (PK: student\_id$$FK-\>Users$$  
  , FK: course\_code, Float: current\_risk\_score, Int: consecutive\_misses)  
* courses (PK: course\_code, String: name, FK: director\_user\_id)  
* modules (PK: module\_code, FK: course\_code, FK: leader\_user\_id)  
* student\_modules (PK: student\_id, PK: module\_code)  
* module\_blocks (PK: block\_id, FK: module\_code, Date: start\_date, Date: end\_date)  
* wellbeing\_surveys (PK: survey\_id, FK: student\_id, Int: week, Int: year, Enum: status, Int: stress, Int: sleep)  
* attendance\_registers (PK: register\_id, FK: student\_id, FK: module\_code, Date: session\_date, Enum: status, Enum: source)  
* module\_grades (PK: grade\_id, FK: student\_id, FK: module\_code, Float: final\_grade)

## **6. API Specification (Route Summary)**

### **Auth**

* POST /api/auth/login \-\> Returns JWT or Context List.  
* POST /api/auth/context \-\> Returns JWT for specific Role.  
* POST /api/auth/logout \-\> Invalidates session.

### **Survey**

* GET /api/surveys/pending \-\> Returns list of pending surveys.  
* POST /api/surveys/{id}/submit \-\> Updates status to COMPLETED.  
* POST /api/surveys/{id}/skip \-\> Updates status to SKIPPED.

### **Analytics (Privacy Gated)**

* GET /api/analytics/risk-list (Officer Only) \-\> Unanonymized List.  
* GET /api/analytics/correlations (Director Only) \-\> Anonymized Bubble Data.  
* GET /api/analytics/my-radar (Student Only) \-\> Personal Radar Data.

### **Admin**

* POST /api/admin/users/soft-delete/{id} (Officer Only).  
* DELETE /api/admin/users/hard-delete/{id} (Officer Only).  
* POST /api/admin/users/import (Officer Only).

### **Enrollment**

* POST /api/enrollment/course (Director Only) -> Enroll student in course.
* POST /api/enrollment/module (Director Only) -> Enroll student in module.
* GET /api/enrollment/options (Director Only) -> Get lists of students/courses/modules.

### **Attendance**

* POST /api/attendance/submit-register (Staff Only) -> Record attendance for a lecture session.
* POST /api/attendance/update (Staff, Director, Officer) -> Update a specific attendance record.
* POST /api/attendance/import (Officer Only) -> Import attendance data from CSV.

### **Modules**

* GET /api/modules/my-modules (Staff Only) -> Get modules led by the current user with enrolled students.

### **Grades**

* POST /api/grades/update (Staff, Director) -> Update or create a grade for a student in a module.

### **Analytics Details**

* GET /api/analytics/student/{id} (Officer, Director) -> Get detailed student data (Grades, Attendance, Wellbeing).

## **7. Comprehensive Testing Requirements**

*This section details the mandatory test scenarios that must be implemented in the TDD suite.*

### **7.1 Unit Tests (Math & Logic)**

| Test ID | Scenario Description | Expected Outcome |
| :---- | :---- | :---- |
| **T-UNIT-01** | **Risk Calculation: High Stress.** Input a student with Stress=5.0, perfect Attendance/Grades. | Risk Score must exceed **50.0** (Amber Flag). Driver must be CRITICAL\_STRESS. |
| **T-UNIT-02** | **Risk Calculation: Disengagement.** Input a student with perfect metrics but **5 consecutive missed surveys**. | Risk Score must exceed **50.0** due to the $W\_D$ weight multiplier. Driver must be DISENGAGEMENT. |
| **T-UNIT-03** | **Risk Calculation: Silent Struggle.** Input a student with High Grades (80%) but High Stress (4.5) and Low Sleep (3h). | Risk Score must exceed **60.0**. High grades must **not** mathematically cancel out the mental health risk. |
| **T-UNIT-04** | **Password Regex Validation.** Input password weakpass. | Function raises ValidationError. |
| **T-UNIT-05** | **Holiday Pause Logic.** Input a date marked as "Reading Week" in the calendar. | should\_generate\_survey() returns False. |
| **T-UNIT-06** | **Default Password Generation.** Input username "alice". | Function returns "ecila". |

### **7.2 Integration Tests (Data Flow & Privacy)**

| Test ID | Scenario Description | Expected Outcome |
| :---- | :---- | :---- |
| **T-INT-01** | **Director Privacy Enforcement.** Authenticate as Director. Request /api/analytics/correlations. | JSON response contains metrics (x, y, r) but **Name**, **Email**, and **Student ID** keys are completely absent or Null. |
| **T-INT-02** | **Officer Full Access.** Authenticate as Officer. Request /api/analytics/risk-list. | JSON response contains **Real Names** and unmasked Student IDs. |
| **T-INT-03** | **Survey Skip Logic.** Authenticate as Student. POST to /skip. | Database status updates to SKIPPED. students.consecutive\_misses increments by exactly 1\. |
| **T-INT-04** | **Survey Edit Idempotency.** Authenticate as Student. POST to /submit on an already completed survey. | Database performs an UPDATE on the existing row ID, **not** an INSERT of a new row. |
| **T-INT-05** | **Manual Wins Conflict.** Upload a CSV with attendance for Date X. A Manual entry already exists for Date X. | The Manual entry remains unchanged. The CSV data is ignored. The API returns a warning list containing the skipped row. |
| **T-INT-06** | **Leader Module Isolation.** Authenticate as Leader for Module A. Request data for Module B. | API returns 403 Forbidden or filters results to empty. |
| **T-INT-07** | **User Import Flow.** Upload CSV with "testuser,STUDENT". | User "testuser" is created with password "resutset". Student record is created. |
| **T-INT-08** | **Enrollment Flow.** Enroll "testuser" in "CS101". | Querying student_modules returns a row for "testuser" and "CS101". |
| **T-INT-09** | **Director Course Restriction.** Authenticate as Director (CS). Request academic list. | Response contains ONLY students in CS course. ENG students are absent. |
| **T-INT-10** | **Officer Name Display.** Authenticate as Officer. Request risk list. | Response contains "username" field formatted as "First Last". |

### **7.3 System Tests (Destructive & Security)**

| Test ID | Scenario Description | Expected Outcome |
| :---- | :---- | :---- |
| **T-SYS-01** | **Soft Delete Login Block.** Soft delete a user. Attempt login with valid credentials. | API returns 401 Unauthorized with message "Account Inactive". |
| **T-SYS-02** | **Hard Delete Cascade.** Create a user with Grades, Surveys, and Attendance. Trigger Hard Delete. | Querying users, students, module\_grades, wellbeing\_surveys, and attendance\_registers for that ID returns **0 rows**. Data is physically wiped. |
| **T-SYS-03** | **Role Context Isolation.** User has $$Director, Leader$$ roles. Log in with selected\_role=LEADER. Attempt to access Director Analytics. | API returns 403 Forbidden. |
| **T-SYS-04** | **SQL Injection.** Input ' OR 1=1 into the login username field. | API returns 401 Unauthorized, NOT 500 or Login Success. |
| **T-SYS-05** | **URL Traversal.** Attempt GET /surveys/../users. | API returns 404 Not Found or 400 Bad Request. |

## **8. User Interface Guidelines**

### **8.1 Admin Dashboard (Officer)**
* **User Management:** A clean interface to create single users or upload CSVs for bulk import.
* **Feedback:** Success/Error messages must be displayed prominently (e.g., "Imported 50 users").
* **Attendance Import:** Drag-and-drop zone for CSV files with validation feedback.

### **8.2 Enrollment Interface (Director)**
* **Course Enrollment:** Dropdowns to select a Student and a Course.
* **Module Enrollment:** Dropdowns to select a Student and a Module.
* **Validation:** Prevent duplicate enrollments with clear error messages.

### **8.3 Risk Analytics Dashboard**
* **Risk Overview:**
    * **Distribution Chart:** Bar chart showing risk scores by student.
    * **Category Chart:** Doughnut chart showing High/Medium/Low risk counts.
* **Risk List (Officer):**
    * Table displaying Student ID, Risk Score, Name, and Status.
    * Rows for High Risk (>70) highlighted in Red.
    * "View Details" button opens a modal.

### **8.4 Academic Analytics Dashboard**
* **Performance Overview:**
    * **Grade Distribution:** Visualization of grade spreads across the cohort.
    * **Attendance vs Grade:** Scatter plot correlating attendance with academic performance.
* **Academic List (Director):**
    * Table displaying Student ID, Average Grade, and Attendance %.
    * **No Risk Scores** or Wellbeing data shall be visible in this view.
* **Student Details Modal:**
    * **Header:** Student Name, ID, Risk Score.
    * **Wellbeing History:** Chronological table of Stress (1-5) and Sleep (Hrs).
    * **Academic Data:** Tables for Module Grades and Attendance History.

## **9. MoSCoW Prioritization**

* **Must Have:**  
  * Core Authentication (Context Switching, JWT).  
  * Dual-Privacy Visualization (Director vs Officer views).  
  * Voluntary Survey System (Skipping, Editing).  
  * Algorithmic Risk Engine (Weighted Formula).  
  * Administrative Deletion (Soft & Hard).  
  * Single Grade per Module architecture.  
  * Module Leader Grading & Isolation.  
* **Should Have:**  
  * Configurable Risk Weights UI.  
  * Personal Radar Chart for Students.  
  * Holiday Pause Logic.  
* **Could Have:**  
  * Brute Force protection delays.  
  * Export Charts to PDF.  
* **Won't Have:**  
  * Real-time Sentiment Analysis.  
  * Mandatory Survey Blocking.  
  * Progressive Grading (Assignments).