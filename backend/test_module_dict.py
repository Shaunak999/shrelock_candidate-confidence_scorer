import inspect
import importlib.util

spec = importlib.util.spec_from_file_location("resume_signal", "signals/resume_signal.py")
module = importlib.util.module_from_spec(spec)

try:
    spec.loader.exec_module(module)
    print("Module __dict__ keys:", list(module.__dict__.keys()))
    print("\n--All items:")
    for key, value in module.__dict__.items():
        if not key.startswith("_"):
            print(f"  {key}: {type(value)}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
