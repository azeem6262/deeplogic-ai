# AI Usage Notes

This folder contains documentation of AI tool usage during development.

## Tools Used

- **ChatGPT/Claude**: Used for initial scaffolding, regex patterns, and code structure suggestions

## Key Interactions

### 1. Regex Pattern Development
- **Request**: "Help me create regex patterns to extract invoice numbers, dates, and amounts from German invoices"
- **AI Suggestion**: Basic patterns like `r'Invoice\s+Number[:\s]+(\w+)'`
- **Refinement**: Added German-specific patterns and multiple fallback options based on actual PDF samples

### 2. PDF Extraction Strategy
- **Request**: "How should I extract structured data from PDF invoices?"
- **AI Suggestion**: Use table extraction libraries
- **Reality**: PDFs had inconsistent table structures, required custom state machine approach

### 3. FastAPI Endpoint Structure
- **Request**: "Show me how to create FastAPI endpoints for file upload and validation"
- **AI Suggestion**: Standard FastAPI file upload pattern
- **Refinement**: Added proper error handling, cross-platform temp file handling, and CORS configuration

### 4. React Component Structure
- **Request**: "Create a React component for uploading PDFs and displaying validation results"
- **AI Suggestion**: Complex state management with Redux
- **Reality**: Simple useState hooks were sufficient for this use case

## Lessons Learned

1. AI suggestions are good starting points but need refinement based on actual data
2. Over-engineering should be avoided - simpler solutions often work better
3. Always test with real data, not just AI-generated examples
4. Cross-platform compatibility (Windows/Linux) requires careful handling of file paths

