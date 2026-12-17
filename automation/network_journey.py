#!/usr/bin/env python3
"""Prepare an evidence-backed networking portfolio and a LOCAL scheduling queue."""
import argparse
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import uuid

DHAKA = timezone(timedelta(hours=6), "Asia/Dhaka")
GAP = timedelta(hours=48)
LINKEDIN_MAX_CHARS = 3000
TEMPLATE = {
    "id": "my-first-lab", "title": "", "environment": "", "date": "",
    "what_done": [],
    "tests": [{"command": "", "expected": "", "observed": "", "passed": None}],
    "lesson": "", "next_step": "", "evidence": [],
    "verified_by_learner": False, "ready_to_publish": False,
}


class JourneyError(ValueError):
    pass


def clock(now=None):
    value = now or datetime.now(DHAKA)
    if value.tzinfo is None:
        raise JourneyError("A timezone-aware current time is required.")
    return value.astimezone(DHAKA)


def read_json(path):
    try:
        result = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise JourneyError(f"Cannot read JSON: {path}: {exc}") from exc
    if not isinstance(result, dict):
        raise JourneyError(f"Expected a JSON object: {path}")
    return result


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def record_data(path, now=None):
    path = Path(path).resolve()
    data = read_json(path)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", str(data.get("id", ""))):
        raise JourneyError("Use a unique id with letters, numbers, hyphens or underscores.")
    for key in ("title", "environment", "date", "lesson", "next_step"):
        if not isinstance(data.get(key), str):
            raise JourneyError(f"{key} must be text.")
    for key in ("what_done", "evidence"):
        if not isinstance(data.get(key), list) or not all(isinstance(x, str) and x.strip() for x in data[key]):
            raise JourneyError(f"{key} must be a list of nonempty strings.")
    if not isinstance(data.get("tests"), list) or not all(isinstance(x, dict) for x in data["tests"]):
        raise JourneyError("tests must be a list of test objects.")
    for key in ("verified_by_learner", "ready_to_publish"):
        if type(data.get(key)) is not bool:
            raise JourneyError(f"{key} must be true or false.")
    evidence = [(path.parent / p).resolve() for p in data["evidence"]]
    for item in evidence:
        if not item.is_file() or item.stat().st_size == 0:
            raise JourneyError(f"Evidence is missing, empty or not a file: {item}")
    if data["ready_to_publish"]:
        if not data["verified_by_learner"]:
            raise JourneyError("The learner must verify their work before marking it ready.")
        if any(not data[k].strip() for k in ("title", "environment", "date", "lesson", "next_step")):
            raise JourneyError("A ready record needs title, environment, date, lesson and next_step.")
        if not data["what_done"] or not evidence or not data["tests"]:
            raise JourneyError("A ready record needs work, actual evidence files and observed tests.")
        for test in data["tests"]:
            if any(not isinstance(test.get(k), str) or not test[k].strip() for k in ("command", "expected", "observed")) or type(test.get("passed")) is not bool:
                raise JourneyError("Every ready test needs command, expected, observed and a boolean passed result.")
        try:
            completed = date.fromisoformat(data["date"])
        except ValueError as exc:
            raise JourneyError("date must be the actual completion date, YYYY-MM-DD.") from exc
        if completed > clock(now).date():
            raise JourneyError("A future lab cannot be marked completed and ready.")
    # Hash the complete original JSON bytes, then ordered evidence names and bytes.
    h = hashlib.sha256(path.read_bytes())
    for name, item in zip(data["evidence"], evidence):
        h.update(b"\0" + name.encode("utf-8") + b"\0" + sha(item).encode("ascii"))
    return data, evidence, h.hexdigest()


def evidence_names(evidence):
    return [f"evidence/{i:02d}-" + re.sub(r"[^A-Za-z0-9._-]", "_", p.name) for i, p in enumerate(evidence, 1)]


def build(record, output, now=None):
    record, output = Path(record).resolve(), Path(output).resolve()
    data, evidence, digest = record_data(record, now)
    if output.exists():
        if not output.is_dir():
            raise JourneyError("Output path is a file. Choose a new or empty folder instead.")
        if any(output.iterdir()):
            raise JourneyError("Output must be a new or empty folder. Use a new revision folder to rebuild.")
    if record == output or output in record.parents:
        raise JourneyError("Keep the source record outside the generated output folder.")
    names = evidence_names(evidence)
    ready = data["ready_to_publish"]
    status = "ready" if ready else "draft"
    notice = ("Ready for scheduling. Work attested by the learner; not independently verified."
              if ready else "DRAFT — unverified or unfinished. Do not publish as completed work.")
    title = data["title"] or "Untitled lab draft"
    work = "\n".join("- " + x for x in data["what_done"]) or "[Record what you actually did.]"
    tests = []
    for test in data["tests"]:
        result = "pass" if test.get("passed") is True else "fail" if test.get("passed") is False else "not recorded"
        tests.append(f"- Command: {test.get('command') or '[not recorded]'}\n  Expected: {test.get('expected') or '[not recorded]'}\n  Observed: {test.get('observed') or '[not recorded]'}\n  Result: {result}")
    test_text = "\n".join(tests) or "[No test observations recorded.]"
    readme = f"# {title}\n\n{notice}\n\nEnvironment: {data['environment'] or '[not recorded]'}\n\nLab completion date: {data['date'] or '[not recorded]'}\n\n## Work recorded\n\n{work}\n\n## Validation recorded\n\n{test_text}\n\n## Lesson\n\n{data['lesson'] or '[not recorded]'}\n\n## Next step\n\n{data['next_step'] or '[not recorded]'}\n\n## Evidence supplied by the learner\n\n"
    readme += "\n".join(f"- [{name.split('/')[-1]}]({name})" for name in names) or "No evidence supplied."
    post = ("" if ready else notice + "\n\n") + f"{title}\n\nLab environment: {data['environment'] or '[not recorded]'}\n\nWork recorded:\n{work}\n\nValidation:\n{test_text}\n\nWhat I learned: {data['lesson'] or '[not recorded]'}\n\nNext: {data['next_step'] or '[not recorded]'}\n\n#CCNA #Networking #NetworkAdministration\n"
    warnings = []
    if len(post) > LINKEDIN_MAX_CHARS:
        message = f"LinkedIn text is {len(post)} characters; the limit is {LINKEDIN_MAX_CHARS}. Shorten the title, work notes, validation observations, lesson or next step."
        if ready:
            raise JourneyError(message + " No output artifacts were created.")
        warnings.append(message)
        post = "LENGTH WARNING: This draft exceeds LinkedIn's 3000-character limit. Shorten it before marking it ready.\n\n" + post
    output.mkdir(parents=True, exist_ok=True)
    for source, name in zip(evidence, names):
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    (output / "README.md").write_text(readme + "\n", encoding="utf-8")
    (output / "linkedin-draft.txt").write_text(post, encoding="utf-8")
    import os
    manifest = {"schema_version": 1, "id": data["id"], "status": status, "date": data["date"],
                "source": os.path.relpath(record, output), "source_sha256": digest, "warnings": warnings,
                "files": {name: sha(output / name) for name in ["README.md", "linkedin-draft.txt", *names]}}
    write_json(output / "manifest.json", manifest)
    return manifest


def validate_bundle(bundle, now=None):
    bundle = Path(bundle).resolve()
    manifest = read_json(bundle / "manifest.json")
    data, evidence, digest = record_data(bundle / manifest.get("source", ""), now)
    expected_status = "ready" if data["ready_to_publish"] else "draft"
    if any(manifest.get(k) != v for k, v in {"schema_version": 1, "id": data["id"], "status": expected_status, "date": data["date"], "source_sha256": digest}.items()):
        raise JourneyError(f"Stale or inconsistent record/evidence: {bundle}. Rebuild a new revision.")
    files = manifest.get("files", {})
    expected_names = {"README.md", "linkedin-draft.txt", *evidence_names(evidence)}
    if not isinstance(files, dict) or set(files) != expected_names:
        raise JourneyError(f"Incomplete artifact manifest: {bundle}")
    for name, expected_hash in files.items():
        path = bundle / name
        if not path.is_file() or sha(path) != expected_hash:
            raise JourneyError(f"Prepared artifact changed or disappeared: {path}")
    fingerprint = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    return manifest, fingerprint


def iso_week(slot):
    return slot.isocalendar()[:2]


def plan(bundles, start, output, seed=None, now=None):
    import os
    now, output = clock(now), Path(output).resolve()
    start = date.fromisoformat(start)
    if start < now.date():
        raise JourneyError("Start date is in the past. Existing slots stay unchanged; choose today or later.")
    queue = read_json(output) if output.exists() else {"schema_version": 1, "timezone": "Asia/Dhaka", "utc_offset": "+06:00", "mode": "local-manual-queue", "items": []}
    if queue.get("schema_version") != 1 or queue.get("mode") != "local-manual-queue" or not isinstance(queue.get("items"), list):
        raise JourneyError("Unsupported queue format.")
    seen, slots = {}, []
    for item in queue["items"]:
        manifest, fingerprint = validate_bundle(output.parent / item["bundle"], now)
        if manifest["status"] != "ready" or manifest["id"] != item["id"] or fingerprint != item["bundle_sha256"] or item["id"] in seen:
            raise JourneyError("An existing queue entry changed or is duplicated. Keep the original queue for audit.")
        slot = datetime.fromisoformat(item["scheduled_at"])
        if slot.tzinfo is None or slot.utcoffset() != timedelta(hours=6) or not time(19) <= slot.time() <= time(21) or slot.date() <= date.fromisoformat(manifest["date"]):
            raise JourneyError("Invalid existing slot: use Dhaka evenings after the completion day.")
        seen[item["id"]], slots = fingerprint, slots + [slot]
    ordered = sorted(slots)
    if any(b - a < GAP for a, b in zip(ordered, ordered[1:])) or any(n > 2 for n in Counter(map(iso_week, slots)).values()):
        raise JourneyError("Existing queue violates the 48-hour gap or two-post weekly cap.")
    pending = []
    for bundle in bundles:
        bundle = Path(bundle).resolve()
        manifest, fingerprint = validate_bundle(bundle, now)
        if manifest["status"] != "ready":
            continue
        identity = manifest["id"]
        if identity in seen:
            if seen[identity] != fingerprint:
                raise JourneyError(f"Id {identity} already belongs to another revision. Use a new id.")
            continue
        seen[identity] = fingerprint
        pending.append((manifest, fingerprint, bundle))
    pending.sort(key=lambda x: (x[0]["date"], x[0]["id"]))
    rng = random.Random(seed) if seed is not None else random.SystemRandom()
    week = start - timedelta(days=start.weekday())
    while pending:
        count = sum(iso_week(x) == iso_week(week) for x in slots)
        candidates = []
        for day in range(7):
            for minute in rng.sample(range(121), 3):
                slot = datetime.combine(week + timedelta(days=day), time(19), DHAKA) + timedelta(minutes=minute)
                if slot.date() >= start and slot > now and all(abs(slot - x) >= GAP for x in slots):
                    candidates.append(slot)
        def valid(slot, item):
            return slot.date() > date.fromisoformat(item[0]["date"])
        chosen = []
        if count == 0 and len(pending) >= 2:
            pairs = [(a, b) for a in candidates for b in candidates if b - a >= GAP and valid(a, pending[0]) and valid(b, pending[1])]
            if pairs:
                chosen = list(rng.choice(pairs))
        if not chosen and count < 2:
            singles = [x for x in candidates if valid(x, pending[0])]
            if singles:
                chosen = [rng.choice(singles)]
        for slot in chosen:
            manifest, fingerprint, bundle = pending.pop(0)
            queue["items"].append({"id": manifest["id"], "bundle": os.path.relpath(bundle, output.parent), "bundle_sha256": fingerprint, "scheduled_at": slot.isoformat(), "status": "scheduled-locally-only"})
            slots.append(slot)
        week += timedelta(days=7)
    queue["items"].sort(key=lambda x: x["scheduled_at"])
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, queue)
    return queue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init"); init.add_argument("record")
    make = sub.add_parser("build"); make.add_argument("record"); make.add_argument("--out", required=True)
    check = sub.add_parser("validate"); check.add_argument("bundles", nargs="+")
    schedule = sub.add_parser("plan"); schedule.add_argument("bundles", nargs="+"); schedule.add_argument("--start", required=True); schedule.add_argument("--out", required=True); schedule.add_argument("--seed", type=int)
    args = parser.parse_args()
    try:
        if args.command == "init":
            path = Path(args.record)
            if path.exists():
                raise JourneyError("Record already exists; it was not overwritten.")
            data = dict(TEMPLATE, id="lab-" + uuid.uuid4().hex[:12])
            path.parent.mkdir(parents=True, exist_ok=True)
            write_json(path, data)
            print(f"Created unverified learning record: {path}")
        elif args.command == "build":
            result = build(args.record, args.out)
            print(f"Prepared {result['status']} bundle: {args.out}. Nothing was published.")
            for warning in result["warnings"]:
                print("Warning: " + warning)
        elif args.command == "validate":
            for bundle in args.bundles:
                result, _ = validate_bundle(bundle)
                print(f"{result['id']}: {result['status']}; source and artifact hashes match.")
        else:
            result = plan(args.bundles, args.start, args.out, args.seed)
            print(f"Local queue contains {len(result['items'])} ready entries. Nothing was scheduled online or published.")
    except (JourneyError, OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
