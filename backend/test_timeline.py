import json
from event_simulator import generate_timeline

def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

scenario = "scenario_1_normal"
base_path = f"mock_data/{scenario}"
participants_data = load_json(f"{base_path}/participants.json")
transcript_data = load_json(f"{base_path}/transcript.json")
meeting_data = load_json(f"{base_path}/meeting.json")
candidate_data = load_json(f"{base_path}/candidate.json")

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

print(f"Generated {len(timeline)} timeline ticks.")
print("\nFirst tick:")
print(json.dumps(timeline[0], indent=2))
print("\nLast tick:")
print(json.dumps(timeline[-1], indent=2))
