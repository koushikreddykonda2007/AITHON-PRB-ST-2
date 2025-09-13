from flask import Flask, render_template, request, redirect, url_for, flash
import os
import sqlite3
from PyPDF2 import PdfReader
import random

app = Flask(__name__)
app.secret_key = 'secret_key'
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Database setup
def init_db():
    conn = sqlite3.connect('learning.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS assessments (id INTEGER PRIMARY KEY, user_id INTEGER, topic TEXT, score INTEGER)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        file = request.files['file']
        if file and file.filename.endswith(('.pdf', '.txt')):
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)
            text = extract_text(filepath)
            # Store text or process
            flash('File uploaded and processed successfully!')
            return redirect(url_for('assessment', topic=file.filename))
        else:
            flash('Invalid file type. Please upload PDF or TXT.')
    return render_template('upload.html')

def extract_text(filepath):
    if filepath.endswith('.pdf'):
        reader = PdfReader(filepath)
        text = ''
        for page in reader.pages:
            text += page.extract_text()
        return text
    elif filepath.endswith('.txt'):
        with open(filepath, 'r') as f:
            return f.read()
    return ''

@app.route('/assessment/<topic>')
def assessment(topic):
    # Simple assessment generation
    questions = generate_questions(topic)
    return render_template('assessment.html', questions=questions, topic=topic)

def generate_questions(topic):
    # Dummy questions based on topic
    questions = [
        {'question': f'What is the main topic in {topic}?', 'options': ['A', 'B', 'C', 'D'], 'answer': 'A'},
        {'question': f'Describe a key point from {topic}.', 'options': ['Option1', 'Option2', 'Option3', 'Option4'], 'answer': 'B'}
    ]
    return questions

@app.route('/submit_assessment', methods=['POST'])
def submit_assessment():
    score = 0
    total = len(request.form) // 2  # Assuming question and answer pairs
    for key, value in request.form.items():
        if key.startswith('answer_'):
            qid = key.split('_')[1]
            correct = request.form.get(f'correct_{qid}')
            if value == correct:
                score += 1
    # Save to db
    conn = sqlite3.connect('learning.db')
    c = conn.cursor()
    c.execute("INSERT INTO assessments (user_id, topic, score) VALUES (1, 'topic', ?)", (score,))
    conn.commit()
    conn.close()
    flash(f'Assessment submitted! Score: {score}/{total}')
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('learning.db')
    c = conn.cursor()
    c.execute("SELECT topic, score FROM assessments")
    data = c.fetchall()
    conn.close()
    # Simple analytics
    topics = [row[0] for row in data]
    scores = [row[1] for row in data]
    recommendations = get_recommendations(scores)
    return render_template('dashboard.html', topics=topics, scores=scores, recommendations=recommendations)

def get_recommendations(scores):
    avg = sum(scores) / len(scores) if scores else 0
    if avg < 1:
        return "Focus on basic concepts."
    else:
        return "Advance to next topics."

if __name__ == '__main__':
    app.run(debug=True)
