# NyayaFlow AI | Judicial case analysis and backlog management
Individual SIP • Pushkar Sahu • Generative AI & Automation

## Start on Mac
Extract the ZIP. In VS Code open the folder containing app.py. Terminal → New Terminal.
Python 3.11–3.13 recommended. Run: bash start.sh
Initial install needs internet. Browser opens on a free local port. Paste the code printed next to Sign-in code in Terminal. Leave the terminal open. Ctrl+C stops the server. Restart with the same command; the sign-in code changes, records remain.
After install, offline launch: .venv/bin/python app.py
For image OCR install Tesseract separately: brew install tesseract
Optional Hindi: brew install tesseract-lang
These commands require Homebrew. Check languages with tesseract --list-langs. Without OCR use the two PDF samples.
Optional Gemini: stop the server, run bash gemini.sh and enter an available text model ID from your AI Studio project and the key at the hidden prompt. Never paste credentials into code or Git. Check the Gemini box per request. Extraction sends page text; Q&A sends the question and retrieved excerpts to Google; quota/charges may apply. Leave unchecked to work locally. If unavailable retry without the box.

## Demo in five minutes
1. Inspect NF-2012-001 (Civil). Latest synthetic order says forensic report awaited.
2. Import order → samples/01-received.pdf. Compare the proposed fields and verbatim quote. Keep Civil, check Attach to existing case and save. Inspect pages. Review the note, enter a reason and confirm. Search "forensic report". Compare the dated sources and print the brief.
3. Upload 02-conflict.pdf in the same way. Same-day different labels trigger Check conflict, not automatic resolution. Inspect both originals. Only correct labels if justified; conflicting facts require external reconciliation. Exact repeats are blocked.
4. With Tesseract installed, upload 03-scan.png as a new simulation, without Attach. Check OCR carefully. Inspect Audit log and export filtered CSV.
5. Test on a fresh temporary database: .venv/bin/python test_flow.py
   Small local diagnostics: .venv/bin/python evaluate.py
   Needs English OCR. 7/10 local pattern matches in the illustrative test, not real-world accuracy.
To repeat from scratch stop the app and move register.sqlite to a private backup outside this folder. Never publish that database.

## How it works
Flask and SQLite store one register and dated orders. PyMuPDF reads embedded text; Tesseract runs on pages under 35 characters. Local extraction looks for Case ID, Filed and Order date (YYYY-MM-DD) plus a small vocabulary of procedural phrases. One main step per order. Correct proposed values before saving. Quoted text must occur in the selected transcript; this checks existence, not interpretation. Scans can be wrong. Review compares the actual rendered page with the transcript.
Search scopes overlapping 900-character passages to one case. It ranks lexical matches by order date then term rarity and frequency. Optional Gemini generates a draft over the top five passages (retrieval-augmented generation). No semantic embeddings/FAISS. Answers and cited claims require manual checking. A later order with different wording can be missed. The overview shows latest recorded steps, not a comprehensive list of unresolved issues. Same-day differing labels on latest orders require review. Direction flags are entered and cleared by the reviewer; not automatic deadline detection. Simulation starts with 36 fictional cases. No real court feeds, live monitoring, case outcome prediction, hearing scheduling or government affiliation.
Local single-user educational prototype only. Use trusted fictitious or permitted redacted inputs only. No encrypted storage, institutional permissions, tamper-proof audit or production server. Do not expose on a network. Sign-in and local audit are for demonstration. External APIs and Hindi OCR require separate verification. No claim of reduced court pendency.
