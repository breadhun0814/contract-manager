"""Record local source provenance, including source ZIPs without Git metadata."""
import hashlib
from pathlib import Path
import subprocess


def source_metadata(harness):
    root = Path(__file__).resolve().parents[1]
    commit = None
    if (root / ".git").exists():
        try:
            commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                                             text=True, stderr=subprocess.DEVNULL).strip()
        except (OSError, subprocess.CalledProcessError):
            pass
    files = ("api.py", "ai_routes.py", "modeling.py", "documents.py", "ocr_reviews.py", "store.py", "manage.py")
    return {"source_commit": commit,
            "runtime_files_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in files},
            "harness_sha256": hashlib.sha256(Path(harness).read_bytes()).hexdigest()}
