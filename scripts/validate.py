import json, pathlib, sys
try:
    import jsonschema
except ImportError:
    print("jsonschema missing; pip install jsonschema"); sys.exit(2)
schema=json.loads(pathlib.Path("data-model.json").read_text())
meeting_schema=dict(schema["$defs"]["meeting"]); meeting_schema["$defs"]=schema["$defs"]
fails=0
for p in sorted(pathlib.Path("data").rglob("meetings/*.json")):
    try: jsonschema.validate(json.loads(p.read_text()), meeting_schema); print(f"VALID {p}")
    except Exception as e: fails+=1; print(f"INVALID {p}: {e}")
sys.exit(1 if fails else 0)
