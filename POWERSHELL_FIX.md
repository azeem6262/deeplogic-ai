# PowerShell Command Fix

## The Problem

If you see this error in PowerShell:
```
Got unexpected extra arguments (pdfs validation_report.json)
```

This happens because of how Python's `-m` flag passes arguments to Typer in PowerShell.

## Quick Fix: Use the Simple CLI (RECOMMENDED)

Use `simple_cli.py` which doesn't have Typer argument parsing issues:

```powershell
python simple_cli.py full-run pdfs report.json
```

**This is the most reliable method and works perfectly in PowerShell!**

## The Solution

Use **equals signs** (`=`) between the option name and value:

### ❌ Wrong (causes error):
```powershell
python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json
```

### ✅ Correct (works - use SPACES, not equals):
```powershell
python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json
```

**Note:** In PowerShell, use spaces between the option and value, NOT equals signs!

## Alternative Solutions

### Option 1: Use quotes
```powershell
python -m invoice_qc.cli full-run --pdf-dir "pdfs" --report "report.json"
```

### Option 2: Use short flags
```powershell
python -m invoice_qc.cli full-run -d pdfs -r report.json
```

### Option 3: Use CMD instead of PowerShell
Open Command Prompt (cmd.exe) instead of PowerShell, then:
```cmd
python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json
```

## All Commands (PowerShell Format)

### ✅ RECOMMENDED: Use simple_cli.py (No Typer issues!)

```powershell
# Extract only
python simple_cli.py extract pdfs extracted.json

# Validate only
python simple_cli.py validate extracted.json report.json

# Full run (extract + validate)
python simple_cli.py full-run pdfs report.json
```

**This method uses simple positional arguments and works perfectly in PowerShell!**

### Alternative: Typer-based CLI (may have issues)

If you want to try the Typer-based CLI:
```powershell
python run_cli.py full-run --pdf-dir pdfs --report report.json
```

**Note:** If you get "unexpected extra arguments" error, use `simple_cli.py` instead - it's more reliable!

## Why This Happens

PowerShell uses different argument parsing than bash/cmd. When you write `--pdf-dir pdfs`, PowerShell might interpret `pdfs` as a separate argument rather than the value for `--pdf-dir`. Using `--pdf-dir=pdfs` makes it clear that `pdfs` is the value.

