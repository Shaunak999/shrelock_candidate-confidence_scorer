import sys
import importlib.util

spec = importlib.util.spec_from_file_location("resume_signal", "signals/resume_signal.py")
module = importlib.util.module_from_spec(spec)

try:
    spec.loader.exec_module(module)
    print("Module loaded successfully")
    print("Available attributes:", [x for x in dir(module) if not x.startswith("_")])
except Exception as e:
    print(f"Error loading module: {e}")
    import traceback
    traceback.print_exc()
