from typing import List, Dict, Any, Optional
from src.repositories.student_repository import StudentRepository
from src.services.anonymization_service import AnonymizationService
from src.models.course import Course

class AnalyticsService:
    def __init__(self, student_repo: StudentRepository, anon_service: AnonymizationService):
        self.student_repo = student_repo
        self.anon_service = anon_service

    def _get_director_course(self, user_id: str) -> Optional[str]:
        """Fetch the course code assigned to a Director."""
        course = self.student_repo.session.query(Course).filter_by(director_user_id=user_id).first()
        return course.course_code if course else None

    def _get_all_student_data(self, course_code: str = None) -> List[Dict[str, Any]]:
        # Helper to fetch and format data
        query = self.student_repo.session.query(self.student_repo.model)
        
        if course_code:
            query = query.filter_by(course_code=course_code)
            
        students = query.all()
        data = []
        for s in students:
            # Join with User to get PII if needed
            username = s.user.username if s.user else None
            first_name = s.user.first_name if s.user else None
            last_name = s.user.last_name if s.user else None
            
            data.append({
                "student_id": s.student_id,
                "risk_score": s.current_risk_score,
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "course_code": s.course_code
            })
        return data

    def get_correlations(self, role: str, user_id: str = None) -> List[Dict[str, Any]]:
        """
        Returns data for correlation analysis.
        DIRECTOR: Anonymized, Filtered by Course
        OFFICER: Full
        """
        course_filter = None
        if role == "DIRECTOR" and user_id:
            course_filter = self._get_director_course(user_id)
            
        raw_data = self._get_all_student_data(course_filter)
        
        if role == "DIRECTOR":
            # Pseudonymized: Real ID, but no PII
            return [self.anon_service.anonymize_student(d, hash_id=False) for d in raw_data]
        
        return raw_data

    def get_risk_list(self, role: str, user_id: str = None) -> List[Dict[str, Any]]:
        """
        Returns list of at-risk students.
        DIRECTOR: Anonymized, Filtered by Course
        OFFICER: Full Data
        """
        course_filter = None
        if role == "DIRECTOR" and user_id:
            course_filter = self._get_director_course(user_id)

        raw_data = self._get_all_student_data(course_filter)

        if role == "DIRECTOR":
            # Anonymized: Hashed ID, Risk Score ONLY
            results = []
            for d in raw_data:
                anon = self.anon_service.anonymize_student(d, hash_id=True)
                # Keep only risk_score and student_id (hashed)
                filtered = {
                    "student_id": anon["student_id"],
                    "risk_score": anon["risk_score"]
                }
                results.append(filtered)
            return results
            
        # OFFICER: Full Data
        # Format names for display
        results = []
        for d in raw_data:
            fname = d.get("first_name")
            lname = d.get("last_name")
            if fname and lname:
                d["username"] = f"{fname} {lname}"
            results.append(d)
            
        return results

    def get_student_details(self, student_id: str) -> Dict[str, Any]:
        student = self.student_repo.get_by_id(student_id)
        if not student:
            return None
            
        # Serialize Attendance
        attendance = []
        for r in student.attendance_records:
            attendance.append({
                "date": r.session_date.isoformat(),
                "module": r.module_code,
                "status": r.status.value
            })
            
        # Serialize Grades
        grades = []
        for g in student.grades:
            grades.append({
                "module": g.module_code,
                "grade": g.final_grade
            })

        # Serialize Surveys
        surveys = []
        for s in student.surveys:
            surveys.append({
                "week": s.week,
                "stress": s.stress,
                "sleep": s.sleep,
                "status": s.status.value
            })
            
        # Construct Name
        name = "Unknown"
        if student.user:
            if student.user.first_name and student.user.last_name:
                name = f"{student.user.first_name} {student.user.last_name}"
            else:
                name = student.user.username

        return {
            "student_id": student.student_id,
            "username": name,
            "risk_score": student.current_risk_score,
            "attendance": attendance,
            "grades": grades,
            "surveys": surveys,
            "course_code": student.course_code
        }

    def get_academic_list(self, user_id: str = None) -> List[Dict[str, Any]]:
        """
        Returns list of students with academic data (Real IDs, Avg Grade, Attendance %).
        For DIRECTOR role.
        """
        course_filter = None
        if user_id:
            course_filter = self._get_director_course(user_id)

        raw_data = self._get_all_student_data(course_filter)
        
        results = []
        for d in raw_data:
            # Get student object to calculate stats
            student = self.student_repo.get_by_id(d["student_id"])
            if not student: 
                continue

            # Avg Grade
            grades = [g.final_grade for g in student.grades]
            avg_grade = sum(grades) / len(grades) if grades else 0
            
            # Attendance %
            total_sessions = len(student.attendance_records)
            present = len([a for a in student.attendance_records if a.status.value == "PRESENT"])
            att_pct = (present / total_sessions * 100) if total_sessions > 0 else 0
            
            # Anonymize (Pseudonymize) - Real ID, No PII
            anon = self.anon_service.anonymize_student(d, hash_id=False)
            
            # Add stats
            anon["average_grade"] = round(avg_grade, 1)
            anon["attendance_percentage"] = round(att_pct, 1)
            
            # Restore Username (Pseudonymized Name)
            # Use First/Last Name if available, else Username
            fname = d.get("first_name")
            lname = d.get("last_name")
            if fname and lname:
                full_name = f"{fname} {lname}"
            else:
                full_name = d.get("username", "Unknown")
                
            anon["username"] = full_name
            
            # Remove Risk Score
            if "risk_score" in anon:
                del anon["risk_score"]
                
            results.append(anon)
            
        return results

    def get_academic_stats(self, user_id: str = None) -> Dict[str, Any]:
        """
        Returns aggregate stats for courses and modules.
        """
        query = self.student_repo.session.query(self.student_repo.model)
        
        if user_id:
            course_filter = self._get_director_course(user_id)
            if course_filter:
                query = query.filter_by(course_code=course_filter)
                
        students = query.all()
        
        course_stats = {}
        module_stats = {}
        
        for s in students:
            # Course Stats
            if s.course_code not in course_stats:
                course_stats[s.course_code] = {"grades": [], "attendance": []}
            
            grades = [g.final_grade for g in s.grades]
            if grades:
                course_stats[s.course_code]["grades"].extend(grades)
                
            total_sessions = len(s.attendance_records)
            present = len([a for a in s.attendance_records if a.status.value == "PRESENT"])
            if total_sessions > 0:
                course_stats[s.course_code]["attendance"].append(present / total_sessions * 100)
                
            # Module Stats
            for g in s.grades:
                if g.module_code not in module_stats:
                    module_stats[g.module_code] = {"grades": []}
                module_stats[g.module_code]["grades"].append(g.final_grade)
                
        # Calculate Averages
        final_course_stats = []
        for code, data in course_stats.items():
            avg_g = sum(data["grades"]) / len(data["grades"]) if data["grades"] else 0
            avg_a = sum(data["attendance"]) / len(data["attendance"]) if data["attendance"] else 0
            final_course_stats.append({
                "course_code": code,
                "average_grade": round(avg_g, 1),
                "average_attendance": round(avg_a, 1)
            })
            
        final_module_stats = []
        for code, data in module_stats.items():
            avg_g = sum(data["grades"]) / len(data["grades"]) if data["grades"] else 0
            final_module_stats.append({
                "module_code": code,
                "average_grade": round(avg_g, 1)
            })
            
        return {
            "courses": final_course_stats,
            "modules": final_module_stats
        }
