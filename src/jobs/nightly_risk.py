from sqlalchemy.orm import Session
from src.repositories.student_repository import StudentRepository
from src.repositories.survey_repository import SurveyRepository
from src.repositories.grade_repository import GradeRepository
from src.services.risk.calculator import RiskCalculator
from src.domain.risk import RiskWeightsDTO
from src.models.student import Student
from src.models.survey import WellbeingSurvey
from src.models.grade import ModuleGrade
from sqlalchemy import func

def nightly_risk_job(session: Session):
    student_repo = StudentRepository(session)
    survey_repo = SurveyRepository(session) # We might need to extend this for latest
    grade_repo = GradeRepository(session) # We might need to extend this for average
    
    calculator = RiskCalculator(RiskWeightsDTO())
    
    # 1. Fetch all students
    # In a real app, we might paginate.
    students = session.query(Student).all()
    
    for student in students:
        # 2. Gather Metrics
        
        # A. Stress (Latest Survey)
        # Assuming we want the most recent one.
        latest_survey = session.query(WellbeingSurvey)\
            .filter_by(student_id=student.student_id)\
            .order_by(WellbeingSurvey.year.desc(), WellbeingSurvey.week.desc())\
            .first()
            
        stress = latest_survey.stress if latest_survey and latest_survey.stress else 0
        
        # B. Misses
        misses = student.consecutive_misses
        
        # C. Grade (Average)
        avg_grade_result = session.query(func.avg(ModuleGrade.final_grade))\
            .filter_by(student_id=student.student_id)\
            .scalar()
            
        grade = float(avg_grade_result) if avg_grade_result else 0.0
        
        # 3. Calculate Risk
        result = calculator.calculate_risk(stress, misses, grade)
        
        # 4. Update Student
        student.current_risk_score = result["score"]
        # We could also store the drivers if we added a column for it, 
        # but the requirements just mention risk score on Student model for now.
        # (Actually SRS might mention Risk Profile, but let's stick to updating the score as per task)
        
        session.add(student)
        
    session.commit()
