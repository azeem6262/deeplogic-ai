import React, { useState } from 'react'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function App() {
  const [files, setFiles] = useState([])
  const [jsonInput, setJsonInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [validationResult, setValidationResult] = useState(null)
  const [error, setError] = useState(null)
  const [filter, setFilter] = useState('all') // 'all', 'valid', 'invalid'

  const handleFileSelect = (e) => {
    setFiles(Array.from(e.target.files))
  }

  const handleDragOver = (e) => {
    e.preventDefault()
    e.currentTarget.classList.add('dragover')
  }

  const handleDragLeave = (e) => {
    e.preventDefault()
    e.currentTarget.classList.remove('dragover')
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.currentTarget.classList.remove('dragover')
    const droppedFiles = Array.from(e.dataTransfer.files).filter(
      file => file.type === 'application/pdf'
    )
    setFiles(droppedFiles)
  }

  const handleExtractAndValidatePDFs = async () => {
    if (files.length === 0) {
      setError('Please select at least one PDF file')
      return
    }

    setLoading(true)
    setError(null)

    const formData = new FormData()
    files.forEach(file => {
      formData.append('files', file)
    })

    try {
      const response = await axios.post(
        `${API_BASE}/extract-and-validate-pdfs`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      )

      setValidationResult({
        ...response.data.validation,
        extractedInvoices: response.data.extracted_invoices,
      })
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleValidateJSON = async () => {
    if (!jsonInput.trim()) {
      setError('Please provide JSON input')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const invoices = JSON.parse(jsonInput)
      if (!Array.isArray(invoices)) {
        throw new Error('JSON must be an array of invoices')
      }

      const response = await axios.post(
        `${API_BASE}/validate-json`,
        { invoices }
      )

      setValidationResult(response.data)
    } catch (err) {
      if (err instanceof SyntaxError) {
        setError('Invalid JSON format: ' + err.message)
      } else {
        setError(err.response?.data?.detail || err.message || 'An error occurred')
      }
    } finally {
      setLoading(false)
    }
  }

  const filteredResults = validationResult?.results?.filter(result => {
    if (filter === 'valid') return result.is_valid
    if (filter === 'invalid') return !result.is_valid
    return true
  }) || []

  return (
    <div className="container">
      <div className="header">
        <h1>Invoice QC Console</h1>
        <p>Upload PDFs or paste JSON to validate invoices</p>
      </div>

      <div className="upload-section">
        <h2>Option 1: Upload PDF Files</h2>
        <div
          className="upload-area"
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => document.getElementById('file-input').click()}
        >
          <p>Drag and drop PDF files here, or click to select</p>
          <input
            id="file-input"
            type="file"
            className="file-input"
            multiple
            accept=".pdf"
            onChange={handleFileSelect}
          />
        </div>
        {files.length > 0 && (
          <div>
            <p>Selected files: {files.length}</p>
            <ul>
              {files.map((file, idx) => (
                <li key={idx}>{file.name}</li>
              ))}
            </ul>
          </div>
        )}
        <button
          className="button"
          onClick={handleExtractAndValidatePDFs}
          disabled={loading || files.length === 0}
        >
          {loading ? 'Processing...' : 'Extract & Validate PDFs'}
        </button>
      </div>

      <div className="upload-section">
        <h2>Option 2: Validate JSON</h2>
        <textarea
          className="json-input"
          placeholder='Paste JSON array of invoices, e.g., [{"invoice_number": "INV-001", ...}]'
          value={jsonInput}
          onChange={(e) => setJsonInput(e.target.value)}
        />
        <button
          className="button button-secondary"
          onClick={handleValidateJSON}
          disabled={loading || !jsonInput.trim()}
        >
          {loading ? 'Validating...' : 'Validate JSON'}
        </button>
      </div>

      {error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}

      {validationResult && (
        <div>
          <div className="summary">
            <h2>Validation Summary</h2>
            <div className="summary-stats">
              <div className="stat-card">
                <h3>Total Invoices</h3>
                <div className="value">{validationResult.total_invoices}</div>
              </div>
              <div className="stat-card valid">
                <h3>Valid</h3>
                <div className="value">{validationResult.valid_invoices}</div>
              </div>
              <div className="stat-card invalid">
                <h3>Invalid</h3>
                <div className="value">{validationResult.invalid_invoices}</div>
              </div>
            </div>

            {Object.keys(validationResult.error_counts || {}).length > 0 && (
              <div>
                <h3>Error Breakdown</h3>
                <ul>
                  {Object.entries(validationResult.error_counts).map(([type, count]) => (
                    <li key={type}>
                      <strong>{type}:</strong> {count}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div className="upload-section">
            <div className="filter-bar">
              <h3>Invoice Details</h3>
              <select value={filter} onChange={(e) => setFilter(e.target.value)}>
                <option value="all">All Invoices</option>
                <option value="valid">Valid Only</option>
                <option value="invalid">Invalid Only</option>
              </select>
            </div>

            <table className="invoice-table">
              <thead>
                <tr>
                  <th>Invoice ID</th>
                  <th>Status</th>
                  <th>Errors</th>
                </tr>
              </thead>
              <tbody>
                {filteredResults.map((result, idx) => (
                  <tr key={idx}>
                    <td>{result.invoice_id}</td>
                    <td>
                      <span className={`badge ${result.is_valid ? 'valid' : 'invalid'}`}>
                        {result.is_valid ? 'Valid' : 'Invalid'}
                      </span>
                    </td>
                    <td>
                      {result.errors && result.errors.length > 0 ? (
                        <ul className="error-list">
                          {result.errors.slice(0, 3).map((error, errIdx) => (
                            <li key={errIdx}>{error}</li>
                          ))}
                          {result.errors.length > 3 && (
                            <li>... and {result.errors.length - 3} more</li>
                          )}
                        </ul>
                      ) : (
                        <span style={{ color: '#10b981' }}>No errors</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {loading && (
        <div className="loading">
          <p>Processing invoices...</p>
        </div>
      )}
    </div>
  )
}

export default App

