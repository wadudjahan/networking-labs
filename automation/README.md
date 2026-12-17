# NetworkJourney offline starter

This working Python tool prepares a project README, a factual LinkedIn draft,
copies evidence you supply, and writes a local publishing queue. It does **not**
run network labs, verify their technical correctness, connect accounts, push to
GitHub, or post/schedule anything on LinkedIn. No network requests or API keys
are used. Live publishing is a separate integration step.

## Requirements and first run

Use Python 3.11 or newer. No packages are required. Open PowerShell in the
extracted starter folder. Use `python` in place of `py` if that is your command.

```powershell
py automation/network_journey.py init my-work/vlan-lab/record.json
```

Complete your lab, then edit that record. Write your actual completion date as
`YYYY-MM-DD`. Record what you did, actual test observations and outcomes, a
lesson, and the next step. Put real screenshots/configurations/test outputs
beside the record and list their relative paths in `evidence`. Use forward
slashes in JSON paths. An unsuccessful test may correctly have `passed: false`;
the tool does not turn failures into successes.

Initially keep both readiness fields `false`. Build a clearly labelled draft:

```powershell
py automation/network_journey.py build my-work/vlan-lab/record.json --out prepared/vlan-draft
```

When the work and wording are accurate, set `verified_by_learner` and
`ready_to_publish` to `true`. Build into a new revision folder:

```powershell
py automation/network_journey.py build my-work/vlan-lab/record.json --out prepared/vlan-ready
py automation/network_journey.py validate prepared/vlan-ready
```

A ready build rejects generated LinkedIn text above **3,000 characters** before
creating any output artifacts. Shorten the title, work notes, observations,
lesson or next step, then rebuild. Longer unready drafts remain available with
a length warning in the text, manifest and command output. The output path
must be a new or empty folder; an existing file is never replaced.

Keep the original record and evidence beside the prepared folders. Their
relative paths are retained so later validation can detect changes. Only
publish the reviewed README, selected evidence and final post text; the local
source record, manifests and queue are working files, not portfolio material.

## Make a varied publishing plan

Replace the example start date with **today or a future date**. Pass one or more
prepared bundle folders. Unready drafts are skipped.

```powershell
py automation/network_journey.py plan prepared/vlan-ready --start 2027-01-04 --out private-queue.json
```

The queue chooses future times from 19:00–21:00 in Dhaka, with **at most two
entries per ISO week** and at least 48 hours between all entries. It uses two
distinct days in weeks where eligible entries and remaining time permit.
Because the record contains a completion date rather than a completion time,
publishing is conservatively scheduled after that entire day. This is a
content-planning preference, not a claim about the best engagement time.

Times use a fixed `UTC+06:00` offset, labelled `Asia/Dhaka`, so Windows needs no
timezone package. The tool does not track future timezone-rule changes or
support other zones. Stored slots remain unchanged on repeated planning, even
with a different seed or start date. `--seed 15` is useful for reproducible
tests; omit it for ordinary varied planning. Existing past slots are retained
as history and are never silently rescheduled.

The output is **only a local JSON queue**. Transfer its times and reviewed text
to LinkedIn's scheduler or an authorized scheduler after connecting your
account. Upload the actual image files yourself until a media integration is
configured. Do not treat local `scheduled-locally-only` status as a successful
online publication.

## Changes, checks, and limits

The manifest hashes the entire input JSON and each supplied evidence file,
then tracks the generated files. Changing a record, evidence or prepared text
invalidates validation. Rebuild before planning. After a record has a queue
slot, use a new record `id` and revision folder for a changed version; cancel
any old online slot yourself. Keep the original local record/bundle unchanged
for audit. If an old bundle changed, restore it before reusing that queue.

Hashes prove consistency of local files, **not** that a lab was performed or
that an observation is correct. Your attestation supplies that distinction.
The draft renderer is a plain template, not an AI writer. It preserves supplied
facts, so review readability, sensitive data and each
claim before transferring it to a publishing service. Multiple processes must
not write the same queue simultaneously. No automatic retries, provider
receipts or online duplicate detection are implemented.

Run the meaningful offline checks:

```powershell
py -m unittest discover -s automation -p "test_*.py" -v
```

The nine tests include post-length boundaries and preservation of an existing
file used accidentally as an output path. They use temporary synthetic fixtures;
no example results are presented as your completed networking work.
