from flask import Flask, render_template, request
import requests

app = Flask(__name__)

ROLE_SKILLS = ["python", "machine learning", "tensorflow", "pandas", "numpy", "aws"]

def get_repos(username):
    try:
        url = f"https://api.github.com/users/{username}/repos"
        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            return None
        
        return response.json()
    except:
        return None


def extract_skills(repos):
    skills = set()

    for repo in repos:
        language = repo.get("language")
        description = repo.get("description")

        if language:
            skills.add(language.lower())

        if description:
            desc = description.lower()
            for skill in ROLE_SKILLS:
                if skill in desc:
                    skills.add(skill)

    return skills


def calculate_score(user_skills):
    weights = {
        "python": 2,
        "machine learning": 3,
        "tensorflow": 2,
        "pandas": 2,
        "numpy": 2,
        "aws": 3
    }

    score = 0
    max_score = sum(weights.values())
    matched = []

    for skill in user_skills:
        if skill in weights:
            score += weights[skill]
            matched.append(skill)

    final_score = (score / max_score) * 100 if max_score > 0 else 0

    return round(final_score, 2), matched


@app.route("/", methods=["GET", "POST"])
def home():
    score = None
    matched = []
    skills = []
    username = ""
    repo_count = 0
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()

        if not username:
            error = "Please enter a username"
        else:
            repos = get_repos(username)

            if repos is None:
                error = "Invalid username or API error"
            elif len(repos) == 0:
                error = "No repositories found"
            else:
                repo_count = len(repos)
                skills = extract_skills(repos)
                score, matched = calculate_score(skills)

    return render_template(
        "index.html",
        score=score,
        matched=matched,
        skills=skills,
        username=username,
        repo_count=repo_count,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)