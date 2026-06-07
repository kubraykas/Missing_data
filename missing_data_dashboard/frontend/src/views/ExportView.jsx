import { useState } from 'react'
import { useApp } from '../context'
import { exportUrl } from '../api'

function DownloadCard({ title, description, url, filename, ext, disabled }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleDownload() {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(url)
      if (!res.ok) throw new Error('Sunucu hatası: ' + res.status)
      const blob = await res.blob()
      const a = document.createElement('a')
      a.href = URL.createObjectURL(blob)
      a.download = filename
      document.body.appendChild(a)
      a.click()
      a.remove()
      URL.revokeObjectURL(a.href)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <div className="card-header">
        <h2>{title}</h2>
        <span className="badge badge-gray">{ext}</span>
      </div>
      <div className="card-body">
        <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: 14 }}>
          {description}
        </p>
        {error && <p style={{ color: '#f87171', fontSize: 12, marginBottom: 8 }}>{error}</p>}
        <button
          className="btn btn-primary"
          disabled={disabled || loading}
          onClick={handleDownload}
        >
          {loading ? 'İndiriliyor...' : 'İndir'}
        </button>
      </div>
    </div>
  )
}

export default function ExportView() {
  const { sessionId, hasResult } = useApp()

  if (!hasResult) {
    return (
      <div className="empty-state">
        <div className="icon">⬇</div>
        <h3>Dışa Aktarılacak Sonuç Yok</h3>
        <p>Önce "Yöntem Uygula" sekmesinden bir yöntem uygulayın.</p>
      </div>
    )
  }

  return (
    <div>
      <div className="alert alert-info mb-16">
        Tüm indirmeler tarayicidan dogrudan baslayacaktir. Excel dosyasinda doldurulan hücreler sari ile isaretlenir.
      </div>
      <div className="grid-3">
        <DownloadCard
          title="CSV Dosyasi"
          description="Doldurulmus veriyi virgülle ayrilmis formatta indirir. Tüm veri analiz araçlarinda açilabilir."
          url={exportUrl(sessionId, 'csv')}
          filename="imputed_data.csv"
          ext=".csv"
          disabled={!sessionId}
        />
        <DownloadCard
          title="Excel Dosyasi"
          description="Doldurulmus veriyi Excel formatinda indirir. Doldurulan hücreler sari renkle vurgulanir."
          url={exportUrl(sessionId, 'excel')}
          filename="imputed_data.xlsx"
          ext=".xlsx"
          disabled={!sessionId}
        />
        <DownloadCard
          title="Analiz Raporu"
          description="Kullanilan yöntemi, parametreleri ve özet istatistikleri içeren metin raporu."
          url={exportUrl(sessionId, 'report')}
          filename="report.txt"
          ext=".txt"
          disabled={!sessionId}
        />
      </div>
    </div>
  )
}
