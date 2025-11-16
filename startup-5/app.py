from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import google.generativeai as genai
import os

# -------------------- CONFIG --------------------
app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # Change this to a secure key, e.g., os.urandom(24)

# ✅ Set your Gemini API key here
genai.configure(api_key="AIzaSyDss27hjusAdW8xYS6jf_O8QBpQD_uQ83c")

# -------------------- DATABASE --------------------
def init_db():
    conn = sqlite3.connect("skillmirror.db")
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE,
                        password TEXT
                    )''')
    conn.commit()
    conn.close()

init_db()

# -------------------- ROUTES --------------------

# Home page
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/team')
def team():
    return render_template('team.html')


# -------------------- SIGNUP --------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("skillmirror.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            return "<h3 style='color:red;text-align:center;'>Username already exists!</h3>"

        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))

    return render_template('signup.html')


# -------------------- LOGIN --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("skillmirror.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return "<h3 style='color:red;text-align:center;'>Invalid credentials!</h3>"

    return render_template('login.html')


# -------------------- DASHBOARD --------------------
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['username'])


# -------------------- CAREER SUMMARY FORM --------------------
@app.route('/summary_form', methods=['GET'])
def summary_form():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('summary_form.html', username=session['username'])


# -------------------- AI ASK ENDPOINT --------------------
@app.route('/ask', methods=['POST'])
def ask():
    if 'username' not in session:
        return jsonify({'answer': 'Please login first!'})

    question = request.get_json().get('question', '')

    try:
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(
            f"User Question: {question}\nProvide a clear, practical answer suitable for a student seeking learning or career advice."
        )
        answer = response.text
    except Exception as e:
        answer = f"Error: {str(e)}"

    return jsonify({'answer': answer})


# -------------------- GENERATE CAREER SUMMARY --------------------
@app.route('/generate_summary', methods=['POST'])
def generate_summary():
    if 'username' not in session:
        return jsonify({"error": "Please login first!"}), 401

    try:
        data = request.get_json(force=True)
        name = data.get('name')
        answers = data.get('answers')

        if not name or not answers:
            return jsonify({"error": "Incomplete data"}), 400

        prompt = f"""
        You are a professional AI career advisor.
        Generate a structured, well-written career summary for a student named {name}.

        Personality answers:
        {answers}

        Include:
        1. Personality Overview
        2. Recommended Career Fields
        3. Key Strengths
        4. Skill Fit Chart (Markdown table)
        """

        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(prompt)
        summary = response.text

        return jsonify({'summary': summary})
    except Exception as e:
        return jsonify({"error": f"Error: {e}"}), 500


# -------------------- AI CAREER PATH PREDICTOR --------------------
@app.route('/predict_career', methods=['POST'])
def predict_career():
    try:
        data = request.get_json()
        degree = data.get('degree')
        interests = data.get('interests')
        subjects = data.get('subjects')
        skills = data.get('skills')

        if not all([degree, interests, subjects, skills]):
            return jsonify({"error": "Missing fields"}), 400

        # ✅ Example AI logic (you can replace this later with Gemini)
        response = f"""Based on your background in {degree}, interests in {interests}, and skills in {skills},
you might explore:
1. Data Analyst
2. Business Intelligence Engineer
3. Machine Learning Specialist
Each of these fields has strong growth potential and aligns well with your interests in {subjects}."""

        return jsonify({"predictions": response})

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": str(e)}), 500


# -------------------- LOGOUT --------------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))


# -------------------- TERMS PAGE --------------------
@app.route('/terms')
def terms():
    return render_template('terms.html')


# -------------------- RUN APP --------------------
if __name__ == "__main__":
    app.run(debug=True)
