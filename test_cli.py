"""Test script to verify CLI works correctly."""

import subprocess
import sys
from pathlib import Path

print("Testing CLI command...")

# Test 1: Check if pdfs directory exists
pdfs_dir = Path("pdfs")
if not pdfs_dir.exists():
    print("❌ ERROR: 'pdfs' directory does not exist!")
    print("   Please create it and add PDF files.")
    sys.exit(1)

# Test 2: Check for PDF files
pdf_files = list(pdfs_dir.glob("*.pdf"))
if not pdf_files:
    print("❌ ERROR: No PDF files found in 'pdfs' directory!")
    print(f"   Found files: {list(pdfs_dir.iterdir())}")
    sys.exit(1)

print(f"✓ Found {len(pdf_files)} PDF file(s)")

# Test 3: Try running the CLI command
print("\nRunning CLI command...")
print("Command: python -m invoice_qc.cli full-run --pdf-dir pdfs --report test_report.json")
print("-" * 60)

try:
    result = subprocess.run(
        [sys.executable, "-m", "invoice_qc.cli", "full-run", "--pdf-dir", "pdfs", "--report", "test_report.json"],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    print("STDOUT:")
    print(result.stdout)
    
    if result.stderr:
        print("\nSTDERR:")
        print(result.stderr)
    
    print(f"\nReturn code: {result.returncode}")
    
    if result.returncode == 0:
        print("\n✓ Command completed successfully!")
        if Path("test_report.json").exists():
            print("✓ Report file created: test_report.json")
    else:
        print("\n❌ Command failed!")
        
except subprocess.TimeoutExpired:
    print("❌ Command timed out!")
except Exception as e:
    print(f"❌ Error running command: {e}")

