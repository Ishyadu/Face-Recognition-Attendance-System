# CURR 
from flask import Flask, render_template, request, redirect, send_file, session, url_for
from face_engine import load_known_faces, run_recognition

import pandas as pd
from datetime import datetime
from pathlib import Path
SUMMARY_CSV_FILE = Path("static/summary.csv") 


app = Flask(__name__)
app.secret_key = 'secret_key_here'

FACES_DIR = Path('known_faces')
ENCODINGS_FILE = Path('encodings.pkl')
CSV_FILE = Path('attendance.csv')
UPLOAD_FOLDER = Path('static/uploads')
VIDEO_SOURCE = 0  # Use the IP shown on your phone
# VIDEO_SOURCE = 'http://192.168.1.21:8080/video'

FACES_DIR.mkdir(exist_ok=True)
UPLOAD_FOLDER.mkdir(exist_ok=True)

TEACHER_CREDENTIALS = {
    'samiksha@gmail.com': {'password': 'admin', 'name': 'Samiksha Shukla'},
    'kunal@gmail.com': {'password': 'admin1', 'name': 'Kunal kumar'},
    'himanshu@gmail.com': {'password': 'admin2', 'name': 'Himanshu Mokashe'},
    'priyanka@gmail.com': {'password': 'admin3', 'name': 'Priyanka Sahu'}
}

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

SUMMARY_CSV_FILE = Path("static/summary.csv")  # add at top if not already

@app.route('/student')
def student_view():
    data = []
    summary = []
    subject_max_counts = {}

    if CSV_FILE.exists():
        df = pd.read_csv(CSV_FILE)
        df['Date'] = pd.to_datetime(df['Date'])
        data = df.values.tolist()

        # Group the data by Name, Roll No, and Subject, and count attendance
        summary_df = df.groupby(['Name', 'Roll No', 'Subject']).size().unstack(fill_value=0)

        # Calculate max attendance count for each subject
        subject_max_counts = summary_df.max().to_dict()

        for subject in subject_max_counts:
            max_count = subject_max_counts[subject]
            if max_count > 0:
                # Add percentage column for each subject
                summary_df[subject + ' %'] = (summary_df[subject] / max_count * 100).round(1)

        # Calculate total attendance and max total (sum of max counts per student)
        summary_df['Total'] = summary_df[[subj for subj in subject_max_counts]].sum(axis=1)
        summary_df['Max Total'] = sum(subject_max_counts.values())  # Total number of classes available
        summary_df['Total %'] = (summary_df['Total'] / summary_df['Max Total'] * 100).round(1)  # Total percentage

        summary_df = summary_df.reset_index()

        # Save to CSV for download
        summary_df.to_csv(SUMMARY_CSV_FILE, index=False)

        summary = summary_df.to_dict(orient='records')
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
    encodings, names, roll_nos = load_known_faces(FACES_DIR, ENCODINGS_FILE)
    run_recognition(VIDEO_SOURCE, encodings, names, roll_nos, mark_attendance)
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

