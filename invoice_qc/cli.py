"""CLI interface for invoice extraction and validation."""

import json
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from invoice_qc.extractor import InvoiceExtractor
from invoice_qc.validator import InvoiceValidator

app = typer.Typer(help="Invoice Extraction & Quality Control CLI")
console = Console()


@app.command()
def extract(
    pdf_dir: str = typer.Option(..., "--pdf-dir", "-d", help="Directory containing PDF invoices"),
    output: str = typer.Option(..., "--output", "-o", help="Output JSON file path"),
):
    """Extract structured data from invoice PDFs."""
    pdf_path = Path(pdf_dir)
    output_path = Path(output)
    
    if not pdf_path.exists():
        console.print(f"[red]Error: Directory {pdf_dir} does not exist[/red]")
        sys.exit(1)
    
    console.print(f"[cyan]Extracting invoices from {pdf_dir}...[/cyan]")
    
    extractor = InvoiceExtractor()
    try:
        invoices = extractor.extract_from_directory(pdf_path)
        extractor.save_to_json(invoices, output_path)
        
        console.print(f"[green]✓ Successfully extracted {len(invoices)} invoice(s)[/green]")
        console.print(f"[green]✓ Saved to {output_path}[/green]")
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


@app.command()
def validate(
    input_file: str = typer.Option(..., "--input", "-i", help="Input JSON file with extracted invoices"),
    report: str = typer.Option(..., "--report", "-r", help="Output validation report JSON file"),
):
    """Validate extracted invoice data."""
    input_path = Path(input_file)
    report_path = Path(report)
    
    if not input_path.exists():
        console.print(f"[red]Error: File {input_file} does not exist[/red]")
        sys.exit(1)
    
    console.print(f"[cyan]Validating invoices from {input_file}...[/cyan]")
    
    # Load invoices
    with open(input_path, 'r', encoding='utf-8') as f:
        invoices = json.load(f)
    
    # Validate
    validator = InvoiceValidator()
    summary = validator.validate_batch(invoices)
    
    # Save report
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False, default=str)
    
    # Display summary
    _display_validation_summary(summary)
    
    # Exit with error code if there are invalid invoices
    if summary['invalid_invoices'] > 0:
        sys.exit(1)


@app.command(name="full-run")
def full_run(
    pdf_dir: str = typer.Option(..., "--pdf-dir", "-d", help="Directory containing PDF invoices", show_default=False),
    report: str = typer.Option(..., "--report", "-r", help="Output validation report JSON file", show_default=False),
    extract_output: Optional[str] = typer.Option(None, "--extract-output", "-e", help="Optional: save extracted JSON"),
):
    """
    Extract and validate invoices in one command.
    
    Example:
        python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json
    """
    """Extract and validate invoices in one command."""
    pdf_path = Path(pdf_dir)
    report_path = Path(report)
    
    if not pdf_path.exists():
        console.print(f"[red]Error: Directory {pdf_dir} does not exist[/red]")
        sys.exit(1)
    
    console.print(f"[cyan]Running full extraction and validation pipeline...[/cyan]")
    
    # Extract
    console.print(f"[yellow]Step 1: Extracting from PDFs...[/yellow]")
    extractor = InvoiceExtractor()
    try:
        invoices = extractor.extract_from_directory(pdf_path)
        console.print(f"[green]✓ Extracted {len(invoices)} invoice(s)[/green]")
        
        # Optionally save extracted data
        if extract_output:
            extractor.save_to_json(invoices, Path(extract_output))
            console.print(f"[green]✓ Saved extracted data to {extract_output}[/green]")
    except Exception as e:
        console.print(f"[red]Error during extraction: {str(e)}[/red]")
        sys.exit(1)
    
    # Validate
    console.print(f"[yellow]Step 2: Validating invoices...[/yellow]")
    validator = InvoiceValidator()
    summary = validator.validate_batch(invoices)
    
    # Save report
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False, default=str)
    
    # Display summary
    _display_validation_summary(summary)
    
    # Exit with error code if there are invalid invoices
    if summary['invalid_invoices'] > 0:
        sys.exit(1)


def _display_validation_summary(summary: dict):
    """Display a formatted validation summary."""
    console.print("\n")
    console.print(Panel.fit(
        f"[bold]Validation Summary[/bold]\n\n"
        f"Total Invoices: {summary['total_invoices']}\n"
        f"[green]Valid: {summary['valid_invoices']}[/green]\n"
        f"[red]Invalid: {summary['invalid_invoices']}[/red]",
        title="Results",
        border_style="blue"
    ))
    
    if summary['error_counts']:
        console.print("\n[bold]Error Breakdown:[/bold]")
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Error Type", style="cyan")
        table.add_column("Count", justify="right", style="yellow")
        
        for error_type, count in sorted(
            summary['error_counts'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            table.add_row(error_type, str(count))
        
        console.print(table)
    
    # Show top errors from individual invoices
    if summary['invalid_invoices'] > 0:
        console.print("\n[bold]Sample Errors:[/bold]")
        error_samples = []
        for result in summary['results']:
            if not result['is_valid']:
                error_samples.append({
                    'invoice_id': result['invoice_id'],
                    'errors': result['errors'][:3]  # Show first 3 errors
                })
                if len(error_samples) >= 5:  # Show max 5 invoices
                    break
        
        for sample in error_samples:
            console.print(f"\n[red]Invoice {sample['invoice_id']}:[/red]")
            for error in sample['errors']:
                console.print(f"  • {error}")


if __name__ == "__main__":
    app()

