"""Generate an overview using the public-test corpus only. Python standard library."""
from pathlib import Path
from collections import Counter
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"^(?P<language>[a-z]{3})(?P<date>\d{8})(?P<suffix>.*)$")
FIELDS = ["session","part","subcollection","language","date","precision","year","eaf_count","tokens","utterances","speaker_ids","translation_languages","source","source_id","checks"]
def date_from_name(stem):
    m = NAME.match(stem)
    if not m:
        return None, None, "unknown", None, None
    language, raw, suffix = m.groups()
    y, mo, d = int(raw[:4]), int(raw[4:6]), int(raw[6:])
    q = re.search(r"Q\d+(?=_|$)", suffix)
    source_id = q.group() if q else (suffix.lstrip("_") or None)
    if not y:
        return language, None, "unknown", None, source_id
    try:
        # Keep the known date precision rather than inventing missing components.
        if mo == 0 and d == 0:
            dt.date(y, 1, 1)
            return language, f"{y:04d}", "year", y, source_id
        if d == 0:
            dt.date(y, mo, 1)
            return language, f"{y:04d}-{mo:02d}", "month", y, source_id
        date = dt.date(y, mo, d).isoformat()
        return language, date, "day", y, source_id
    except ValueError:
        return language, None, "invalid", None, source_id

def extract_file(path):
    counts = Counter()
    speakers, translations = set(), set()
    root = ET.parse(path).getroot()
    if root.tag != "ANNOTATION_DOCUMENT":
        raise ValueError("Not an ELAN annotation document")
    for tier in root.findall("TIER"):
        name = tier.attrib.get("TIER_ID", "")
        kind, sep, speaker = name.rpartition("@")
        if not sep or not speaker:
            continue
        vals = [v.text.strip() for v in tier.iter("ANNOTATION_VALUE")
                if v.text and v.text.strip()]
        if not vals:
            continue
        if kind == "orth":
            counts["orth_annotations"] += len(vals)
            # Transparent illustration, not a language-specific tokenizer.
            counts["tokens"] += sum(len(v.split()) for v in vals)
            speakers.add(speaker)
        elif kind == "ref":
            counts["utterances"] += len(vals)
            speakers.add(speaker)
        elif kind == "orth(orig)":
            speakers.add(speaker)
        elif re.fullmatch(r"ft-[a-z]{3}", kind):
            translations.add(kind[3:])
            speakers.add(speaker)
        elif re.fullmatch(r"ft-[a-z]{3}\(orig\)", kind):
            speakers.add(speaker)
    return counts, speakers, translations

def session_record(folder, paths, part):
    rel = folder.relative_to(ROOT)
    row = dict(session=folder.name, part=part,
               subcollection="/".join(rel.parts[1:-1]) or "(root)",
               language=None, date=None, precision="unknown", year=None,
               eaf_count=len(paths), tokens=None, utterances=None, speaker_ids=[],
               translation_languages=[], source=[p.relative_to(ROOT).as_posix() for p in paths],
               source_id=None, checks=[], session_path=rel.as_posix(),
               orth_available=None, translation_available=None)
    if len(paths) != 1:
        row["checks"].append("Multiple EAF files: review association before counting")
        return row
    p=paths[0]
    language, date, precision, year, source_id = date_from_name(p.stem)
    row.update(language=language,date=date,precision=precision,year=year,source_id=source_id)
    if not date: row["checks"].append("Unknown or invalid date")
    if p.stem != folder.name: row["checks"].append("Filename differs from session folder")
    try:
        counts, speakers, translations=extract_file(p)
        row.update(tokens=counts["tokens"],utterances=counts["utterances"],
                   speaker_ids=sorted(speakers),translation_languages=sorted(translations),
                   orth_available=bool(counts["orth_annotations"]),translation_available=bool(translations))
        if not row["orth_available"]: row["checks"].append("No non-empty normalized orth tier")
        if not row["utterances"]: row["checks"].append("No non-empty ref tier")
    except (ET.ParseError, OSError, ValueError):
        row["checks"].append("Unreadable EAF")
    return row

def build():
    rows=[]
    for part in ("spoken","written"):
        grouped={}
        for p in sorted((ROOT/part).rglob("*.eaf")):
            if p.is_file():
                grouped.setdefault(p.parent,[]).append(p)
        rows.extend(session_record(folder, paths,part) for folder,paths in sorted(grouped.items()))
    try:
        revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.CalledProcessError):
        revision="local"
    report={"schema_version":1,"dataset":"KSDC-test (synthetic demonstration)",
            "generated_at":dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "revision":os.getenv("GITHUB_SHA",revision),"sessions":rows}
    derived=ROOT/"derived"
    derived.mkdir(exist_ok=True)
    (derived/"sessions.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    fields=FIELDS+["session_path","orth_available","translation_available"]
    def serialize(value):
        if isinstance(value,list): value="; ".join(value)
        if isinstance(value,str) and value.startswith(("=","+","-","@","\t","\r")): value="'"+value
        return value
    with (derived/"sessions.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        for row in rows: writer.writerow({k:serialize(row[k]) for k in fields})
    out=ROOT/"_site"
    if out.exists(): shutil.rmtree(out)
    out.mkdir()
    template=(ROOT/"website/index.template.html").read_text(encoding="utf-8")
    assert template.count("__REPORT_JSON__")==1
    safe_json=json.dumps(report,ensure_ascii=True).replace("<","\\u003c")
    (out/"index.html").write_text(template.replace("__REPORT_JSON__",safe_json),encoding="utf-8")
    for name in ("sessions.json","sessions.csv"): shutil.copyfile(derived/name,out/name)
    (out/".nojekyll").touch()
    print(f"Built {len(rows)} sessions, {sum(r['tokens'] or 0 for r in rows)} whitespace tokens, "
          f"{len({s for r in rows for s in r['speaker_ids']})} distinct contributor codes")
if __name__=="__main__":
    build()
