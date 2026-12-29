"""Add one wholly synthetic session to test regeneration (safe to repeat)."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/"spoken"/"demo_interviews"/"sjd20261200_demo13"
folder.mkdir(parents=True,exist_ok=True)
source=ROOT/"examples"/"sjd20261200_demo13.eaf"
target=folder/source.name
if not target.exists():
    shutil.copyfile(source,target)
    print("Added:",target.relative_to(ROOT))
else:
    print("Already present:",target.relative_to(ROOT))
