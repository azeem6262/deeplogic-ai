# Getting Started - Simple Step-by-Step Guide

This guide will help you get the Invoice QC Service up and running, even if you're new to Python or command-line tools.

> **⚠️ Using PowerShell on Windows?** See [`POWERSHELL_FIX.md`](POWERSHELL_FIX.md) for the correct command syntax. PowerShell requires `=` signs: `--pdf-dir=pdfs` instead of `--pdf-dir pdfs`.

---

## Step 1: Install Python (if you don't have it)

1. Go to https://www.python.org/downloads/
2. Download Python 3.11 or newer
3. **Important**: When installing, check the box that says "Add Python to PATH"
4. Click "Install Now"

To verify Python is installed, open a terminal/command prompt and type:
```bash
python --version
```
You should see something like `Python 3.11.x`

---

## Step 2: Open a Terminal/Command Prompt

- **Windows**: Press `Win + R`, type `cmd`, press Enter
- **Mac**: Press `Cmd + Space`, type `Terminal`, press Enter
- **Linux**: Press `Ctrl + Alt + T`

Navigate to your project folder:
```bash
cd C:\Users\Azeem\OneDrive\Desktop\deeplogicai
```
(Or wherever you saved the project)

---

## Step 3: Create a Virtual Environment

Think of this as a separate box for this project's tools, so they don't mix with other projects.

```bash
python -m venv venv
```

This creates a folder called `venv` in your project.

---

## Step 4: Activate the Virtual Environment

This "turns on" the separate box.

**On Windows:**
```bash
venv\Scripts\activate
```

**On Mac/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` appear at the start of your command line. That means it's working!

---

## Step 5: Install the Required Tools

This downloads all the Python libraries the project needs.

```bash
pip install -r requirements.txt
```

This might take 1-2 minutes. Wait until it says "Successfully installed..."

---

## Step 6: Get Some Sample PDFs

1. Go to the SharePoint link provided in the assignment
2. Download the sample invoice PDFs
3. Create a folder called `pdfs` in your project directory
4. Put all the PDF files in that `pdfs` folder

Your folder structure should look like:
```
deeplogicai/
├── pdfs/
│   ├── invoice1.pdf
│   ├── invoice2.pdf
│   └── ...
├── invoice_qc/
├── requirements.txt
└── ...
```

---

## Step 7: Test the System

Now let's extract and validate the invoices!

**✅ RECOMMENDED - Simple and reliable (works everywhere!):**

```powershell
python simple_cli.py full-run pdfs validation_report.json
```

**This uses simple positional arguments and avoids all Typer parsing issues!**

**Alternative (if you prefer the Typer CLI):**

```powershell
python run_cli.py full-run --pdf-dir pdfs --report validation_report.json
```

**Note:** If you get "unexpected extra arguments" error with Typer, use `simple_cli.py` instead!

**What this does:**
- Reads all PDFs from the `pdfs` folder
- Extracts the data
- Validates it
- Saves a report to `validation_report.json`

**What you'll see:**
- Progress messages
- A summary showing how many invoices were valid/invalid
- A list of any errors found

---

## Step 8: View the Results

After Step 7 completes, you'll have two files:

1. **`validation_report.json`** - Open this in any text editor to see detailed results
2. The console output shows a summary

---

## Step 9: (Optional) Start the Web API

If you want to use the HTTP API or web interface:

**Open a NEW terminal window** (keep the first one open), navigate to the project, activate venv again, then:

```bash
uvicorn invoice_qc.api:app --reload
```

You should see: `Uvicorn running on http://127.0.0.1:8000`

**To test it:**
- Open a web browser
- Go to: http://localhost:8000/health
- You should see: `{"status":"ok","service":"invoice-qc-service"}`

---

## Step 10: (Optional) Start the Web Interface

**Open a THIRD terminal window**, then:

```bash
cd frontend
npm install
npm run dev
```

**Note**: You need Node.js installed for this. Get it from https://nodejs.org/

Then open: http://localhost:3000

You can drag and drop PDFs here to validate them!

---

## Common Problems & Solutions

### Problem: "python is not recognized"
**Solution**: Python isn't in your PATH. Reinstall Python and check "Add Python to PATH"

### Problem: "No module named 'pdfplumber'"
**Solution**: Make sure you activated the virtual environment (see Step 4) and ran `pip install -r requirements.txt`

### Problem: "No PDF files found"
**Solution**: Make sure you created a `pdfs` folder and put PDF files in it. Check the folder path is correct.

### Problem: "Permission denied" or "Access denied"
**Solution**: On Windows, try running your terminal as Administrator. Right-click Command Prompt → "Run as administrator"

### Problem: The extraction doesn't find any data
**Solution**: 
- Make sure the PDFs have extractable text (not just scanned images)
- Check that the PDFs are in German format (Bestellung invoices)
- Look at the console output for specific error messages

---

## What Each Command Does (Simple Explanation)

| Command | What It Does |
|---------|-------------|
| `python -m venv venv` | Creates a clean environment for this project |
| `venv\Scripts\activate` | Turns on that environment |
| `pip install -r requirements.txt` | Downloads all needed tools |
| `python -m invoice_qc.cli extract ...` | Just extracts data (no validation) |
| `python -m invoice_qc.cli validate ...` | Just validates (needs JSON file first) |
| `python -m invoice_qc.cli full-run ...` | Does everything: extract + validate |
| `uvicorn invoice_qc.api:app --reload` | Starts the web API server |

---

## Quick Test (Without PDFs)

Want to test if everything works without PDFs? Try this:

```bash
python example_usage.py
```

This runs a simple test with fake data to make sure the validation works.

---

## Need Help?

1. Check the console output - it usually tells you what went wrong
2. Make sure all steps above were completed
3. Verify your PDFs are in the right folder
4. Check that you activated the virtual environment (you should see `(venv)`)

---

## Summary: The Simplest Path

1. ✅ Install Python
2. ✅ Open terminal in project folder
3. ✅ Run: `python -m venv venv`
4. ✅ Run: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
5. ✅ Run: `pip install -r requirements.txt`
6. ✅ Put PDFs in a `pdfs` folder
7. ✅ Run: `python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json`
8. ✅ Check the results!

That's it! 🎉

