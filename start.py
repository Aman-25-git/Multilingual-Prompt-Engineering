import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0, str(root))
print("Project folder", root, flush=True)
from mpe_project_utils.security import hash_pwd
print("Project security import passed.", flush=True)
from app import app

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
