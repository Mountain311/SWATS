from flask import Flask
from flask_smorest import Api
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
import src.models # Ensure all models are registered
from src.models.base import Base
from src.api import auth, surveys, analytics, admin, attendance, enrollment

def create_app(db_url="sqlite:///swats.db"):
    app = Flask(__name__)
    
    # Config
    app.config["API_TITLE"] = "SWATS API"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.0.2"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    
    # Database
    engine = create_engine(db_url)
    # Base.metadata.create_all(engine) # Handled by Alembic usually, but good for dev
    session_factory = sessionmaker(bind=engine)
    Session = scoped_session(session_factory)
    
    app.db_session_factory = Session
    api = Api(app)
    api.register_blueprint(auth.blp)
    api.register_blueprint(surveys.blp)
    api.register_blueprint(analytics.blp)
    api.register_blueprint(admin.blp)
    api.register_blueprint(attendance.blp)
    api.register_blueprint(enrollment.blp)
    
    
    from src.api import modules
    api.register_blueprint(modules.blp)
    
    from src.api import grades
    api.register_blueprint(grades.blp)
    
    from src.api import ui
    app.register_blueprint(ui.blp)
    
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        Session.remove()
        
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
