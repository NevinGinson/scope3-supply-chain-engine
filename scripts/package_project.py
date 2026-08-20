"""Package the project into a dated ZIP, excluding caches and virtualenvs."""
import os, zipfile
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".venv", "venv", ".git", ".ipynb_checkpoints"}
SKIP_EXT = {".pyc", ".zip"}

def main():
    out = os.path.join(os.path.dirname(ROOT), f"scope3_engine_{date.today().isoformat()}.zip")
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                if os.path.splitext(f)[1] in SKIP_EXT:
                    continue
                full = os.path.join(folder, f)
                z.write(full, os.path.relpath(full, os.path.dirname(ROOT)))
                n += 1
    print(f"packaged {n} files -> {out} ({os.path.getsize(out)/1e6:.1f} MB)")

if __name__ == "__main__":
    main()
