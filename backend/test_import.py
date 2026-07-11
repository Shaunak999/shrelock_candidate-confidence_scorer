try:
    from signals.resume_signal import score_resume
    print("Import successful!")
    print(f"Function: {score_resume}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
