import { useState, useRef } from 'react'
import './App.css'

function App() {
  const [language, setLanguage] = useState('Japanese')
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)
  
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0])
      setResult(null)
      setError(null)
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setResult(null)
      setError(null)
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setLoading(true)
    setError(null)
    
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('language', language)

      // Step 1: Start process
      const processRes = await fetch('http://localhost:8000/api/v1/documents/process', {
        method: 'POST',
        body: formData,
      })
      
      if (!processRes.ok) throw new Error('Upload failed')
      
      const { task_id } = await processRes.json()
      
      // Step 2: Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const statusRes = await fetch(`http://localhost:8000/api/v1/documents/${task_id}`)
          const statusData = await statusRes.json()
          
          if (statusData.status === 'SUCCESS') {
            clearInterval(pollInterval)
            setResult(statusData.result)
            setLoading(false)
          } else if (statusData.status === 'FAILURE') {
            clearInterval(pollInterval)
            setError(statusData.error || 'Extraction failed')
            setLoading(false)
          }
        } catch (err) {
          clearInterval(pollInterval)
          setError('Error checking status')
          setLoading(false)
        }
      }, 2000)

    } catch (err: any) {
      setError(err.message || 'An error occurred')
      setLoading(false)
    }
  }

  const getLanguageLabel = (code: string) => {
    switch (code) {
      case 'Japanese': return '日本語 (Japanese)'
      case 'English': return 'English'
      case 'Hindi': return 'हिन्दी (Hindi)'
      case 'Spanish': return 'Español (Spanish)'
      case 'French': return 'Français (French)'
      case 'German': return 'Deutsch (German)'
      default: return code
    }
  }

  const handleDownloadJson = () => {
    if (!result) return
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `extracted_invoice_${Date.now()}.json`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  const handleDownloadCsv = () => {
    if (!result) return

    const headers = [
      'Vendor Name', 'Invoice Date', 'Tax Reg No', 'Invoice Total', 'Total Tax Amount',
      'Line Item Description', 'Line Item Qty', 'Line Item Unit Price', 'Line Item Amount'
    ]

    let csvContent = headers.map(h => `"${h}"`).join(',') + '\n'

    const vendorName = `"${(result.vendor_name || '').replace(/"/g, '""')}"`
    const invoiceDate = `"${result.invoice_date || ''}"`
    const taxRegNo = `"${result.tax_registration_number || ''}"`
    const totalAmount = result.total_amount || 0
    const totalTaxAmount = result.total_tax_amount || 0

    if (result.line_items && result.line_items.length > 0) {
      result.line_items.forEach((item: any) => {
        const desc = `"${(item.description || '').replace(/"/g, '""')}"`
        const qty = item.quantity || 0
        const unitPrice = item.unit_price || 0
        const amount = item.amount || 0

        const row = [
          vendorName, invoiceDate, taxRegNo, totalAmount, totalTaxAmount,
          desc, qty, unitPrice, amount
        ]
        csvContent += row.join(',') + '\n'
      })
    } else {
      const row = [vendorName, invoiceDate, taxRegNo, totalAmount, totalTaxAmount, '""', 0, 0, 0]
      csvContent += row.join(',') + '\n'
    }

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `extracted_invoice_${Date.now()}.csv`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  const languages = ['Japanese', 'English', 'Hindi', 'Spanish', 'French', 'German']

  return (
    <div className="app-container">
      <header className="app-header fade-in">
        <h1>DocuEngine <span className="version">V-1</span></h1>
        <p className="subtitle">High-Precision AI Document Extraction</p>
      </header>

      <main className="main-content fade-in">
        <div className="glass-panel control-panel">
          <div className="settings-group">
            <label>Extraction Language:</label>
            <div className="select-wrapper">
              <select 
                className="select-input" 
                value={language} 
                onChange={(e) => setLanguage(e.target.value)}
              >
                {languages.map(lang => (
                  <option key={lang} value={lang}>{getLanguageLabel(lang)}</option>
                ))}
              </select>
            </div>
          </div>

          <div 
            className={`upload-zone ${file ? 'has-file' : ''}`}
            onDragOver={handleDragOver}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input 
              type="file" 
              ref={fileInputRef} 
              style={{ display: 'none' }} 
              accept=".pdf,.png,.jpg,.jpeg"
              onChange={handleFileChange}
            />
            {file ? (
              <div className="file-info">
                <span className="file-icon">📄</span>
                <span className="file-name">{file.name}</span>
                <span className="file-size">{(file.size / 1024 / 1024).toFixed(2)} MB</span>
              </div>
            ) : (
              <div className="upload-prompt">
                <span className="upload-icon">☁️</span>
                <p>Drag & Drop your invoice here</p>
                <p className="upload-hint">Supports PDF, PNG, JPG</p>
              </div>
            )}
          </div>

          <button 
            className="button submit-btn" 
            onClick={handleUpload} 
            disabled={!file || loading}
          >
            {loading ? (
              <><span className="spinner"></span> Processing AI...</>
            ) : (
              'Extract Data'
            )}
          </button>
          
          {error && (
            <div className="error-message">
              ⚠️ {error}
            </div>
          )}
        </div>

        {result && (
          <div className="glass-panel result-panel fade-in">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <h2>Extracted Invoice Data</h2>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button className="button submit-btn" style={{ padding: '8px 16px', fontSize: '0.9rem', backgroundColor: '#28a745', borderColor: '#28a745' }} onClick={handleDownloadCsv}>
                  📊 Download CSV
                </button>
                <button className="button submit-btn" style={{ padding: '8px 16px', fontSize: '0.9rem' }} onClick={handleDownloadJson}>
                  📥 Download JSON
                </button>
              </div>
            </div>
            
            <div className="human-readable-view" style={{ marginBottom: '2rem' }}>
              <div className="invoice-header-details" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1.5rem' }}>
                <div><strong>Vendor:</strong> {result.vendor_name || 'N/A'}</div>
                <div><strong>Date:</strong> {result.invoice_date || 'N/A'}</div>
                <div><strong>Tax Reg No:</strong> {result.tax_registration_number || 'N/A'}</div>
                <div><strong>Total Amount:</strong> {result.total_amount ? result.total_amount.toLocaleString() : 'N/A'}</div>
              </div>

              <h3>Line Items</h3>
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '0.5rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '2px solid rgba(255,255,255,0.2)', textAlign: 'left' }}>
                      <th style={{ padding: '0.5rem' }}>Description</th>
                      <th style={{ padding: '0.5rem' }}>Qty</th>
                      <th style={{ padding: '0.5rem' }}>Unit Price</th>
                      <th style={{ padding: '0.5rem' }}>Amount</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.line_items && result.line_items.map((item: any, idx: number) => (
                      <tr key={idx} style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                        <td style={{ padding: '0.5rem' }}>{item.description || '-'}</td>
                        <td style={{ padding: '0.5rem' }}>{item.quantity || '-'}</td>
                        <td style={{ padding: '0.5rem' }}>{item.unit_price ? item.unit_price.toLocaleString() : '-'}</td>
                        <td style={{ padding: '0.5rem' }}>{item.amount ? item.amount.toLocaleString() : '-'}</td>
                      </tr>
                    ))}
                    {(!result.line_items || result.line_items.length === 0) && (
                      <tr>
                        <td colSpan={4} style={{ padding: '1rem', textAlign: 'center' }}>No line items found.</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>

            <h3 style={{ marginTop: '2rem', fontSize: '1rem', opacity: 0.8 }}>Raw JSON View</h3>
            <div className="json-viewer" style={{ marginTop: '0.5rem' }}>
              <pre>{JSON.stringify(result, null, 2)}</pre>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
