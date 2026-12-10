# AI Face Recognition Attendance System

An AI-powered attendance management system that uses facial recognition to identify students and record their attendance automatically. Built using Python, Flask, OpenCV, MediaPipe, InsightFace, and SQLite.

## Overview

The AI Face Recognition Attendance System is designed to simplify attendance management in educational institutions. It provides separate portals for administrators and students, allowing administrators to manage student information and attendance while students can securely access their own attendance records.

The system uses facial detection and face embeddings to recognize registered students and record attendance.

## Features

### Admin Portal
- Secure administrator login.
- Dashboard with attendance analytics.
- Add, edit, search, and delete student records.
- Capture student faces using a webcam.
- Upload and manage student face images.
- View individual student profiles and face galleries.
- Run face recognition for attendance recording.
- View attendance records.
- Export attendance records to Excel.

### Student Portal
- Student self-registration using an existing student ID and registered college email.
- Student login using student ID and password.
- Personal student dashboard.
- View personal profile information.
- View attendance history.
- Monthly attendance trend chart.
- Change account password.

### Face Recognition
- Face detection using MediaPipe.
- Face image processing using OpenCV.
- Face embedding extraction using InsightFace.
- Facial embedding comparison for student identification.
- Automatic attendance recording for recognized students.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| OpenCV | Image processing |
| MediaPipe | Face detection |
| InsightFace | Face recognition and embeddings |
| NumPy | Numerical operations |
| SQLite | Database management |
| Bootstrap | Frontend styling |
| HTML, CSS, JavaScript | User interface |
| Chart.js | Attendance analytics |
| OpenPyXL | Excel export |

## Project Structure

```text
AI-Face-Recognition-Attendance-System/
│
├── attendance/
├── database/
├── dataset/
├── encodings/
├── models/
├── static/
├── templates/
│
├── app.py
├── attendance.py
├── database.py
├── face_utils.py
├── facecapture.py
├── facerecognizer.py
├── upload_faces.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/varun136-spec/AI-face-attendance-system.git
```

### 2. Navigate to the project folder

```bash
cd AI-face-attendance-system
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

Make sure the required InsightFace model files and runtime dependencies are available for your environment.

### 5. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## Application Workflow

1. The administrator logs in to the admin portal.
2. The administrator registers student details.
3. Student face images are captured or uploaded.
4. The face recognition system processes the images.
5. During attendance recording, the system detects and recognizes registered faces.
6. Attendance records are stored in the SQLite database.
7. Administrators can view and export attendance records.
8. Students can log in to view their individual attendance history.

## Future Improvements

- Email OTP verification for student registration.
- Enhanced face recognition accuracy under different lighting conditions.
- Attendance percentage calculation using scheduled class sessions.
- Additional security and access-control improvements.

## Author

**Varun S**

GitHub: [@varun136-spec](https://github.com/varun136-spec)

LinkedIn: [Varun S](https://www.linkedin.com/in/varun-s-11b5413b5/)

---

If you find this project useful, feel free to explore the repository and share your feedback!

**Note:** This project is developed for educational and demonstration purposes. Use appropriate privacy and consent practices when collecting or processing facial images.

## Application Screenshots

### Screenshot 1 – Login
![Screenshot 1](<screenshots/Screenshot 2026-12-10 212741.png>)

### Screenshot 2 – Dashboard
![Screenshot 2](<screenshots/Screenshot 2026-12-10 212847.png>)

### Screenshot 3 – Registration
![Screenshot 3](<screenshots/Screenshot 2026-12-10 213100.png>)

### Screenshot 4 – Student Login
![Screenshot 4](<screenshots/Screenshot 2026-12-10 213151 copy.png>)
