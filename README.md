# SunCentral Release Notes Generator

Automates release notes from Jira CSV + Claude AI. Cuts 3-4 hours of manual work down to ~20-25 minutes.

---

## Quick Start

### 1. One-time setup

```bash
pip install -r requirements.txt
```

Edit `config.yaml`:
- Set `google_drive_path` to your local Google Drive sync folder
- (Optional) Add your GitHub `token` and `repo` for PR linking
- Paste your full system prompt under `system_prompt`

### 2. Every release

**Step 1 — Export from Jira** (~1 min, you do this)

Filter by fix version → Export CSV → save to `exports/Release_20260512.csv`

**Step 2 — Generate prompt** (~1 min, automatic)

```bash
python -m src.main exports/Release_20260512.csv

# With GitHub PR linking:
python -m src.main exports/Release_20260512.csv --with-prs
```

**Step 3 — Paste into Claude** (~2-5 min, you do this)

1. Copy the prompt printed in the terminal (also saved to `prompts/`)
2. Open [https://claude.ai](https://claude.ai)
3. Paste the prompt → click Send → wait ~1-2 min

**Step 4 — Save Claude's response** (~1 min, you do this)

Copy the full response and save it to:
```
responses/Release_20260512_RESPONSE.txt
```

**Step 5 — Convert to .docx** (~1 min, automatic)

```bash
python -m src.main --convert-response responses/Release_20260512_RESPONSE.txt
```

The `.docx` file is saved directly to your Google Drive folder.

**Step 6 — Edit in Google Docs** (~10-15 min, you do this)

Open the file from Google Drive, review, and publish.

---

## Files Generated

| File | Description |
|------|-------------|
| `prompts/Release_20260512_PROMPT.txt` | Prompt to paste into Claude |
| `responses/Release_20260512_RESPONSE.txt` | Claude's response (you save this) |
| `[Google Drive]/Release_Notes_2026-05-12.docx` | Final formatted document |

---

## Project Structure

```
release-notes-generator/
├── config.yaml          # Your configuration (edit once)
├── requirements.txt     # Python dependencies
├── README.md
├── exports/             # Drop Jira CSV exports here
├── prompts/             # Generated prompts (auto-created)
├── responses/           # Claude responses (you save here)
└── src/
    ├── main.py          # CLI entry point
    ├── jira_loader.py   # Reads and categorizes Jira CSV
    ├── github_linker.py # Links GitHub PRs (optional)
    ├── prompt_generator.py  # Builds the Claude prompt
    ├── response_converter.py  # Converts response to .docx
    └── utils.py         # Shared helpers
```

---

## Troubleshooting

**"File not found" for CSV**
Make sure the file is in `exports/` and the filename matches exactly.

**GitHub PR linking not working**
- Verify `github.token` is set and has `repo` scope
- Verify `github.repo` is in `org/repo` format

**Tickets missing from prompt**
Only tickets with status `Done`, `Resolved`, or `Closed` are included.
Check the Status column in your CSV export.

**Google Drive path error on --convert-response**
Make sure `google_drive_path` in `config.yaml` points to a folder that exists locally.

---

## Time Breakdown

| Step | Time |
|------|------|
| Export Jira CSV | ~1 min |
| Generate prompt | ~1 min |
| Paste into Claude + wait | ~2-3 min |
| Save response | ~1 min |
| Convert to .docx | ~1 min |
| Edit in Google Docs | 10-15 min |
| **Total** | **~20-25 min** |

vs. **3-4 hours** manually.
