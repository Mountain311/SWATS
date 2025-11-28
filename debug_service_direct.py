from src.app import create_app
from src.services.analytics_service import AnalyticsService
from src.services.anonymization_service import AnonymizationService
from src.repositories.student_repository import StudentRepository
import traceback

def debug_direct():
    app = create_app()
    with app.app_context():
        try:
            print("Initializing services...")
            db_session = app.db_session_factory()
            student_repo = StudentRepository(db_session)
            anon_service = AnonymizationService()
            service = AnalyticsService(student_repo, anon_service)
            
            print("Calling get_risk_list('DIRECTOR')...")
            results = service.get_risk_list("DIRECTOR")
            print(f"Success! Got {len(results)} results.")
            print(results[:1])
            
        except Exception:
            traceback.print_exc()

if __name__ == "__main__":
    debug_direct()
