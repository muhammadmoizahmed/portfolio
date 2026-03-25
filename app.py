from flask import Flask, render_template, request, flash, url_for, session, redirect
import os
import json
from email.message import EmailMessage
import smtplib
import ssl
from datetime import datetime
import urllib.request
import urllib.parse
from werkzeug.utils import secure_filename
import re
import shutil

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key")
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 60 * 60 * 24 * 30

def load_content():
    path = os.path.join(os.path.dirname(__file__), "static", "data", "content.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_content(data):
    path = os.path.join(os.path.dirname(__file__), "static", "data", "content.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def verify_recaptcha(token: str) -> bool:
    secret = os.environ.get("RECAPTCHA_SECRET", "")
    if not secret:
        return True
    if not token:
        return False
    data = urllib.parse.urlencode({"secret": secret, "response": token}).encode()
    req = urllib.request.Request("https://www.google.com/recaptcha/api/siteverify", data=data)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode())
            return bool(result.get("success"))
    except Exception:
        return False

def slugify(text):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "").strip().lower())
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s or "project"

def format_duration(start_str, end_str, is_current):
    try:
        start_date = datetime.strptime(start_str, "%Y-%m")
        formatted_start = start_date.strftime("%b %Y")
    except (ValueError, TypeError):
        formatted_start = start_str or "Unknown"

    if is_current:
        formatted_end = "Present"
    else:
        try:
            end_date = datetime.strptime(end_str, "%Y-%m")
            formatted_end = end_date.strftime("%b %Y")
        except (ValueError, TypeError):
            formatted_end = end_str or "Unknown"
    
    return f"{formatted_start} - {formatted_end}"

@app.route("/")
def index():
    content = load_content()
    site_key = os.environ.get("RECAPTCHA_SITE_KEY", "")
    return render_template("index.html", content=content, year=datetime.now().year, submitted=False, site_key=site_key)

@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    subject = request.form.get("subject", "").strip()
    phone = request.form.get("phone", "").strip()
    message = request.form.get("message", "").strip()
    demo_link = request.form.get("demo_link", "").strip()
    token = request.form.get("g-recaptcha-response", "")
    if not name or not email or not message:
        flash("Please fill all fields.", "error")
        return redirect(url_for("index"))
    if "@" not in email or "." not in email:
        flash("Please enter a valid email.", "error")
        return redirect(url_for("index"))
    if not verify_recaptcha(token):
        flash("reCAPTCHA verification failed.", "error")
        return redirect(url_for("index"))
    gmail_user = os.environ.get("GMAIL_USER", "")
    gmail_pass = os.environ.get("GMAIL_APP_PASSWORD", "")
    receiver = "moizsiddique93@gmail.com"
    if not gmail_user or not gmail_pass:
        flash("Email service not configured.", "error")
        return redirect(url_for("index"))
    msg = EmailMessage()
    msg["Subject"] = f"Portfolio Contact Form{': ' + subject if subject else ''}"
    msg["From"] = gmail_user
    msg["To"] = receiver
    msg["Reply-To"] = email
    msg.set_content(
        f"Name: {name}\nEmail: {email}\nSubject: {subject if subject else 'N/A'}\nPhone: {phone if phone else 'N/A'}\n\nMessage:\n{message}"
    )
    auto = EmailMessage()
    auto["Subject"] = "Thank you for reaching out"
    auto["From"] = gmail_user
    auto["To"] = email
    auto.set_content("Thank you! I will contact you soon.")
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(gmail_user, gmail_pass)
            server.send_message(msg)
            server.send_message(auto)
        flash("Thank you! I will contact you soon.", "success")
    except Exception:
        flash("Failed to send email. Please try again later.", "error")
    return redirect(url_for("index"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        # Use environment variable for security, fallback for dev
        correct_password = os.environ.get("ADMIN_PASSWORD", "moiz@1234556m7890")
        if password == correct_password:
            session["logged_in"] = True
            flash("Logged in successfully.", "success")
            return redirect(url_for("admin"))
        else:
            flash("Invalid password.", "error")
    return render_template("login.html", content=load_content(), year=datetime.now().year)

@app.route("/logout")
def logout():
    session.pop("logged_in", None)
    flash("Logged out.", "success")
    return redirect(url_for("index"))

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
        
    content = load_content()
    if request.method == "POST":
        section = request.form.get("section", "")
        
        if section == "site":
            content["site"]["title"] = request.form.get("title", "").strip()
            content["site"]["brand"] = request.form.get("brand", "").strip()
            content["site"]["role"] = request.form.get("role", "").strip()
            content["site"]["description"] = request.form.get("description", "").strip()
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    content["site"]["image"] = filename
            # Handle resume (PDF)
            if 'resume' in request.files:
                file = request.files['resume']
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    ext = os.path.splitext(filename)[1].lower()
                    if ext == '.pdf':
                        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                        content["site"]["resume"] = filename
                    else:
                        flash("Please upload a PDF file for the resume.", "error")
            flash("Site info updated.", "success")
            
        elif section == "social":
            action = request.form.get("action", "")
            if action == "add":
                name = request.form.get("name", "").strip()
                url = request.form.get("url", "").strip()
                icon = request.form.get("icon", "").strip()
                
                image_filename = ""
                if 'image' in request.files:
                    file = request.files['image']
                    if file and file.filename:
                        filename = secure_filename(file.filename)
                        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                        image_filename = filename
                
                if name and url:
                    entry = {"name": name, "url": url, "icon": icon}
                    if image_filename:
                        entry["image"] = image_filename
                    content["social"].append(entry)
                    flash("Social link added.", "success")
            elif action == "delete":
                idx = int(request.form.get("index", -1))
                if 0 <= idx < len(content["social"]):
                    content["social"].pop(idx)
                    flash("Social link removed.", "success")
            elif action == "update":
                idx = int(request.form.get("index", -1))
                name = request.form.get("name", "").strip()
                url = request.form.get("url", "").strip()
                icon = request.form.get("icon", "").strip()
                
                if 0 <= idx < len(content["social"]):
                    entry = content["social"][idx]
                    entry["name"] = name
                    entry["url"] = url
                    entry["icon"] = icon
                    
                    if 'image' in request.files:
                        file = request.files['image']
                        if file and file.filename:
                            filename = secure_filename(file.filename)
                            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                            entry["image"] = filename
                    
                    content["social"][idx] = entry
                    flash("Social link updated.", "success")

        elif section == "about":
            content["about"]["paragraph"] = request.form.get("paragraph", "").strip()
            flash("About section updated.", "success")

        elif section == "experience":
            action = request.form.get("action", "")
            if "experience" not in content:
                content["experience"] = []
                
            if action == "add":
                company = request.form.get("company", "").strip()
                role = request.form.get("role", "").strip()
                
                # Combine Month/Year into Date string
                s_month = request.form.get("start_month", "").strip()
                s_year = request.form.get("start_year", "").strip()
                start_date = f"{s_year}-{s_month}" if s_month and s_year else ""

                e_month = request.form.get("end_month", "").strip()
                e_year = request.form.get("end_year", "").strip()
                end_date = f"{e_year}-{e_month}" if e_month and e_year else ""

                is_current = request.form.get("is_current") == "on"
                description = request.form.get("description", "").strip()
                
                duration = format_duration(start_date, end_date, is_current)

                if company and role:
                    entry = {
                        "company": company,
                        "role": role,
                        "duration": duration,
                        "start_date": start_date,
                        "end_date": end_date,
                        "is_current": is_current,
                        "description": description
                    }
                    content["experience"].append(entry)
                    flash("Experience added.", "success")
            elif action == "delete":
                idx = int(request.form.get("index", -1))
                if 0 <= idx < len(content["experience"]):
                    content["experience"].pop(idx)
                    flash("Experience removed.", "success")
            elif action == "update":
                idx = int(request.form.get("index", -1))
                if 0 <= idx < len(content["experience"]):
                    company = request.form.get("company", "").strip()
                    role = request.form.get("role", "").strip()
                    
                    # Combine Month/Year into Date string
                    s_month = request.form.get("start_month", "").strip()
                    s_year = request.form.get("start_year", "").strip()
                    start_date = f"{s_year}-{s_month}" if s_month and s_year else ""

                    e_month = request.form.get("end_month", "").strip()
                    e_year = request.form.get("end_year", "").strip()
                    end_date = f"{e_year}-{e_month}" if e_month and e_year else ""

                    is_current = request.form.get("is_current") == "on"
                    description = request.form.get("description", "").strip()
                    
                    duration = format_duration(start_date, end_date, is_current)

                    entry = content["experience"][idx]
                    entry["company"] = company
                    entry["role"] = role
                    entry["duration"] = duration
                    entry["start_date"] = start_date
                    entry["end_date"] = end_date
                    entry["is_current"] = is_current
                    entry["description"] = description
                    content["experience"][idx] = entry
                    flash("Experience updated.", "success")
            
        elif section == "skills":
            action = request.form.get("action", "").strip()
            if action == "add":
                name = request.form.get("name", "").strip()
                icon = request.form.get("icon", "").strip()
                level = request.form.get("level", "").strip()
                image_filename = ""
                if 'image' in request.files:
                    file = request.files['image']
                    if file and file.filename:
                        filename = secure_filename(file.filename)
                        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                        image_filename = filename
                
                if name:
                    entry = {"name": name, "icon": icon}
                    if level:
                        entry["level"] = level
                    if image_filename:
                        entry["image"] = image_filename
                    content["skills"].append(entry)
                    flash("Skill added.", "success")
                    
                    # Auto-sort skills by level after adding
                    def sort_key(skill_item):
                        level = skill_item.get("level", "")
                        if level == "Advanced":
                            return 1
                        elif level == "Intermediate":
                            return 2
                        elif level == "Basic":
                            return 3
                        else:
                            return 4
                    
                    content["skills"].sort(key=sort_key)
            elif action == "delete":
                idx = int(request.form.get("index", -1))
                if 0 <= idx < len(content["skills"]):
                    content["skills"].pop(idx)
                    flash("Skill removed.", "success")
            elif action == "update":
                idx = int(request.form.get("index", -1))
                if 0 <= idx < len(content["skills"]):
                    name = request.form.get("name", "").strip()
                    icon = request.form.get("icon", "").strip()
                    level = request.form.get("level", "").strip()
                    # Keep existing image if no new one
                    existing = content["skills"][idx]
                    image_filename = existing.get("image", "")
                    
                    if 'image' in request.files:
                        file = request.files['image']
                        if file and file.filename:
                            filename = secure_filename(file.filename)
                            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                            image_filename = filename
                    
                    content["skills"][idx] = {"name": name, "icon": icon}
                    if level:
                        content["skills"][idx]["level"] = level
                    else:
                        content["skills"][idx].pop("level", None)
                    if image_filename:
                        content["skills"][idx]["image"] = image_filename
                    flash("Skill updated.", "success")
                    
                    # Auto-sort skills by level after update
                    def sort_key(skill_item):
                        level = skill_item.get("level", "")
                        if level == "Advanced":
                            return 1
                        elif level == "Intermediate":
                            return 2
                        elif level == "Basic":
                            return 3
                        else:
                            return 4
                    
                    content["skills"].sort(key=sort_key)

        elif section == "project":
            idx = request.form.get("index", "").strip()
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            link = request.form.get("link", "").strip()
            demo_link = request.form.get("demo_link", "").strip()
            
            # Handle new images
            new_images = []
            if 'new_images' in request.files:
                files = request.files.getlist('new_images')
                for file in files:
                    if file and file.filename:
                        filename = secure_filename(file.filename)
                        if idx.isdigit():
                            i_temp = int(idx)
                        else:
                            i_temp = None
                        slug = slugify(title if title else f"project-{i_temp if i_temp is not None else len(content.get('projects', {}).get('all', []))}")
                        folder = os.path.join(app.config['UPLOAD_FOLDER'], "projects", slug)
                        os.makedirs(folder, exist_ok=True)
                        dest = os.path.join(folder, filename)
                        file.save(dest)
                        rel = os.path.join("projects", slug, filename).replace("\\", "/")
                        new_images.append(rel)
            
            # Handle PDF upload
            pdf_filename = ""
            if 'pdf_file' in request.files:
                file = request.files['pdf_file']
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    if filename.lower().endswith('.pdf'):
                        if idx.isdigit():
                            i_temp = int(idx)
                        else:
                            i_temp = None
                        slug = slugify(title if title else f"project-{i_temp if i_temp is not None else len(content.get('projects', {}).get('all', []))}")
                        folder = os.path.join(app.config['UPLOAD_FOLDER'], "projects", slug)
                        os.makedirs(folder, exist_ok=True)
                        dest = os.path.join(folder, filename)
                        file.save(dest)
                        pdf_filename = os.path.join("projects", slug, filename).replace("\\", "/")
                    else:
                        flash("Please upload a PDF file.", "error")
            
            action = request.form.get("action", "save")
            
            if action == "delete" and idx.isdigit():
                i = int(idx)
                if 0 <= i < len(content.get("projects", {}).get("all", [])):
                    entry = content["projects"]["all"].pop(i)
                    imgs = entry.get("images", [])
                    if imgs:
                        first = imgs[0]
                        parts = first.split("/")
                        if len(parts) >= 2:
                            folder = os.path.join(app.config['UPLOAD_FOLDER'], parts[0], parts[1])
                            if os.path.isdir(folder):
                                try:
                                    shutil.rmtree(folder)
                                except Exception:
                                    pass
                    flash("Project deleted.", "success")
            elif not title or not description:
                flash("Title and description are required.", "error")
            else:
                if idx.isdigit():
                    i = int(idx)
                    if 0 <= i < len(content.get("projects", {}).get("all", [])):
                        entry = content["projects"]["all"][i]
                        entry["title"] = title
                        entry["description"] = description
                        if link:
                            entry["link"] = link
                        else:
                            entry.pop("link", None)
                        if demo_link:
                            entry["demo_link"] = demo_link
                        else:
                            entry.pop("demo_link", None)
                            
                        # Handle deletions
                        delete_images = request.form.getlist("delete_images")
                        current_images = entry.get("images", [])
                        remaining_images = []
                        for img in current_images:
                            if img in delete_images:
                                path = os.path.join(app.config['UPLOAD_FOLDER'], img)
                                if os.path.isfile(path):
                                    try:
                                        os.remove(path)
                                    except Exception:
                                        pass
                            else:
                                remaining_images.append(img)
                        
                        # Combine
                        entry["images"] = remaining_images + new_images
                        if pdf_filename:
                            entry["pdf"] = pdf_filename
                        content["projects"]["all"][i] = entry
                        flash("Project updated.", "success")
                    else:
                        flash("Invalid index.", "error")
                else:
                    entry = {"title": title, "description": description, "images": new_images}
                    if link:
                        entry["link"] = link
                    if demo_link:
                        entry["demo_link"] = demo_link
                    if pdf_filename:
                        entry["pdf"] = pdf_filename
                    content["projects"]["all"].append(entry)
                    flash("Project added.", "success")
        
        elif section == "contact":
            content.setdefault("contact", {})
            content["contact"]["email"] = request.form.get("email", "").strip()
            content["contact"]["phone"] = request.form.get("phone", "").strip()
            content["contact"]["address"] = request.form.get("address", "").strip()
            content["contact"]["form_message"] = request.form.get("form_message", "").strip()
            flash("Contact settings updated.", "success")
        
        save_content(content)
        return redirect(url_for("admin"))

    return render_template("admin.html", content=content, year=datetime.now().year)

@app.after_request
def add_caching_headers(response):
    try:
        path = request.path or ""
        if path.startswith("/static/"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    except Exception:
        pass
    return response

if __name__ == "__main__":
    app.run(debug=True)
