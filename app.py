
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
from models import (
    db,
    Admin,
    Profile,
    Skill,
    Education,
    Project,
    Certificate,
    Contact
)
import os


app = Flask(__name__)

# =========================
# APP CONFIGURATION
# =========================

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "portfolio_secret_key_change_this"
)

# =========================
# DATABASE CONFIGURATION
# =========================

# For local development:
# Uses your current MySQL database if DATABASE_URL
# is not set.

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL",
    "mysql+pymysql://root:Ashemi_13@127.0.0.1:3306/portfolio_db"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# =========================
# UPLOAD CONFIGURATION
# =========================

UPLOAD_FOLDER = os.path.join(
    app.root_path,
    "static",
    "uploads"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# =========================
# HOME
# =========================

@app.route("/")
def home():

    profile = Profile.query.first()
    skills = Skill.query.all()
    education = Education.query.all()
    projects = Project.query.all()
    certificates = Certificate.query.all()

    return render_template(
        "index.html",
        profile=profile,
        skills=skills,
        education=education,
        projects=projects,
        certificates=certificates
    )


# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        admin = Admin.query.filter_by(
            username=username,
            password=password
        ).first()

        if admin:

            session["admin_id"] = admin.id

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template("login.html")


# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# =========================
# ADMIN DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        profile=Profile.query.first(),
        skills=Skill.query.all(),
        education=Education.query.all(),
        projects=Project.query.all(),
        certificates=Certificate.query.all(),
        contacts=Contact.query.all()
    )


# =========================
# UPDATE PROFILE
# =========================

@app.route("/update-profile", methods=["POST"])
def update_profile():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    profile = Profile.query.first()

    if profile is None:
        profile = Profile()

    profile.name = request.form.get("name", "")
    profile.title = request.form.get("title", "")
    profile.about = request.form.get("about", "")
    profile.email = request.form.get("email", "")
    profile.phone = request.form.get("phone", "")
    profile.location = request.form.get("location", "")

    # =========================
    # PROFILE PHOTO
    # =========================

    photo = request.files.get("photo")

    if photo and photo.filename:

        filename = secure_filename(photo.filename)

        photo.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )

        profile.photo = filename

    db.session.add(profile)
    db.session.commit()

    return redirect(url_for("dashboard"))


# =========================
# ADD SKILL
# =========================

@app.route("/add-skill", methods=["POST"])
def add_skill():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    skill = Skill(
        skill_name=request.form.get("skill_name", ""),
        skill_level=request.form.get("skill_level", "")
    )

    db.session.add(skill)
    db.session.commit()

    return redirect(url_for("dashboard"))


# =========================
# DELETE SKILL
# =========================

@app.route("/delete-skill/<int:id>")
def delete_skill(id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    skill = Skill.query.get_or_404(id)

    db.session.delete(skill)
    db.session.commit()

    return redirect(url_for("dashboard"))


# =========================
# ADD PROJECT
# =========================

@app.route("/add-project", methods=["POST"])
def add_project():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    project = Project(
        title=request.form.get("title", ""),
        description=request.form.get("description", ""),
        technologies=request.form.get("technologies", ""),
        github_link=request.form.get("github_link", ""),
        project_link=request.form.get("project_link", "")
    )

    db.session.add(project)
    db.session.commit()

    return redirect(url_for("dashboard"))


# =========================
# DELETE PROJECT
# =========================

@app.route("/delete-project/<int:id>")
def delete_project(id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    project = Project.query.get_or_404(id)

    db.session.delete(project)
    db.session.commit()

    return redirect(url_for("dashboard"))


# =========================
# ADD CERTIFICATE
# =========================

@app.route("/add-certificate", methods=["POST"])
def add_certificate():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    certificate = Certificate(
        title=request.form.get("title", ""),
        issuer=request.form.get("issuer", ""),
        issue_date=request.form.get("issue_date", ""),
        certificate_link=request.form.get(
            "certificate_link",
            ""
        )
    )

    db.session.add(certificate)
    db.session.commit()

    return redirect(url_for("dashboard"))


# =========================
# CONTACT FORM
# =========================

@app.route("/contact", methods=["POST"])
def contact():

    message = Contact(
        name=request.form.get("name", ""),
        email=request.form.get("email", ""),
        subject=request.form.get("subject", ""),
        message=request.form.get("message", "")
    )

    db.session.add(message)
    db.session.commit()

    return redirect(url_for("home"))


# =========================
# DELETE CONTACT MESSAGE
# =========================

@app.route("/delete-contact/<int:id>")
def delete_contact(id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    message = Contact.query.get_or_404(id)

    db.session.delete(message)
    db.session.commit()

    return redirect(url_for("dashboard"))


# =========================
# RUN APPLICATION
# =========================

if __name__ == "__main__":
    app.run(debug=True)
