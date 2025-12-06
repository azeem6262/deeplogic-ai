"""Simple CLI wrapper that bypasses Typer argument parsing issues."""

import sys
import json
from pathlib import Path
from invoice_qc.extractor import InvoiceExtractor
from invoice_qc.validator import InvoiceValidator
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def display_summary(summary):
    """Display validation summary."""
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


def main():
    """Main CLI entry point."""
    if len(sys.argv) < 2:
        console.print("[red]Error: Missing command[/red]")
        console.print("\nUsage:")
        console.print("  python simple_cli.py extract <pdf_dir> <output_file>")
        console.print("  python simple_cli.py validate <input_file> <report_file>")
        console.print("  python simple_cli.py full-run <pdf_dir> <report_file>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "extract":
        if len(sys.argv) != 4:
            console.print("[red]Error: extract requires pdf_dir and output_file[/red]")
            sys.exit(1)
        pdf_dir = Path(sys.argv[2])
        output = Path(sys.argv[3])
        
        if not pdf_dir.exists():
            console.print(f"[red]Error: Directory {pdf_dir} does not exist[/red]")
            sys.exit(1)
        
        console.print(f"[cyan]Extracting invoices from {pdf_dir}...[/cyan]")
        extractor = InvoiceExtractor()
        try:
            invoices = extractor.extract_from_directory(pdf_dir)
            extractor.save_to_json(invoices, output)
            console.print(f"[green]✓ Successfully extracted {len(invoices)} invoice(s)[/green]")
            console.print(f"[green]✓ Saved to {output}[/green]")
        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")
            sys.exit(1)
    
    elif command == "validate":
        if len(sys.argv) != 4:
            console.print("[red]Error: validate requires input_file and report_file[/red]")
            sys.exit(1)
        input_file = Path(sys.argv[2])
        report_file = Path(sys.argv[3])
        
        if not input_file.exists():
            console.print(f"[red]Error: File {input_file} does not exist[/red]")
            sys.exit(1)
        
        console.print(f"[cyan]Validating invoices from {input_file}...[/cyan]")
        with open(input_file, 'r', encoding='utf-8') as f:
            invoices = json.load(f)
        
        validator = InvoiceValidator()
        summary = validator.validate_batch(invoices)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False, default=str)
        
        display_summary(summary)
        
        if summary['invalid_invoices'] > 0:
            sys.exit(1)
    
    elif command == "full-run":
        if len(sys.argv) != 4:
            console.print("[red]Error: full-run requires pdf_dir and report_file[/red]")
            sys.exit(1)
        pdf_dir = Path(sys.argv[2])
        report_file = Path(sys.argv[3])
        
        if not pdf_dir.exists():
            console.print(f"[red]Error: Directory {pdf_dir} does not exist[/red]")
            sys.exit(1)
        
        console.print(f"[cyan]Running full extraction and validation pipeline...[/cyan]")
        
        # Extract
        console.print(f"[yellow]Step 1: Extracting from PDFs...[/yellow]")
        extractor = InvoiceExtractor()
        try:
            invoices = extractor.extract_from_directory(pdf_dir)
            console.print(f"[green]✓ Extracted {len(invoices)} invoice(s)[/green]")
        except Exception as e:
            console.print(f"[red]Error during extraction: {str(e)}[/red]")
            sys.exit(1)
        
        # Validate
        console.print(f"[yellow]Step 2: Validating invoices...[/yellow]")
        validator = InvoiceValidator()
        summary = validator.validate_batch(invoices)
        
        # Save report
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False, default=str)
        
        display_summary(summary)
        
        if summary['invalid_invoices'] > 0:
            sys.exit(1)
    
    else:
        console.print(f"[red]Error: Unknown command '{command}'[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()

