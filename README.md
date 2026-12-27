# ContraDuo
Python 3.12+. Run: `pip install -r requirements.txt`, `cp .env.example .env`, fill keys and model IDs, `streamlit run app.py`.
The first run downloads all-MiniLM-L6-v2. Local data is in `data/`.
Contract text is sent to Gemini/Groq, so do not upload confidential contracts without permission.
Not legal advice. Verify every playbook entry (`source_url: null` = no verified link). The final report is a PDF. Redlining is visual, not Track Changes.

## Accounts, saved contracts and limits
- Sign-in is required. Each user sees only their own contracts, reviews and chats. Reviews made before this version have no owner and are not shown.
- A contract is read and indexed once. Re-open it from "Or use a saved contract"; the same role and stance opens the saved review.
- Limits: 300 pages, 600,000 characters, top 15 clauses (`MAX_CLAUSES`). Scanned pages and page photos (up to 40) are read by Gemini. Check names, dates and amounts against the original.
- Set `*_RPM` and `*_TPM` in `.env` to your plan. Pacing is per app process.
- Set `ALLOW_SIGNUP=0` once your users have accounts. Serve over HTTPS. Data in `data/` is not encrypted.

## Safe share
On by default (`SAFE_SHARE=0` turns it off). Personal details are masked in text sent to the models. It is pattern based,
so it can miss things, and scanned pages are sent unmasked.

## Deploying
- Run: `streamlit run app.py --server.headless true --server.maxUploadSize 20`. Health check: `/_stcore/health`.
- Put it behind HTTPS. Keep `data/` on a persistent disk and back it up. Set keys as environment variables on the host.
- Set `ALLOW_SIGNUP=0` after creating accounts. `MAX_ACTIVE_REVIEWS` (default 3) limits reviews running at once.
- Run one app process: rate limits and the review limit are held in memory, and data is in SQLite.
## Legal Compliance Agent
On the Compliance page, below the keyword checklist. It runs only when asked and uses the existing models, hybrid search and
`playbook_data.json`. It screens the first `MAX_COMPLIANCE_SECTIONS` (default 60) sections. Results last for the browser session.
It is not a legal compliance determination.

## Tests
`python -m unittest discover -s tests` (temporary data folder, fake model replies, no API calls).
