import json
import csv
from pathlib import Path
from build import date_from_name, extract_file
root=Path(__file__).resolve().parents[1]
assert date_from_name("sjd18760800_bibleMATTHEW1878a")[:4]==("sjd","1876-08","month",1876)
assert date_from_name("sjd19951220_bazanov1996a")[:4]==("sjd","1995-12-20","day",1995)
assert date_from_name("sjd19820000Q123_chapter") == ("sjd","1982","year",1982,"Q123")
assert date_from_name("sjd20260004_demo")[2]=="invalid"
assert date_from_name("sjd00000000_demo")[1] is None
report=json.loads((root/"derived/sessions.json").read_text())
rows=report["sessions"]
assert len(rows)==len({r["session_path"] for r in rows})
for r in rows:
    assert r["part"] in ("spoken","written")
    if r["tokens"] is not None:
        assert r["tokens"]>=0 and r["orth_available"]==(r["tokens"]>0)
        counts,people,translations=extract_file(root/r["source"][0])
        assert counts["tokens"]==r["tokens"]
        assert sorted(people)==r["speaker_ids"] and sorted(translations)==r["translation_languages"]
with (root/"_site/sessions.csv").open(newline="",encoding="utf-8") as f:
    assert len(list(csv.DictReader(f)))==len(rows)
assert json.loads((root/"_site/sessions.json").read_text())==report
assert "__REPORT_JSON__" not in (root/"_site/index.html").read_text()
assert {p.name for p in (root/"_site").iterdir()}=={"index.html","sessions.json","sessions.csv",".nojekyll"}
print("Date extraction, EAF counts, unique sessions, CSV, and publication boundary checks passed.")
