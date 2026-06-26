# AI Interview Coach - Web Platform

A premium, commercial-grade, AI-powered mock interview simulator and career development coach. The application uses Flask on the backend and custom Glassmorphic HTML/CSS/JS styling on the frontend, featuring Google Gemini AI integrations, the Microsoft Monaco Editor, real-time audio Web Speech recognition, Chart.js analytics, and ReportLab PDF document compilation.

---

## Key Features

1. **Dashboard & Analytics**: Complete skill breakdowns (Technical, HR, Communication, Confidence, Problem Solving, Professionalism) plotted using Chart.js lines, bars, and radar metrics.
2. **Resume ATS Auditor**: Ingests PDF/DOCX files, parses textual data, audits skills mismatch against recommended roles, and outputs a compatibility score.
3. **Mock Interview Chatbot**: Simulation engine that generates dynamic, single-question interview streams, evaluates candidate answers in the background, and dynamically tunes question complexities.
4. **Interactive Coding Round**: Integrated Monaco Editor (VS Code core engine) with local sandboxed compilation testing (strict timeouts) and Gemini staff-level complexity (Big-O) code reviews.
5. **Interview Question Generators**:
   - **HR Prep**: Classic behavioral drills with STAR answer structures.
   - **Technical Quiz**: Dynamic MCQ, Scenario, and conceptual coding tests.
6. **AI Assistant**: Conversational general assistant answering OOP, DSA, and resume writing topics.
7. **Admin Portal**: Account directories, database question managers, and user data exporters.

---

## Tech Stack
- **Backend**: Python 3, Flask, SQLAlchemy, NumPy
- **AI Service**: Google AI Studio Gemini API (gemini-1.5-flash)
- **Database**: SQLite (Development) / PostgreSQL compatible
- **Document Extractors**: pdfplumber, python-docx
- **Report Compiler**: ReportLab (PDF Generator)
- **Frontend Grid**: Bootstrap 5
- **Style Customization**: Vanilla CSS (Glassmorphism design, Light/Dark Modes)
- **Visual Charts**: Chart.js
- **Code Editor**: Microsoft Monaco Editor

---

## Installation & Launch Guide

### 1. Prerequisite
Ensure you have Python 3 installed on your system.

### 2. Set Up Virtual Environment & Dependencies
Clone or copy the workspace directory and execute:
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate   # On Windows

# Install required packages
pip install -r requirements.txt
```

### 3. Environment Variables Setup
Create a `.env` file in the root workspace directory or export the variable directly in your terminal:
```bash
export GEMINI_API_KEY="your-google-ai-studio-api-key"
export SECRET_KEY="your-custom-session-secret"
```
*(Alternatively, you can also paste your Gemini API key in the web application's **Settings** panel after logging in).*

### 4. Database Setup & Launch
Launch the application:
```bash
python run.py
```
*Note: If the SQLite database is not detected, the launcher will automatically build all schemas and seed coding challenges and default user records.*

---

## Default Seeded Accounts

For quick manual testing, the following accounts are pre-registered in the database:

### 1. Candidate Account
- **Email**: `candidate@coach.ai`
- **Password**: `password`
- **Use Case**: Testing resume uploads, taking mock interviews, answering coding problems, taking quizzes.

### 2. Administrator Account
- **Email**: `admin@coach.ai`
- **Password**: `adminpass`
- **Use Case**: Management of coding challenge banks, viewing registry statistics, and exporting data.
