# iAttend – Intelligent Attendance Management System

A real-time, face recognition-based attendance management system designed to automate classroom attendance using computer vision, machine learning, and web technologies.

## Overview

iAttend is a smart attendance management system developed using Python and Flask. It uses facial recognition to identify students through a live camera feed and automatically records their attendance.

The system provides separate interfaces for teachers and students. Teachers can authenticate themselves, select a subject, initiate attendance sessions, and manage student registrations. Students can access attendance summaries and view their subject-wise attendance records.

The primary objective is to reduce manual effort, minimize proxy attendance, and make attendance management more efficient and transparent.

## Features

- **Real-Time Face Recognition:** Detects and recognizes multiple student faces using a live camera feed.
- **Teacher Authentication:** Provides authenticated access to attendance management functionality.
- **Subject Selection:** Allows teachers to select the subject before starting an attendance session.
- **Automatic Attendance:** Records student attendance after successful face recognition.
- **Duplicate Prevention:** Prevents the same student from being marked multiple times during a session.
- **Student Registration:** Supports registering students using their facial images and roll numbers.
- **Attendance Management:** Maintains attendance records with student details, date, time, subject, and teacher information.
- **Student Dashboard:** Displays subject-wise attendance summaries and percentages.
- **Attendance Reports:** Supports attendance record retrieval and CSV-based reporting.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, Jinja2 |
| Face Recognition | face_recognition, Dlib |
| Computer Vision | OpenCV |
| Data Processing | NumPy, Pandas |
| Data Storage | Local CSV / database files |
| Model Storage | Pickle |

## System Architecture

The system follows a client-server architecture consisting of three main layers:

1. **Presentation Layer:** Teacher and student interfaces developed using HTML and CSS.
2. **Application Layer:** Flask backend handling authentication, face recognition, attendance operations, and session management.
3. **Data Layer:** Local storage for facial encodings and attendance records.

## System Architecture Diagram

The following diagram illustrates the overall architecture and workflow of the iAttend system.

```mermaid
flowchart TD
    A[Teacher / Student] --> B[Flask Web Application]

    B --> C{User Interface}

    C --> D[Teacher Dashboard]
    C --> E[Student Dashboard]

    D --> F[Teacher Authentication]
    F --> G[Student Registration]
    F --> H[Subject Selection]

    G --> I[Student Face Images]
    I --> J[Face Encoding]
    J --> K[Stored Facial Encodings]

    H --> L[Start Attendance Session]
    L --> M[Live Camera Feed]
    M --> N[OpenCV Frame Processing]
    N --> O[Face Detection and Recognition]

    K --> O

    O --> P[Euclidean Distance Matching]
    P --> Q{Face Recognized?}

    Q -->|Yes| R[Duplicate Check]
    Q -->|No| S[Continue Detection]

    R --> T[Mark Attendance]
    T --> U[Attendance Records]
    U --> V[CSV / Local Storage]

    V --> W[Pandas Data Processing]
    W --> E
    W --> X[Subject-wise Attendance Summary]
    W --> Y[Attendance Analytics]
```

### Architecture Components

| Component | Responsibility |
|---|---|
| Flask | Backend and application routing |
| OpenCV | Live camera and frame processing |
| face_recognition / Dlib | Face detection and encoding |
| Euclidean Distance | Facial identity matching |
| Pickle | Facial encoding persistence |
| Pandas | Attendance analysis |
| CSV | Attendance record storage |
| HTML / CSS | Web interface |

**Recognition threshold:** 0.5

**Note:** Facial liveness detection was explored but was not integrated into the final implementation.

## How It Works

1. Teachers register students by uploading their facial images.
2. The system detects faces and generates 128-dimensional facial embeddings.
3. Facial encodings are stored for future identification.
4. Teachers log in and select the subject for the attendance session.
5. A live camera feed captures student faces using OpenCV.
6. Facial embeddings from the live feed are compared with previously stored encodings using Euclidean distance.
7. A distance threshold of 0.5 is used for identity matching.
8. Successfully recognized students are marked present.
9. Duplicate attendance entries within the same session are prevented.
10. Attendance information is stored for subsequent reporting and dashboard visualization.

## Installation and Setup

### Prerequisites

- Python 3.10 (used during project evaluation)
- Webcam or compatible IP camera
- Git
- Windows or Linux operating system

### 1. Clone the repository

```bash
git clone https://github.com/Ishyadu/Face-Recognition-Attendance-System.git
```

### 2. Navigate to the project directory

```bash
cd Face-Recognition-Attendance-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

Note: Dlib and face_recognition may require additional system dependencies depending on your operating system.

### 5. Configure student data

Register students through the application and provide the required facial images.

The system uses facial encodings for subsequent recognition.

### 6. Run the application

```bash
python app.py
```

Open the local Flask address displayed in the terminal in your web browser.

## Application Screenshots

### Landing Page
![iAttend Landing Page](screenshots/landing_page.png)

### Teacher Login
![Teacher Login](screenshots/teacher_login.png)

### Teacher Dashboard
![Teacher Dashboard](screenshots/teacher_dashboard.png)

### Real-Time Face Recognition
![Face Recognition](screenshots/face_recognition.png)

### Attendance Records
![Attendance Records](screenshots/attendance_record.png)

### Student Attendance Dashboard
![Student Dashboard](screenshots/student_dashboard.png)

### Student Attendance Report
![Student Attendance Report](screenshots/studentpageview2.png)

## Performance Evaluation

According to the project's Phase II experimental report, the system achieved the following results:

| Evaluation Metric | Reported Result |
|---|---:|
| Average Recognition Accuracy | 95.2% |
| Accuracy in Bright Indoor Lighting | 98.6% |
| Accuracy in Dim Indoor Lighting | 92.3% |
| Accuracy in Outdoor Natural Lighting | 89.1% |
| Average Time for 30 Students | Approximately 50 seconds |
| Average System Usability Score | 84.5/100 |

These are results reported from the project's experimental evaluation and may vary depending on lighting, camera positioning, hardware, and dataset quality.

## Limitations

- Recognition accuracy can decrease under poor lighting and unusual camera angles.
- Facial recognition may be affected by partial face visibility and occlusion.
- Facial liveness detection and anti-spoofing were explored during development but were not successfully integrated into the final working implementation.
- The current system is primarily designed for local deployment.
- Large-scale concurrent attendance sessions require further optimization.

## Future Improvements

- Integration of facial liveness detection and anti-spoofing.
- Cloud-based deployment and centralized attendance management.
- Mobile application support.
- Integration with institutional management systems.
- Improved recognition performance under challenging lighting conditions.
- Advanced analytics and attendance notifications.

## Project Information

**Project Name:** iAttend – Intelligent Attendance Management System

**Project Type:** Academic Project – Phase II

**Degree:** Bachelor of Technology in Information Technology

**Institution:** Government Engineering College, Bilaspur

**Academic Session:** 2024–2025

**Project Supervisor:** Prof. Samiksha Shukla

### Contributors

- Shubham Sahu
- Kunal Sahu
- Shreya Bakhshi
- Ishwar Yadu

---

**Note:** This project was developed for academic and educational purposes. Biometric data is sensitive and should be collected, stored, and processed only with appropriate authorization and consent.