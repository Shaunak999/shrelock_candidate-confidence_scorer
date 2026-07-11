# Assumptions

This project is a prototype built for the Sherlock AI Internship Challenge. To keep the focus on the candidate identification logic, a few assumptions were made during development.

## Interview Data

Instead of connecting to Zoom or Google Meet, the application uses mock meeting data stored as JSON files. This makes it easier to test different interview situations without depending on external platforms.

---

## Participant Information

Each participant is assumed to have basic information available, such as:

- Display name
- Email address
- Join time
- Speaking activity
- Screen sharing events

---

## Candidate Details

The candidate's information is assumed to be available before the interview starts. This includes their resume, skills, education, projects and email address.

---

## Transcript

The transcript is assumed to be speaker-attributed, meaning every line already has the correct speaker assigned to it.

For this prototype, I did not implement speaker diarization from raw audio.

---

## Resume Matching

Resume matching is done using a Large Language Model through the Groq API.

The model is only used to compare the resume with what each participant says during the interview. The final confidence score is still calculated by the application using predefined signal weights.

---

## Signal Weights

The current signal weights are manually chosen based on how reliable each signal is expected to be.

For example, an email match is considered much stronger evidence than join time, so it contributes more to the final score.

These weights could be learned automatically in a production system using historical interview data.

---

## Continuous Updates

The application simulates interview events over time. As more transcript and meeting information becomes available, the confidence score is recalculated instead of being generated only once.

This behaviour is meant to represent how a real-time system would work.

---

## Scope

The goal of this project was to demonstrate the reasoning process behind candidate identification rather than build a production-ready interview platform.

Because of that, features like live Zoom integration, face recognition and speaker diarization are outside the scope of this prototype.
