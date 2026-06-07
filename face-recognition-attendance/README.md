# Advanced Face Recognition Attendance System

A modern, high-performance web application for biometric attendance tracking using `@vladmandic/face-api`.

## Features
- **Real-time Face Detection**: High-accuracy face tracking using browser-based AI.
- **Biometric Enrollment**: Register users with face capture and metadata.
- **Automatic Logging**: Marks attendance only once per day per user.
- **Data Export**: Export attendance logs as CSV.
- **Privacy First**: All data and processing stay on your device (no cloud/backend needed).

## Setup Instructions

1. **Install Node.js**: Download and install from [nodejs.org](https://nodejs.org/).
2. **Open Terminal**: Navigate to this project directory:
   ```bash
   cd face-recognition-attendance
   ```
3. **Install Dependencies**:
   ```bash
   npm install
   ```
4. **Run the App**:
   ```bash
   npm run dev
   ```
5. **Open Browser**: Go to `http://localhost:5173`.

## Usage
1. Go to the **Register** page to enroll your face.
2. Go to the **Mark Attendance** page to verify your face and log your presence.
3. View and export logs from the **Records** page.

---
Built with React 19, Tailwind CSS 4, and Framer Motion.
