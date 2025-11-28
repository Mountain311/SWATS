import pytest
from src.app import create_app
from src.core.security import PasswordService

@pytest.fixture
def client():
    app = create_app("sqlite:///:memory:")
    app.config["TESTING"] = True
    with app.test_client() as client:
        with app.app_context():
            # Create test users
            from src.models.user import User
            from src.models.base import Base
            Base.metadata.create_all(app.db_session_factory().get_bind())
            
            session = app.db_session_factory()
            ps = PasswordService()
            pw = ps.hash_password("password")
            
            officer = User(user_id="officer", username="officer", password_hash=pw, roles=["OFFICER"])
            director = User(user_id="director", username="director", password_hash=pw, roles=["DIRECTOR"])
            
            session.add_all([officer, director])
            session.commit()
            
        yield client

def login(client, username, password):
    return client.post("/auth/login", json={"username": username, "password": password})

def test_officer_dashboard_elements(client):
    """Test that Officer dashboard contains Risk Analytics button."""
    # Login
    resp = login(client, "officer", "password")
    assert resp.status_code == 200
    token = resp.json["access_token"]
    
    # Get Dashboard (simulated by checking template rendering via UI route if it existed, 
    # but since UI is client-side rendered mostly, we check the static HTML serving or specific UI endpoints)
    # The UI routes are served by src.api.ui
    
    # We need to set the cookie or header for the UI route to render correctly? 
    # Actually, the UI routes in src/api/ui.py usually render the template.
    # Let's check src/api/ui.py to see how dashboard is served.
    
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    # Check for Risk Analytics Link (which is visible to Officer/Director)
    # The text might be split by newlines, so check for the href or a substring
    assert 'href="/analytics"' in html
    assert 'Risk' in html and 'Analytics' in html
    
def test_admin_dashboard_import_form(client):
    """Test that Admin dashboard contains Import Users form."""
    # The admin page is served at /admin
    # Note: The admin route might be protected or require specific role context
    # Let's login as officer first (who has admin rights)
    login(client, "officer", "password")
    
    resp = client.get("/admin")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    # Check for Import Users form
    assert 'id="userImportForm"' in html
    assert 'Import Users' in html
    assert 'type="file"' in html

def test_director_dashboard_elements(client):
    """Test that Director dashboard contains Academic Analytics button."""
    login(client, "director", "password")
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    # Check for Academic Analytics Link
    assert 'href="/academic-analytics"' in html
    assert 'Academic' in html and 'Analytics' in html

def test_login_page_elements(client):
    """Test Login page contains username/password inputs."""
    resp = client.get("/login")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    assert 'id="username"' in html
    assert 'id="password"' in html
    assert 'type="submit"' in html

def test_student_dashboard_elements(client):
    """Test Student dashboard contains Survey button."""
    # Create student user
    with client.application.app_context():
        from src.models.user import User
        from src.core.security import PasswordService
        session = client.application.db_session_factory()
        ps = PasswordService()
        pw = ps.hash_password("password")
        if not session.query(User).filter_by(user_id="student").first():
            student = User(user_id="student", username="student", password_hash=pw, roles=["STUDENT"])
            session.add(student)
            session.commit()

    login(client, "student", "password")
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    assert 'href="/survey"' in html
    assert 'Take' in html and 'Survey' in html

def test_leader_dashboard_elements(client):
    """Test Module Leader dashboard contains View Modules button."""
    # Create leader user
    with client.application.app_context():
        from src.models.user import User
        from src.core.security import PasswordService
        session = client.application.db_session_factory()
        ps = PasswordService()
        pw = ps.hash_password("password")
        if not session.query(User).filter_by(user_id="leader").first():
            leader = User(user_id="leader", username="leader", password_hash=pw, roles=["STAFF"])
            session.add(leader)
            session.commit()

    login(client, "leader", "password")
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    assert 'href="/leader"' in html
    assert 'View' in html and 'Modules' in html

def test_survey_page_elements(client):
    """Test Survey page contains inputs."""
    login(client, "student", "password")
    resp = client.get("/survey")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    assert 'id="stress"' in html
    assert 'id="sleep"' in html
    # Button text is "Submit" and "Skip Survey" (ignoring whitespace)
    assert 'Submit' in html
    assert 'Skip' in html and 'Survey' in html

def test_admin_page_full_elements(client):
    """Test Admin page contains all forms."""
    login(client, "officer", "password")
    resp = client.get("/admin")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    # Create User Form
    assert 'id="createUserForm"' in html
    assert 'id="newUsername"' in html
    assert 'id="newRole"' in html
    
    # Import Attendance Form
    assert 'id="importForm"' in html
    assert 'Import Attendance' in html

def test_enrollment_page_elements(client):
    """Test Enrollment page elements."""
    login(client, "director", "password")
    resp = client.get("/enrollment")
    assert resp.status_code == 200
    html = resp.data.decode()
    
    assert 'id="courseSelect"' in html
    assert 'id="moduleSelect"' in html
    # Button text is "Enroll"
    assert 'Enroll' in html
