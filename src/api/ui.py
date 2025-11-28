from flask import Blueprint, render_template

blp = Blueprint("ui", "ui", url_prefix="/", template_folder="../templates", static_folder="../static")

@blp.route("/")
def index():
    return render_template("login.html")

@blp.route("/login")
def login():
    return render_template("login.html")

@blp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@blp.route("/survey")
def survey():
    return render_template("survey.html")

@blp.route("/analytics")
def analytics():
    return render_template("analytics.html")

@blp.route("/academic-analytics")
def academic_analytics_page():
    return render_template("academic_analytics.html")

@blp.route("/admin")
def admin():
    return render_template("admin.html")

@blp.route("/enrollment")
def enrollment():
    return render_template("enrollment.html")

@blp.route("/leader")
def leader():
    return render_template("leader.html")
