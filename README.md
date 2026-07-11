# Sherlock – Real-Time Candidate Identification System

> AI-powered system for identifying the actual candidate in an online interview using multiple weak signals, explainable confidence scoring, and continuous confidence updates.

---

## Overview

During an online interview, multiple participants may join the meeting (candidate, interviewer, recruiter, observer, etc.). The objective of this project is to continuously identify which participant is the actual candidate by combining multiple independent signals instead of relying on a single rule.

The system follows an event-driven architecture where confidence is updated as more interview data becomes available.

---

## Features

- Multi-signal candidate identification
- Continuous confidence updates
- Explainable AI decisions
- Resume-to-transcript semantic matching using Groq LLM
- Multiple interview scenarios
- Event replay simulation
- Interactive React dashboard
- Participant ranking
- Graceful ambiguity handling

---

## System Architecture

```
                    Mock Interview Data
                             │
                             ▼
                  Event Simulation Engine
                             │
                             ▼
                    Signal Processing Layer
                             │
                             ▼
                  Weighted Scoring Engine
                             │
                             ▼
                  Confidence Calculator
                             │
                             ▼
                  Explainability Generator
                             │
                             ▼
                      FastAPI REST API
                             │
                             ▼
                    React Dashboard
```

---

## Tech Stack

### Frontend

- React
- Vite
- Tailwind CSS
- Recharts

### Backend

- FastAPI
- Python

### AI

- Groq API
- Llama 3.3 70B

### Other Libraries

- RapidFuzz
- python-dotenv
- Uvicorn

---

# Signal Design

The system identifies the candidate using multiple independent signals.

| Signal | Description | Weight |
|---------|-------------|--------|
| Display Name Match | Fuzzy matching between participant name and candidate name | 20 |
| Email Match | Compares participant email with invited candidate email | 20 |
| Resume Match | Compares participant transcript with candidate resume using an LLM | 20 |
| Speaking Behaviour | Uses speaking duration and activity | 15 |
| Join Time | Measures proximity to scheduled interview start | 5 |
| Screen Sharing | Detects screen sharing behaviour | 5 |

Each signal independently produces:

- Score
- Maximum score
- Explanation

The final confidence score is calculated by combining all signal contributions.

---

# Continuous Confidence Updates

Unlike a traditional one-time prediction, the system continuously updates confidence throughout the interview.

Example:

| Time | Confidence |
|------|------------|
| 00:00 | 42% |
| 01:20 | 58% |
| 03:15 | 76% |
| 05:40 | 91% |

Every new meeting event triggers a confidence recalculation.

---

# Explainability

Every prediction includes reasoning.

Example:

```
Display Name      18 / 20
Email Match       20 / 20
Resume Match      19 / 20
Speaking          14 / 15
Join Time          5 / 5
Screen Share       5 / 5
```

The application explains why each signal contributed to the final confidence score.

---

# Project Structure

```
Sherlock/
│
├── backend/
│   ├── app.py
│   ├── scorer.py
│   ├── services/
│   ├── signals/
│   ├── mock_data/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── README.md
└── architecture.png
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/sherlock-candidate-identification.git
cd sherlock-candidate-identification
```

---

## Backend

```bash
cd backend

python -m venv venv
```

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create `.env`

```
GROQ_API_KEY=YOUR_API_KEY
```

Run backend

```bash
uvicorn app:app --reload
```

Backend runs at

```
http://localhost:8000
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend runs at

```
http://localhost:5173
```

---

# API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | / | Health check |
| GET | /identify | Identify candidate |
| GET | /simulation/timeline | Continuous confidence timeline |
| GET | /signals/{participant_id} | Signal breakdown |
| GET | /participants | Participant information |

---

# Evaluation

The system was evaluated using multiple simulated interview scenarios.

| Scenario | Expected Result | Outcome |
|----------|----------------|---------|
| Normal Interview | Correct candidate identified | Success |
| Wrong Display Name | Resume and email compensate | Success |
| Similar Names | Multiple signals disambiguate | Success |
| Late Join | Confidence decreases appropriately | Success |
| Silent Candidate | Speaking score decreases | Success |
| Observer Speaks More | Resume signal prevents incorrect selection | Success |

---

# Assumptions

- Meeting data is available as structured JSON.
- Transcript is speaker attributed.
- Resume metadata is available before the interview.
- Meeting events are replayed to simulate real-time behaviour.
- Signal weights are manually configured.

---

# Limitations

- Uses simulated meeting data.
- No direct Zoom or Google Meet integration.
- No speaker diarization.
- No webcam-based identity verification.
- Manual signal weighting.
- Prototype intended for demonstration purposes.

---

# Future Improvements

- Zoom SDK integration
- Google Meet integration
- Live audio processing
- Speaker diarization
- Face verification
- Voice biometrics
- Machine-learned signal weights
- Online learning from interview feedback
- Confidence calibration

---

# Demo

The project includes:

- Working prototype
- Architecture diagram
- Demo video
- GitHub repository
- Evaluation report

---

# Author

**Shaunak Harmalkar**

Information Technology Student

Goa, India

---

## License

This project was developed as part of the Sherlock AI Engineering Internship Challenge.
