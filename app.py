from flask import Flask, render_template, request
import os
from ai.parser import extract_text_from_pdf, extract_skills
import mysql.connector

app = Flask(__name__)

# ✅ Upload folder
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ✅ Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Godwin@123",
    database="resume_db"
)
cursor = db.cursor()

# ✅ HOME PAGE
@app.route('/')
def home():
    return render_template('upload.html')

# ✅ UPLOAD ROUTE (THIS WAS MISSING ❗)
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['resume']

    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        text = extract_text_from_pdf(filepath)
        skills = extract_skills(text)

        matched_jobs = match_jobs(skills)

        return render_template("jobs.html", jobs=matched_jobs, skills=skills)

    return render_template('upload.html')

def match_jobs(user_skills):
    matched_jobs = []
    seen_jobs = set()

    cursor.execute("SELECT title, skills, link FROM jobs")
    jobs = cursor.fetchall()

    for job in jobs:
        title = job[0]
        skills_required = job[1].split(",")
        link = job[2]

        if title in seen_jobs:
            continue

        seen_jobs.add(title)

        match_count = 0

        for skill in skills_required:
            if skill.strip() in user_skills:
                match_count += 1

        if match_count > 0:
            score = (match_count / len(skills_required)) * 100

            matched_jobs.append({
                "title": title,
                "score": round(score, 2),
                "link": link
            })

    matched_jobs = sorted(matched_jobs, key=lambda x: x["score"], reverse=True)

    return matched_jobs

# ✅ ATS ROUTE
@app.route('/ats', methods=['GET', 'POST'])
def ats():
    if request.method == 'POST':
        file = request.files['resume']

        if file:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)

            text = extract_text_from_pdf(filepath)
            skills = extract_skills(text)

            required_skills = ["python", "flask", "sql", "html", "css"]

            matched = 0
            missing = []

            for skill in required_skills:
                if skill in skills:
                    matched += 1
                else:
                    missing.append(skill)

            score = (matched / len(required_skills)) * 100

            # 🔥 NEW PART
            recommendations = []
            for skill in missing:
                recommendations.append(f"Learn {skill} to improve your resume")

            return render_template("ats.html", score=score, skills=skills, missing=missing, recommendations=recommendations)

    return render_template("ats.html")

# ✅ RUN
if __name__ == '__main__':
    app.run(debug=True)