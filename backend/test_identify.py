import json
import traceback
import sys

# Load mock data
def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

try:
    print("Loading mock data...")
    scenario = "scenario_1_normal"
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
    
    print("Mock data loaded successfully!")
    
    print("\nImporting identify_candidate...")
    from scorer import identify_candidate
    
    print("Running identify_candidate...")
    results = identify_candidate(
        participants=participants,
        candidate=candidate,
        meeting=meeting,
        transcript=transcript
    )
    
    print("\nResults:")
    print(json.dumps(results, indent=2))
    
except Exception as e:
    print(f"ERROR: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
