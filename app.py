
from flask import Flask, render_template, request, send_from_directory
import pymupdf
from docx import Document
import re
import io

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx"}


# --------------------------------------------------
# SERVE CSS AND JAVASCRIPT FROM PUBLIC FOLDER
# --------------------------------------------------

@app.route("/css/<path:filename>")
def serve_css(filename):
    return send_from_directory("public/css", filename)


@app.route("/js/<path:filename>")
def serve_js(filename):
    return send_from_directory("public/js", filename)


# --------------------------------------------------
# ROLE REQUIREMENTS
# --------------------------------------------------

ROLE_REQUIREMENTS = {
    "Data Analyst": {
        "Python": [r"\bpython\b"],
        "SQL": [r"\bsql\b"],
        "Excel": [r"\bexcel\b", r"\bmicrosoft excel\b"],
        "Pandas": [r"\bpandas\b"],
        "NumPy": [r"\bnumpy\b"],
        "Statistics": [r"\bstatistics\b", r"\bstatistical analysis\b"],
        "Power BI": [r"\bpower\s*bi\b"],
        "Tableau": [r"\btableau\b"],
        "Matplotlib": [r"\bmatplotlib\b"],
        "Seaborn": [r"\bseaborn\b"],
        "Data Cleaning": [
            r"\bdata cleaning\b",
            r"\bdata cleansing\b",
            r"\bdata preprocessing\b"
        ],
        "Data Visualization": [
            r"\bdata visualization\b",
            r"\bdata visualisation\b"
        ]
    },

    "Python Developer": {
        "Python": [r"\bpython\b"],
        "OOP": [
            r"\boop\b",
            r"\bobject[- ]oriented programming\b"
        ],
        "Data Structures": [
            r"\bdata structures\b",
            r"\bdata structure\b"
        ],
        "Algorithms": [r"\balgorithms?\b"],
        "Flask": [r"\bflask\b"],
        "Django": [r"\bdjango\b"],
        "REST API": [
            r"\brest api\b",
            r"\brestful api\b"
        ],
        "SQL": [r"\bsql\b"],
        "MySQL": [r"\bmysql\b"],
        "Git": [r"\bgit\b"],
        "Testing": [
            r"\btesting\b",
            r"\bunit testing\b",
            r"\bpytest\b"
        ],
        "Problem Solving": [r"\bproblem[- ]solving\b"]
    },

    "Web Developer": {
        "HTML": [r"\bhtml\b"],
        "CSS": [r"\bcss\b"],
        "JavaScript": [r"\bjavascript\b"],
        "React": [r"\breact(?:\.js)?\b"],
        "Node.js": [r"\bnode\.?js\b"],
        "Bootstrap": [r"\bbootstrap\b"],
        "Responsive Design": [
            r"\bresponsive design\b",
            r"\bresponsive website\b"
        ],
        "Python": [r"\bpython\b"],
        "Flask": [r"\bflask\b"],
        "SQL": [r"\bsql\b"],
        "Git": [r"\bgit\b"],
        "REST API": [
            r"\brest api\b",
            r"\brestful api\b"
        ]
    },

    "Machine Learning Engineer": {
        "Python": [r"\bpython\b"],
        "Statistics": [
            r"\bstatistics\b",
            r"\bstatistical analysis\b"
        ],
        "Linear Algebra": [r"\blinear algebra\b"],
        "NumPy": [r"\bnumpy\b"],
        "Pandas": [r"\bpandas\b"],
        "Scikit-learn": [
            r"\bscikit[- ]learn\b",
            r"\bsklearn\b"
        ],
        "TensorFlow": [r"\btensorflow\b"],
        "PyTorch": [r"\bpytorch\b"],
        "Machine Learning": [
            r"\bmachine learning\b",
            r"\bml algorithms\b"
        ],
        "Deep Learning": [r"\bdeep learning\b"],
        "Data Preprocessing": [
            r"\bdata preprocessing\b",
            r"\bdata cleaning\b"
        ],
        "Model Evaluation": [
            r"\bmodel evaluation\b",
            r"\bmodel validation\b"
        ]
    }
}


# --------------------------------------------------
# LEARNING RECOMMENDATIONS AND RESOURCES
# --------------------------------------------------

SKILL_RECOMMENDATIONS = {
    "Python": {
        "recommendation": "Strengthen Python fundamentals, functions, modules and practical programming.",
        "url": "https://docs.python.org/3/tutorial/"
    },
    "OOP": {
        "recommendation": "Learn classes, objects, inheritance, encapsulation and polymorphism in Python.",
        "url": "https://docs.python.org/3/tutorial/classes.html"
    },
    "Data Structures": {
        "recommendation": "Study arrays, lists, stacks, queues, trees and dictionaries.",
        "url": "https://www.geeksforgeeks.org/data-structures/"
    },
    "Algorithms": {
        "recommendation": "Practice searching, sorting, recursion and algorithm complexity.",
        "url": "https://www.geeksforgeeks.org/fundamentals-of-algorithms/"
    },
    "Flask": {
        "recommendation": "Learn Flask routing, templates, forms and database integration.",
        "url": "https://flask.palletsprojects.com/en/stable/tutorial/"
    },
    "Django": {
        "recommendation": "Learn Django models, views, templates and database integration.",
        "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/"
    },
    "REST API": {
        "recommendation": "Learn HTTP methods, JSON, API endpoints and REST API development.",
        "url": "https://restfulapi.net/"
    },
    "SQL": {
        "recommendation": "Practice SQL queries, joins, grouping and database management.",
        "url": "https://www.w3schools.com/sql/"
    },
    "MySQL": {
        "recommendation": "Learn MySQL database creation, queries, joins and relationships.",
        "url": "https://dev.mysql.com/doc/"
    },
    "Git": {
        "recommendation": "Learn version control, commits, branches and GitHub workflows.",
        "url": "https://git-scm.com/doc"
    },
    "Testing": {
        "recommendation": "Learn unit testing, test cases, debugging and pytest.",
        "url": "https://docs.pytest.org/en/stable/"
    },
    "Problem Solving": {
        "recommendation": "Improve logical thinking by solving programming challenges regularly.",
        "url": "https://www.hackerrank.com/domains/algorithms"
    },
    "Excel": {
        "recommendation": "Practice formulas, pivot tables, charts and data analysis in Excel.",
        "url": "https://support.microsoft.com/excel"
    },
    "Pandas": {
        "recommendation": "Learn DataFrames, data cleaning, filtering and data manipulation.",
        "url": "https://pandas.pydata.org/docs/getting_started/"
    },
    "NumPy": {
        "recommendation": "Study arrays, numerical operations and scientific computing.",
        "url": "https://numpy.org/learn/"
    },
    "Statistics": {
        "recommendation": "Study probability, distributions, hypothesis testing and descriptive statistics.",
        "url": "https://www.khanacademy.org/math/statistics-probability"
    },
    "Power BI": {
        "recommendation": "Learn dashboards, data modeling, Power Query and DAX.",
        "url": "https://learn.microsoft.com/en-us/power-bi/"
    },
    "Tableau": {
        "recommendation": "Practice data visualization, dashboards and interactive reports.",
        "url": "https://www.tableau.com/learn/training"
    },
    "Matplotlib": {
        "recommendation": "Learn plotting, charts and data visualization using Matplotlib.",
        "url": "https://matplotlib.org/stable/tutorials/"
    },
    "Seaborn": {
        "recommendation": "Learn statistical charts and visualization using Seaborn.",
        "url": "https://seaborn.pydata.org/tutorial.html"
    },
    "Data Cleaning": {
        "recommendation": "Practice handling missing values, duplicates and inconsistent data.",
        "url": "https://pandas.pydata.org/docs/user_guide/missing_data.html"
    },
    "Data Visualization": {
        "recommendation": "Learn how to communicate data insights through clear charts and dashboards.",
        "url": "https://www.data-to-viz.com/"
    },
    "HTML": {
        "recommendation": "Learn semantic HTML, forms, links and page structure.",
        "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content"
    },
    "CSS": {
        "recommendation": "Practice layouts, Flexbox, Grid, styling and responsive design.",
        "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics"
    },
    "JavaScript": {
        "recommendation": "Learn variables, functions, DOM manipulation and asynchronous JavaScript.",
        "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"
    },
    "React": {
        "recommendation": "Learn components, props, state and React application development.",
        "url": "https://react.dev/learn"
    },
    "Node.js": {
        "recommendation": "Learn server-side JavaScript, modules and backend development.",
        "url": "https://nodejs.org/en/learn"
    },
    "Bootstrap": {
        "recommendation": "Learn Bootstrap components, grid layouts and responsive styling.",
        "url": "https://getbootstrap.com/docs/"
    },
    "Responsive Design": {
        "recommendation": "Practice mobile-first layouts, media queries and flexible interfaces.",
        "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design"
    },
    "Linear Algebra": {
        "recommendation": "Study vectors, matrices and mathematical operations used in machine learning.",
        "url": "https://www.khanacademy.org/math/linear-algebra"
    },
    "Scikit-learn": {
        "recommendation": "Learn model training, preprocessing and machine learning pipelines.",
        "url": "https://scikit-learn.org/stable/getting_started.html"
    },
    "TensorFlow": {
        "recommendation": "Learn neural networks and model building with TensorFlow.",
        "url": "https://www.tensorflow.org/tutorials"
    },
    "PyTorch": {
        "recommendation": "Practice tensors, neural networks and deep learning with PyTorch.",
        "url": "https://pytorch.org/tutorials/"
    },
    "Machine Learning": {
        "recommendation": "Study supervised learning, unsupervised learning and model training.",
        "url": "https://developers.google.com/machine-learning/crash-course"
    },
    "Deep Learning": {
        "recommendation": "Learn neural networks, backpropagation and deep learning architectures.",
        "url": "https://www.deeplearning.ai/"
    },
    "Data Preprocessing": {
        "recommendation": "Practice preparing datasets, scaling features and handling missing values.",
        "url": "https://scikit-learn.org/stable/modules/preprocessing.html"
    },
    "Model Evaluation": {
        "recommendation": "Learn accuracy, precision, recall, F1 score and cross-validation.",
        "url": "https://scikit-learn.org/stable/modules/model_evaluation.html"
    }
}


def generate_skill_recommendations(missing_skills):
    recommendations = []

    for skill in missing_skills:
        resource = SKILL_RECOMMENDATIONS.get(skill)

        if resource:
            recommendations.append({
                "skill": skill,
                "recommendation": resource["recommendation"],
                "url": resource["url"]
            })

    return recommendations


# --------------------------------------------------
# FILE HANDLING
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def extract_pdf_text(file_bytes):
    text = []

    with pymupdf.open(stream=file_bytes, filetype="pdf") as pdf:
        for page in pdf:
            text.append(page.get_text())

    return "\n".join(text)


def extract_docx_text(file_bytes):
    document = Document(io.BytesIO(file_bytes))

    paragraphs = [
        paragraph.text for paragraph in document.paragraphs
    ]

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                paragraphs.append(cell.text)

    return "\n".join(paragraphs)


# --------------------------------------------------
# SKILL DETECTION AND GAP ANALYSIS
# --------------------------------------------------

def detect_skills(resume_text, selected_role):
    detected = []

    role_skills = ROLE_REQUIREMENTS[selected_role]

    for skill, patterns in role_skills.items():
        for pattern in patterns:
            if re.search(pattern, resume_text, re.IGNORECASE):
                detected.append(skill)
                break

    return detected


def analyze_skill_gaps(detected_skills, selected_role):
    required_skills = list(
        ROLE_REQUIREMENTS[selected_role].keys()
    )

    matched_skills = [
        skill for skill in required_skills
        if skill in detected_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in detected_skills
    ]

    total_required = len(required_skills)

    match_percentage = round(
        len(matched_skills) / total_required * 100
    )

    return {
        "role": selected_role,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage,
        "total_required": total_required
    }


# --------------------------------------------------
# PROJECT SCORING
# --------------------------------------------------

def get_project_section(resume_text):
    lines = [
        line.strip()
        for line in resume_text.splitlines()
        if line.strip()
    ]

    project_headings = {
        "projects",
        "academic projects",
        "personal projects",
        "technical projects"
    }

    other_headings = {
        "education",
        "technical skills",
        "skills",
        "experience",
        "work experience",
        "professional experience",
        "internships",
        "certifications",
        "certificates",
        "coursework",
        "career objective",
        "objective",
        "summary",
        "soft skills",
        "achievements",
        "activities",
        "contact"
    }

    start_index = None

    for index, line in enumerate(lines):
        cleaned = line.strip(" :|-").lower()

        if cleaned in project_headings:
            start_index = index + 1
            break

    if start_index is None:
        return ""

    section_lines = []

    for line in lines[start_index:]:
        cleaned = line.strip(" :|-").lower()

        if cleaned in other_headings:
            break

        section_lines.append(line)

    return "\n".join(section_lines)


def calculate_project_score(resume_text):
    project_text = get_project_section(resume_text)
    text = project_text.lower()

    if not text.strip():
        return 0

    score = 5

    project_count = len(
        re.findall(
            r"(?m)^(?![•\-])[^.\n]{3,90}\|",
            project_text
        )
    )

    if project_count >= 2:
        score += 5

    technology_pattern = (
        r"\b(python|java|javascript|sql|mysql|"
        r"pandas|numpy|matplotlib|seaborn|"
        r"power bi|tableau|flask|html|css|"
        r"machine learning|tensorflow|pytorch|"
        r"excel|git|github)\b"
    )

    technologies = re.findall(technology_pattern, text)

    if len(set(technologies)) >= 2:
        score += 5

    description_pattern = (
        r"\b(built|developed|created|designed|"
        r"implemented|analyzed|analysed|"
        r"cleaned|explored|automated|"
        r"managed|tested)\b"
    )

    descriptions = re.findall(description_pattern, text)

    if len(descriptions) >= 2:
        score += 5

    measurable_pattern = (
        r"\b\d+(?:\.\d+)?\s*%"
        r"|\b\d+\s*(?:records|users|customers|"
        r"datasets|entries|reports|dashboards|"
        r"transactions|hours|days|minutes)\b"
        r"|\b(?:increased|reduced|improved|"
        r"decreased|saved)\b.{0,60}"
        r"\bby\s+\d+(?:\.\d+)?\s*%?"
    )

    if re.search(measurable_pattern, text, re.IGNORECASE):
        score += 5

    return min(score, 25)


# --------------------------------------------------
# EXPERIENCE SCORING
# --------------------------------------------------

def get_experience_section(resume_text):
    lines = [
        line.strip()
        for line in resume_text.splitlines()
        if line.strip()
    ]

    heading_pattern = re.compile(
        r"^(work experience|professional experience|"
        r"employment history|internship experience|"
        r"internships|work history)$",
        re.IGNORECASE
    )

    other_headings = {
        "education",
        "technical skills",
        "skills",
        "projects",
        "academic projects",
        "certifications",
        "certificates",
        "coursework",
        "career objective",
        "objective",
        "summary",
        "soft skills",
        "achievements",
        "activities",
        "contact"
    }

    start_index = None

    for index, line in enumerate(lines):
        cleaned = line.strip(" :|-")

        if heading_pattern.fullmatch(cleaned):
            start_index = index + 1
            break

    if start_index is None:
        return ""

    section_lines = []

    for line in lines[start_index:]:
        cleaned = line.strip(" :|-").lower()

        if cleaned in other_headings:
            break

        section_lines.append(line)

    return "\n".join(section_lines)


def calculate_experience_score(resume_text):
    experience_text = get_experience_section(resume_text)
    text = experience_text.lower()

    if not text.strip():
        return 0

    score = 0

    role_pattern = (
        r"\b(intern|internship|employee|analyst|"
        r"developer|engineer|assistant|associate|"
        r"consultant|trainee|technician)\b"
    )

    has_role = bool(re.search(role_pattern, text))

    date_pattern = (
        r"\b(?:19|20)\d{2}\s*[-–to]+\s*"
        r"(?:present|current|(?:19|20)\d{2})\b"
        r"|\b(?:jan|feb|mar|apr|may|jun|jul|aug|"
        r"sep|oct|nov|dec)[a-z]*\s+"
        r"(?:19|20)\d{2}\b"
    )

    has_dates = bool(re.search(date_pattern, text))

    action_pattern = (
        r"\b(managed|analyzed|analysed|developed|"
        r"implemented|maintained|tested|designed|"
        r"assisted|prepared|improved|supported|"
        r"created|automated|coordinated)\b"
    )

    has_actions = bool(re.search(action_pattern, text))

    if has_role:
        score += 4

    if has_dates:
        score += 3

    if has_actions:
        score += 3

    if not has_role or not (has_dates or has_actions):
        return 0

    return min(score, 10)


# --------------------------------------------------
# MARKET SCORE
# --------------------------------------------------

def calculate_market_score(resume_text, detected_skills, selected_role):
    text = resume_text.lower()

    total_required = len(ROLE_REQUIREMENTS[selected_role])

    skill_score = round(
        len(detected_skills) / total_required * 40
    )

    project_score = calculate_project_score(resume_text)

    education_score = 0

    if re.search(
        r"\b(bachelor|b\.tech|b\.e|degree|education)\b",
        text
    ):
        education_score += 10

    if re.search(
        r"\b(coursework|database|machine learning|data structures)\b",
        text
    ):
        education_score += 5

    education_score = min(education_score, 15)

    experience_score = calculate_experience_score(resume_text)

    quality_score = 0

    quality_checks = [
        r"\b(summary|objective)\b",
        r"\bskills\b",
        r"\b(contact|email|phone)\b",
        r"\b(certifications?|certificates?)\b",
        r"\b(achievements?|activities)\b"
    ]

    for pattern in quality_checks:
        if re.search(pattern, text):
            quality_score += 2

    quality_score = min(quality_score, 10)

    total_score = (
        skill_score
        + project_score
        + education_score
        + experience_score
        + quality_score
    )

    if total_score >= 80:
        rating = "Strong"
    elif total_score >= 60:
        rating = "Good"
    elif total_score >= 40:
        rating = "Developing"
    else:
        rating = "Needs Improvement"

    return {
        "total_score": total_score,
        "skill_score": skill_score,
        "project_score": project_score,
        "education_score": education_score,
        "experience_score": experience_score,
        "quality_score": quality_score,
        "rating": rating
    }


# --------------------------------------------------
# HTML RENDERING
# --------------------------------------------------

def render_home(
    message=None,
    extracted_text=None,
    detected_skills=None,
    skill_analysis=None,
    market_score=None,
    selected_role="Data Analyst",
    skill_recommendations=None
):
    return render_template(
        "index.html",
        message=message,
        extracted_text=extracted_text,
        detected_skills=detected_skills,
        skill_analysis=skill_analysis,
        market_score=market_score,
        roles=list(ROLE_REQUIREMENTS.keys()),
        selected_role=selected_role,
        skill_recommendations=skill_recommendations or []
    )


# --------------------------------------------------
# ROUTES
# --------------------------------------------------

@app.route("/")
def home():
    return render_home()


@app.route("/upload", methods=["POST"])
def upload_resume():
    selected_role = request.form.get(
        "target_role", "Data Analyst"
    )

    if selected_role not in ROLE_REQUIREMENTS:
        selected_role = "Data Analyst"

    if "resume" not in request.files:
        return render_home(
            message="Please select a resume file.",
            selected_role=selected_role
        )

    file = request.files["resume"]

    if file.filename == "":
        return render_home(
            message="No file selected.",
            selected_role=selected_role
        )

    if not allowed_file(file.filename):
        return render_home(
            message="Only PDF and DOCX files are supported.",
            selected_role=selected_role
        )

    try:
        file_bytes = file.read()

        if file.filename.lower().endswith(".pdf"):
            extracted_text = extract_pdf_text(file_bytes)
        else:
            extracted_text = extract_docx_text(file_bytes)

        if not extracted_text.strip():
            return render_home(
                message="No readable text found in the resume.",
                selected_role=selected_role
            )

        detected_skills = detect_skills(
            extracted_text,
            selected_role
        )

        skill_analysis = analyze_skill_gaps(
            detected_skills,
            selected_role
        )

        market_score = calculate_market_score(
            extracted_text,
            detected_skills,
            selected_role
        )

        skill_recommendations = generate_skill_recommendations(
            skill_analysis["missing_skills"]
        )

        return render_home(
            message="Resume uploaded and analyzed successfully!",
            extracted_text=extracted_text,
            detected_skills=detected_skills,
            skill_analysis=skill_analysis,
            market_score=market_score,
            selected_role=selected_role,
            skill_recommendations=skill_recommendations
        )

    except Exception:
        app.logger.exception("Resume processing failed")

        return render_home(
            message="Could not process this file. Please try another PDF or DOCX.",
            selected_role=selected_role
        )


@app.errorhandler(413)
def file_too_large(error):
    return "File is too large. Maximum size is 4 MB.", 413


if __name__ == "__main__":
    app.run(debug=True)
