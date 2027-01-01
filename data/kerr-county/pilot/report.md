# Pilot: Kerr County Commissioners Court, 23 November 2026

Meeting: Regular, 9:00 a.m., Commissioners' Courtroom, Kerr County Courthouse, Kerrville [1]

## What was done
1. Discovered official static PDFs on `legacy.co.kerr.tx.us` (agenda + minutes indexes, link-don't-copy). [2][3]
2. Downloaded agenda and minutes; recorded SHA-256 in `provenance.json`. [2][3]
3. Extracted text (PyMuPDF) and parsed `ORDER NO.` / `ITEM` / vote / first amount deterministically into `decisions.json` (25 orders, 42300–42324).
4. No transcript was produced: no YouTube/official audio was verified for this meeting in this pilot, so no ASR claim is made [unverified].
5. Published local-only sample `index.html` + `decisions.json`. No MyTexasRecord content copied.

## Verified highlights
- All 24 completed orders passed 5-0-0 [3]
- Largest money items: $500,000 Sheriff salary-assistance grant (Award #IA-0000004637, Order 42304) [3]; $1,679,173.08 claims/accounts grand total (Order 42321) [3]; $116,440.76 playscape donation for Lions Park, Center Point (Order 42300) [3]
- Flood follow-up: guardrail (JCW, 42307) and Homilius Bridge/Brinks' Crossing (J3, 42308) repairs from the 16 July 2026 flood [3]
- Flat Rock Dam: Purkypile Consulting selected as engineering provider (42313) [3]
- Order 42324 (Bond for Lambert) is incomplete in the minutes — "Need to prepare court order", no vote [3]. Flagged, not guessed.

## Failures / limits
- Agenda PDF is 549 pages (mostly attachments); only agenda front matter was text-verified here. [2]
- Dec 28, 2026 agenda existed but no Dec 2026 minutes were in the minutes index on 1 Jan 2027, so it could not complete the cycle. [4]
- No independent human vote QA, no wktg14 Whisper run, no Ollama extraction in this pilot — extraction was regex over minutes text.

## Time / cost / reproducibility
- Elapsed: ~15 min agent time (incl. pip install of PyMuPDF via python3.14 pip; `python3 -m pip` absent). Cost: $0. Reproduce: download URLs in provenance.json, `PYTHONPATH=vendor python3 -c "import pymupdf..."`, re-run parse logic (decisions.json `evidence` fields are the audit trail).

## Citations
[1] Agenda front matter: REGULAR COMMISSIONERS' COURT AGENDA MONDAY, NOVEMBER 23, 2026, 9:00 A.M. — https://legacy.co.kerr.tx.us/commcrt/agenda/2026/2026-11-23%20Agenda.pdf
[2] Agenda index — https://legacy.co.kerr.tx.us/commcrt/agenda/2026/
[3] Minutes — https://legacy.co.kerr.tx.us/commcrt/minutes/2026/2026-11-23_REGULAR_MEETING-(CCO).pdf
[4] Minutes index (no Dec 2026 entries) — https://legacy.co.kerr.tx.us/commcrt/minutes/2026/
