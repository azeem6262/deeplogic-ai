# Simple Checklist - Get Started in 5 Minutes

Follow these steps in order. Check them off as you go! ✅

---

## Prerequisites Check

- [ ] Python 3.11+ installed? (Check with `python --version`)
- [ ] Terminal/Command Prompt open?
- [ ] You're in the project folder? (`cd` to the folder with `invoice_qc` in it)

---

## Setup (One-Time)

### Step 1: Create Virtual Environment
```bash
python -m venv venv
```
✅ Wait for it to finish

### Step 2: Activate It
**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```
✅ You should see `(venv)` at the start of your line

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```
✅ Wait 1-2 minutes for installation

---

## Get Your PDFs Ready

- [ ] Downloaded sample PDFs from SharePoint?
- [ ] Created a `pdfs` folder in your project?
- [ ] Put all PDF files in the `pdfs` folder?

**Your folder should look like:**
```
deeplogicai/
  ├── pdfs/          ← Your PDFs go here
  │   ├── file1.pdf
  │   └── file2.pdf
  └── invoice_qc/
```

---

## Run It!

### Step 4: Extract & Validate

**✅ RECOMMENDED (simple and reliable):**
```powershell
python simple_cli.py full-run pdfs report.json
```

**Alternative (Typer-based):**
```powershell
python run_cli.py full-run --pdf-dir pdfs --report report.json
```
*(If this gives "unexpected extra arguments" error, use `simple_cli.py` instead)*

✅ You should see:
- "Extracting invoices..."
- "Validating invoices..."
- A summary with valid/invalid counts

---

## Check Results

- [ ] See a summary in the terminal?
- [ ] File `report.json` created? (Open it to see details)
- [ ] Any errors shown? (These tell you what's wrong with invoices)

---

## That's It! 🎉

You've successfully:
- ✅ Extracted data from PDFs
- ✅ Validated the invoices
- ✅ Generated a quality report

---

## Want to Use the Web Interface?

### Start the API (New Terminal)
```bash
# Activate venv again
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Mac/Linux

# Start server
uvicorn invoice_qc.api:app --reload
```
✅ Server running on http://localhost:8000

### Start Frontend (Another New Terminal)
```bash
cd frontend
npm install
npm run dev
```
✅ Open http://localhost:3000 in browser

---

## Troubleshooting

| Problem | Quick Fix |
|---------|-----------|
| "python not found" | Reinstall Python, check "Add to PATH" |
| "No module named..." | Make sure you activated venv (see `(venv)`) |
| "No PDF files found" | Check `pdfs` folder exists and has PDFs |
| Nothing happens | Check you're in the right folder |

---

## Need More Help?

See `GETTING_STARTED.md` for detailed explanations of each step.

