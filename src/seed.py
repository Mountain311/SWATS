import random
from datetime import date, timedelta, datetime
from src.app import create_app
from src.models.base import Base
from src.models.user import User
from src.models.student import Student
from src.models.course import Course
from src.models.module import Module
from src.models.survey import WellbeingSurvey, SurveyStatus
from src.models.attendance import AttendanceRegister, AttendanceStatus, AttendanceSource
from src.models.grade import ModuleGrade
from src.models.enrollment import StudentModule
from src.core.security import PasswordService
from src.services.risk.calculator import RiskCalculator
from src.domain.risk import RiskWeightsDTO

def seed_db():
    app = create_app()
    
    with app.app_context():
        session = app.db_session_factory()
        
        # Reset DB
        Base.metadata.drop_all(session.get_bind())
        Base.metadata.create_all(session.get_bind())
        
        print("Seeding database with algorithmic data...")
        ps = PasswordService()
        default_pass = ps.hash_password("password123")

        # --- 1. Users (Staff) ---
        users = []
        
        # Officer
        users.append(User(user_id="officer1", username="officer1", password_hash=default_pass, roles=["OFFICER"]))
        
        # Directors
        users.append(User(user_id="director1", username="director1", password_hash=default_pass, roles=["DIRECTOR"])) # CS
        users.append(User(user_id="director2", username="director2", password_hash=default_pass, roles=["DIRECTOR"])) # ENG
        
        # Module Leaders (10)
        for i in range(1, 11):
            uid = f"leader{i}"
            users.append(User(user_id=uid, username=uid, password_hash=default_pass, roles=["STAFF"])) # Assuming STAFF role for leaders

        session.add_all(users)
        session.flush()

        # --- 2. Academic Structure ---
        courses = [
            Course(course_code="CS100", name="Computer Science", director_user_id="director1"),
            Course(course_code="ENG100", name="Engineering", director_user_id="director2")
        ]
        session.add_all(courses)
        
        modules = []
        # CS Modules (Leaders 1-5)
        for i in range(1, 6):
            modules.append(Module(
                module_code=f"CS10{i}", 
                course_code="CS100", 
                leader_user_id=f"leader{i}"
            ))
            
        # ENG Modules (Leaders 6-10)
        for i in range(1, 6):
            modules.append(Module(
                module_code=f"ENG10{i}", 
                course_code="ENG100", 
                leader_user_id=f"leader{i+5}"
            ))
        
        session.add_all(modules)
        session.flush()

        # --- 3. Students & Trends ---
        students = []
        student_users = []
        
        # Profiles: 
        # 0-19: CS Students
        # 20-39: ENG Students
        
        # Risk Profiles:
        # A: Healthy (High Attendance, Low Stress, Good Grades)
        # B: Disengaged (Low Attendance, Low Stress, Low Grades)
        # C: Silent Struggle (High Attendance, High Stress, High Grades)
        # D: Critical (Low Attendance, High Stress, Low Grades)
        
        for i in range(1, 41):
            uid = f"student{i}"
            course = "CS100" if i <= 20 else "ENG100"
            
            # Determine Profile
            if i % 4 == 0: profile = "B" # Disengaged
            elif i % 4 == 1: profile = "C" # Silent Struggle
            elif i % 4 == 2: profile = "D" # Critical
            else: profile = "A" # Healthy
            
            first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen"]
            last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]
            
            fname = random.choice(first_names)
            lname = random.choice(last_names)
            
            student_users.append(User(
                user_id=uid, 
                username=uid, 
                password_hash=default_pass, 
                roles=["STUDENT"],
                first_name=fname,
                last_name=lname
            ))
            students.append(Student(student_id=uid, course_code=course, current_risk_score=0.0))
            
            # Store profile for data generation
            students[-1]._profile = profile 

        session.add_all(student_users)
        session.flush()
        session.add_all(students)
        session.flush()

        # --- 4. Data Generation (10 Weeks) ---
        start_date = date.today() - timedelta(weeks=10)
        
        for week in range(1, 11):
            week_start = start_date + timedelta(weeks=week-1)
            
            for student in students:
                profile = student._profile
                
                # -- Survey --
                # Skip some surveys for Disengaged/Critical
                if profile in ["B", "D"] and random.random() < 0.3:
                    pass # Skip
                else:
                    stress = 2 # Default Healthy
                    sleep = 7
                    
                    if profile == "C": # Silent Struggle
                        stress = random.randint(4, 5) # High Stress
                        sleep = random.randint(4, 6)
                    elif profile == "D": # Critical
                        stress = 5 # Max Stress
                        sleep = random.randint(3, 5)
                    elif profile == "B": # Disengaged
                        stress = random.randint(1, 3) 
                    
                    survey = WellbeingSurvey(
                        student_id=student.student_id,
                        week=week,
                        year=2023,
                        stress=stress,
                        sleep=sleep,
                        status=SurveyStatus.COMPLETED
                    )
                    session.add(survey)

                # -- Attendance --
                course_modules = [m for m in modules if m.course_code == student.course_code]
                active_modules = course_modules[:2] 
                
                for mod in active_modules:
                    status = AttendanceStatus.PRESENT
                    if profile == "B": # Disengaged
                         if random.random() < 0.6: status = AttendanceStatus.ABSENT # High absenteeism
                    elif profile == "D": # Critical
                         if random.random() < 0.4: status = AttendanceStatus.ABSENT
                    
                    att = AttendanceRegister(
                        student_id=student.student_id,
                        module_code=mod.module_code,
                        session_date=week_start, 
                        status=status,
                        source=AttendanceSource.MANUAL
                    )
                    session.add(att)

        # --- 5. Grades ---
        for student in students:
            profile = student._profile
            course_modules = [m for m in modules if m.course_code == student.course_code]
            
            for mod in course_modules:
                grade_val = 70 # Default
                
                if profile == "A": grade_val = random.randint(65, 85)
                elif profile == "B": grade_val = random.randint(30, 50) # Low grades
                elif profile == "C": grade_val = random.randint(75, 95) # High grades
                elif profile == "D": grade_val = random.randint(20, 45) # Low grades
                
                grade = ModuleGrade(
                    student_id=student.student_id,
                    module_code=mod.module_code,
                    final_grade=grade_val
                )
                session.add(grade)
                
                # Create Enrollment (StudentModule)
                enrollment = StudentModule(
                    student_id=student.student_id,
                    module_code=mod.module_code
                )
                session.add(enrollment)
        
        session.flush()

        # --- 6. Calculate Risk ---
        print("Calculating risk scores...")
        weights = RiskWeightsDTO(
            stress_weight=0.4,
            misses_weight=0.3,
            grade_weight=0.3,
            critical_stress_threshold=4,
            disengagement_misses_threshold=3,
            silent_struggle_grade_threshold=70.0,
            silent_struggle_stress_threshold=4
        )
        calculator = RiskCalculator(weights)

        for student in students:
            # Aggregate data
            # Stress (Last 3 weeks avg)
            recent_surveys = [s for s in student.surveys if s.week >= 8]
            avg_stress = sum([s.stress for s in recent_surveys]) / len(recent_surveys) if recent_surveys else 0
            
            # Misses (Total)
            misses = len([a for a in student.attendance_records if a.status == AttendanceStatus.ABSENT])
            
            # Grade (Avg)
            avg_grade = sum([g.final_grade for g in student.grades]) / len(student.grades) if student.grades else 0
            
            # Calculate
            risk_result = calculator.calculate_risk(int(avg_stress), misses, avg_grade)
            student.current_risk_score = risk_result["score"]
            student.consecutive_misses = misses # Simplified

        session.commit()
        print("Database seeded successfully!")
        print("Stats:")
        print(f"- {len(users) + len(student_users)} Users created")
        print(f"- {len(students)} Students")
        print(f"- {len(modules)} Modules")
        print("Profiles distributed: A (Healthy), B (Disengaged), C (Silent Struggle), D (Critical)")

if __name__ == "__main__":
    seed_db()
