import sys
from pathlib import Path

# Compute structural workspace anchors relative to execution origin
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"

# Inject repository paths into the runtime search environment
for path in (PROJECT_ROOT, SRC_ROOT):
    path_text = str(path)
    if path_text not in sys.path:
        sys.path.insert(0, path_text)

from GUI.app import run_app

if __name__ == "__main__":
    # Natively hands control over to the PyQt6 event stream loop
    raise SystemExit(run_app())


