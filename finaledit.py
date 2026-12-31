from flask import Flask, render_template, request, redirect, send_file, session, url_for
import os
import cv2
import pandas as pd
import numpy as np
from datetime import datetime
import pickle
from pathlib import Path
from insightface.app import FaceAnalysis

SUMMARY_CSV_FILE = Path("static/summary.csv")

app = Flask(__name__)
app.secret_key = 'secret_key_here'

FACES_DIR = Path('known_faces')
CSV_FILE = Path('attendance.csv')
UPLOAD_FOLDER = Path('static/uploads')
VIDEO_SOURCE = 0

FACES_DIR.mkdir(exist_ok=True)
UPLOAD_FOLDER.mkdir(exist_ok=True)

TEACHER_CREDENTIALS = {
    'samiksha@gmail.com': {'password': 'admin', 'name': 'Samiksha Shukla'},
    'kunal@gmail.com': {'password': 'admin1', 'name': 'Kunal kumar'},
    'himanshu@gmail.com': {'password': 'admin2', 'name': 'Himanshu Mokashe'},
    'priyanka@gmail.com': {'password': 'admin3', 'name': 'Priyanka Sahu'}
}

face_analyzer = FaceAnalysis(name='buffalo_l')
face_analyzer.prepare(ctx_id=0)  # Use GPU (0) or CPU (-1)


def get_face_embedding(image):
    faces = face_analyzer.get(image)
    if faces:
        return faces[0].embedding
    return None


def compare_embeddings(embedding1, embedding2, threshold=0.45):
    return np.linalg.norm(embedding1 - embedding2) < threshold


def load_student_embeddings():
    known_embeddings = []
    for student_folder in FACES_DIR.iterdir():
        if student_folder.is_dir():
            try:
                name, roll_no = student_folder.name.rsplit("_", 1)
            except ValueError:
                continue
            for img_path in student_folder.glob("*"):
                img = cv2.imread(str(img_path))
                emb = get_face_embedding(img)
                if emb is not None:
                    known_embeddings.append((name, roll_no, emb))
                    break
    return known_embeddings


def mark_attendance(name, roll_no):
    now = datetime.now()
    subject = session.get('subject', 'Unknown')
    teacher_name = session.get('teacher_name', 'Unknown')
    new_record = pd.DataFrame({
        'Name': [name],
        'Roll No': [roll_no],
        'Time': [now.strftime('%H:%M:%S')],
        'Date': [now.strftime('%Y-%m-%d')],
        'Subject': [subject],
        'Teacher': [teacher_name]
    })
    new_record.to_csv(CSV_FILE, mode='a', header=not CSV_FILE.exists(), index=False)


@app.route('/')
def landing():
    return render_template('landing.html')


@app.route('/login', methods=['POST'])
def login():
    role = request.form.get('role')
    if role == 'teacher':
        return redirect(url_for('teacher_login'))
    elif role == 'student':
        return redirect(url_for('student_view'))
    return redirect('/')


@app.route('/teacher_login', methods=['GET', 'POST'])
def teacher_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        teacher = TEACHER_CREDENTIALS.get(username)
        if teacher and teacher['password'] == password:
            session['teacher'] = True
            session['teacher_name'] = teacher['name']
            return redirect(url_for('select_subject'))
        else:
            return 'Invalid credentials', 401
    return render_template('teacher_login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('landing'))


@app.route('/select_subject', methods=['GET', 'POST'])
def select_subject():
    if request.method == 'POST':
        subject = request.form.get('subject')
        if subject:
            session['subject'] = subject
            return redirect(url_for('start_recognition'))
    return render_template('select_subject.html')


@app.route('/student')
def student_view():
    data = []
    summary = []
    subject_max_counts = {}
    top_5_students = []

    if CSV_FILE.exists():
        df = pd.read_csv(CSV_FILE)
        df['Date'] = pd.to_datetime(df['Date'])
        data = df.values.tolist()

        summary_df = df.groupby(['Name', 'Roll No', 'Subject']).size().unstack(fill_value=0)
        subject_max_counts = summary_df.max().to_dict()

        for subject in subject_max_counts:
            max_count = subject_max_counts[subject]
            if max_count > 0:
                summary_df[subject + ' %'] = (summary_df[subject] / max_count * 100).round(1)

        summary_df['Total'] = summary_df[[subj for subj in subject_max_counts]].sum(axis=1)
        summary_df['Max Total'] = sum(subject_max_counts.values())
        summary_df['Total %'] = (summary_df['Total'] / summary_df['Max Total'] * 100).round(1)

        summary_df = summary_df.reset_index()
        summary_df.to_csv(SUMMARY_CSV_FILE, index=False)

        sorted_summary = summary_df.sort_values(by='Total', ascending=False)
        top_5_students = sorted_summary.head(5).to_dict(orient='records')
        summary = sorted_summary.to_dict(orient='records')

    return render_template(
        'student.html',
        records=data,
        summary=summary,
        subject_max_counts=subject_max_counts,
        top_5_students=top_5_students
    )


@app.route('/index')
def index():
    if not session.get('teacher'):
        return redirect(url_for('teacher_login'))

    data = []
    if CSV_FILE.exists():
        df = pd.read_csv(CSV_FILE)
        df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
        data = df.values.tolist()
    return render_template('index.html', data=data, teacher=session.get('teacher_name'))


@app.route('/start')
def start_recognition():
    known_faces = load_student_embeddings()

    cap = cv2.VideoCapture(VIDEO_SOURCE)
    attendance = set()

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            faces = face_analyzer.get(frame)
            for face in faces:
                emb = face.embedding
                for name, roll_no, known_emb in known_faces:
                    if compare_embeddings(emb, known_emb):
                        if roll_no not in attendance:
                            mark_attendance(name, roll_no)
                            attendance.add(roll_no)

                        box = list(map(int, face.bbox))
                        cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
                        cv2.putText(frame, f"{name} | {roll_no}", (box[0], box[1] - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                        break

            cv2.imshow("Face Recognition - Press 'q' to quit", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

    return redirect(url_for('index'))


@app.route('/upload', methods=['POST'])
def upload():
    name = request.form['name'].strip()
    roll_no = request.form['roll'].strip()
    files = request.files.getlist('photos')

    if not name or not roll_no:
        return "Name and Roll No are required", 400

    folder_path = FACES_DIR / f"{name}_{roll_no}"
    folder_path.mkdir(exist_ok=True)

    for file in files:
        if file.filename:
            file.save(str(folder_path / file.filename))

    return redirect(url_for('index'))


@app.route('/download')
def download():
    if not CSV_FILE.exists():
        return "No attendance records found", 404

    return send_file(
        str(CSV_FILE),
        as_attachment=True,
        download_name='attendance.csv',
        mimetype='text/csv'
    )


@app.route('/download_summary')
def download_summary():
    if not SUMMARY_CSV_FILE.exists():
        return "Summary CSV not available", 404

    return send_file(
        str(SUMMARY_CSV_FILE),
        as_attachment=True,
        download_name='summary_attendance.csv',
        mimetype='text/csv'
    )


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
