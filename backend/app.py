from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
from scorer import identify_candidate
from event_simulator import generate_timeline

app = FastAPI(title="Sherlock Candidate Identification API")

# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this later if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


@app.get("/")
def home():
    return {
        "message": "Sherlock API Running"
    }


@app.get("/identify")
def identify(scenario: str = "scenario_1_normal"):

    base_path = f"mock_data/{scenario}"
    participants_data = load_json(f"{base_path}/participants.json")
    transcript_data = load_json(f"{base_path}/transcript.json")
    meeting_data = load_json(f"{base_path}/meeting.json")
    candidate_data = load_json(f"{base_path}/candidate.json")

    # Extract the actual data from the JSON structure
    participants = participants_data.get("participants", participants_data)
    transcript = transcript_data.get("transcript", transcript_data)
    meeting = meeting_data.get("meeting", meeting_data)
    candidate = candidate_data.get("candidate", candidate_data)

    results = identify_candidate(
        participants=participants,
        candidate=candidate,
        meeting=meeting,
        transcript=transcript
    )

    return results


@app.get("/simulation/timeline")
def simulation_timeline(scenario: str = "scenario_1_normal"):

    base_path = f"mock_data/{scenario}"
    participants_data = load_json(f"{base_path}/participants.json")
    transcript_data = load_json(f"{base_path}/transcript.json")
    meeting_data = load_json(f"{base_path}/meeting.json")
    candidate_data = load_json(f"{base_path}/candidate.json")

    # Extract the actual data from the JSON structure
    participants = participants_data.get("participants", participants_data)
    transcript = transcript_data.get("transcript", transcript_data)
    meeting = meeting_data.get("meeting", meeting_data)
    candidate = candidate_data.get("candidate", candidate_data)

    timeline = generate_timeline(
        participants=participants,
        candidate=candidate,
        meeting=meeting,
        transcript=transcript
    )

    return timeline