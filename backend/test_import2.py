import signals.resume_signal as rsm
print("Available attributes:")
print([x for x in dir(rsm) if not x.startswith("_")])
