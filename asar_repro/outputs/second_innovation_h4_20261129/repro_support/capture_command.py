"""Save one command line, its original streams, and its exit code."""
from pathlib import Path
import json
import subprocess
import sys

directory, label, *args = sys.argv[1:]
folder = Path(directory)
folder.mkdir(parents=True, exist_ok=True)
command = [sys.executable, *args]
with (folder / (label + ".args.json")).open("x", encoding="utf-8", newline="\n") as f:
    json.dump(dict(command=command, cwd=str(Path.cwd())), f, ensure_ascii=False, indent=2)
    f.write("\n")
with (folder / (label + ".stdout.log")).open("xb") as out, (folder / (label + ".stderr.log")).open("xb") as err:
    result = subprocess.run(command, stdout=out, stderr=err, check=False)
(folder / (label + ".exit.txt")).write_text(f"{result.returncode}\n", encoding="ascii")
if result.returncode:
    sys.stderr.buffer.write((folder / (label + ".stderr.log")).read_bytes()[-6000:])
sys.exit(result.returncode)
