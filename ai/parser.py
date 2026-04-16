from PyPDF2 import PdfReader

def extract_text_from_pdf(file_path):
    text = ""

    reader = PdfReader(file_path)

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text

    return text


# 🔥 NEW FUNCTION
def extract_skills(text):
    skills_list = [
        "python", "java", "c++", "html", "css", "javascript",
        "sql", "mysql", "mongodb", "aws", "docker", "flask",
        "django", "machine learning", "data science"
    ]

    found_skills = []

    text = text.lower()

    for skill in skills_list:
        if skill in text:
            found_skills.append(skill)

    return found_skills