from flask import Flask, render_template, request
import re, string

app = Flask(__name__)

COMMON = {"password", "password123", "123456", "123456789", "qwerty",
          "admin", "letmein", "welcome", "iloveyou", "abc123"}

def analyze(password):
    if not password:
        return {"error": "Please enter a sample password."}
    checks = {
        "At least 12 characters": len(password) >= 12,
        "Uppercase letter": bool(re.search(r"[A-Z]", password)),
        "Lowercase letter": bool(re.search(r"[a-z]", password)),
        "Number": bool(re.search(r"\\d", password)),
        "Special character": any(c in string.punctuation for c in password)
    }
    score = sum(checks.values())
    tips = []
    if len(password) < 12: tips.append("Use at least 12 characters or a memorable passphrase.")
    if not checks["Uppercase letter"]: tips.append("Add an uppercase letter.")
    if not checks["Lowercase letter"]: tips.append("Add a lowercase letter.")
    if not checks["Number"]: tips.append("Consider adding a number.")
    if not checks["Special character"]: tips.append("Consider adding a special character.")
    if password.lower() in COMMON:
        score = min(score, 1)
        tips.append("Avoid common passwords and predictable sequences.")
    if re.search(r"(.)\\1{2,}", password):
        tips.append("Avoid repeating the same character many times.")
    if not tips:
        tips.append("Good work. Use a unique password for every account and enable MFA.")
    if len(password) < 8 or score <= 2:
        label, level = "Weak", "weak"
    elif len(password) >= 12 and score >= 4 and password.lower() not in COMMON:
        label, level = "Strong", "strong"
    else:
        label, level = "Moderate", "moderate"
    return {"label": label, "level": level, "score": score, "checks": checks, "tips": tips}

@app.route("/", methods=["GET", "POST"])
def index():
    result = analyze(request.form.get("password", "")) if request.method == "POST" else None
    return render_template("index.html", result=result)

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    app.run(debug=True)
