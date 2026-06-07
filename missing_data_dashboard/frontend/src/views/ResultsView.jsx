import { useEffect, useState } from 'react'
import { useApp } from '../context'
import * as api from '../api'
import PlotlyChart from '../components/PlotlyChart'

function ResultTable({ data }) {
  if (!data) return null
  const { columns, rows } = data
  return (
    <div className="tbl-wrap" style={{ maxHeight: 360, overflowY: 'auto' }}>
      <table>
        <thead>
          <tr>{columns.map(c => <th key={c}>{c}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, ri) => (
            <tr key={ri}>
              {row.map((cell, ci) => (
                <td key={ci} className={cell === null ? 'nan' : ''}>
                  {cell === null ? 'NaN' : String(cell)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function ResultsView() {
  const { sessionId, hasResult, resultInfo } = useApp()
  const [preview, setPreview]   = useState(null)
  const [distFigs, setDistFigs] = useState(null)
  const [corrFig, setCorrFig]   = useState(null)
  const [loading, setLoading]   = useState(false)
  const [activeTab, setActiveTab] = useState('preview')

  useEffect(() => {
    if (!sessionId || !hasResult) return
    setLoading(true)
    api.getResultPreview(sessionId).then(setPreview).finally(() => setLoading(false))
  }, [sessionId, hasResult])

  const loadDist = async () => {
    if (distFigs !== null) return
    const d = await api.getDistributionCharts(sessionId)
    setDistFigs(d.figures || [])
  }

  const loadCorr = async () => {
    if (corrFig !== null) return
    const d = await api.getCorrelationChart(sessionId)
    setCorrFig(d.figure || null)
  }

  const switchTab = (t) => {
    setActiveTab(t)
    if (t === 'dist') loadDist()
    if (t === 'corr') loadCorr()
  }

  if (!hasResult) {
    return (
      <div className="empty-state">
        <div className="icon">◈</div>
        <h3>Henüz Sonuç Yok</h3>
        <p>"Yöntem Uygula" sekmesinde bir yöntem seçip uygulayın.</p>
      </div>
    )
  }

  const TABS = [
    { id: 'preview', label: 'Sonuç Tablosu' },
    { id: 'dist',    label: 'Dağilim Karsilastirma' },
    { id: 'corr',    label: 'Korelasyon Matrisi' },
  ]

  return (
    <div>
      {resultInfo && (
        <div className="metrics-row mb-16">
          <div className="metric">
            <div className="metric-label">Yöntem</div>
            <div className="metric-value" style={{ fontSize: 14, fontFamily: 'var(--font-mono)', wordBreak: 'break-all' }}>
              {resultInfo.method_id}
            </div>
            <div className="metric-sub">{resultInfo.method_name}</div>
          </div>
          <div className="metric success">
            <div className="metric-label">Doldurulan</div>
            <div className="metric-value">{resultInfo.total_filled?.toLocaleString()}</div>
          </div>
          <div className={`metric ${resultInfo.remaining_missing > 0 ? 'warning' : 'success'}`}>
            <div className="metric-label">Kalan Eksik</div>
            <div className="metric-value">{resultInfo.remaining_missing?.toLocaleString()}</div>
          </div>
          <div className="metric accent">
            <div className="metric-label">Durum</div>
            <div style={{ marginTop: 6 }}>
              <span className={`badge ${resultInfo.remaining_missing === 0 ? 'badge-green' : 'badge-yellow'}`}>
                {resultInfo.remaining_missing === 0 ? 'Tam Doldurma' : 'Kismi Doldurma'}
              </span>
            </div>
          </div>
        </div>
      )}

      <div className="card">
        <div className="topbar" style={{ height: 40, borderBottom: '1px solid var(--border)' }}>
          {TABS.map(t => (
            <button key={t.id}
                    className={`tab-btn${activeTab === t.id ? ' active' : ''}`}
                    style={{ height: 40, fontSize: 12 }}
                    onClick={() => switchTab(t.id)}>
              {t.label}
            </button>
          ))}
        </div>
        <div className="card-body">
          {loading && <div className="loading-row"><div className="spinner" /> Yükleniyor...</div>}
          {!loading && activeTab === 'preview' && <ResultTable data={preview} />}
          {activeTab === 'dist' && (
            distFigs === null
              ? <div className="loading-row"><div className="spinner" /></div>
              : distFigs.length === 0
                ? <div className="alert alert-info">Sayisal sutun bulunamadi.</div>
                : <div className="grid-3">
                    {distFigs.map((f, i) => <PlotlyChart key={i} figureJson={f} height={260} />)}
                  </div>
          )}
          {activeTab === 'corr' && (
            corrFig === null
              ? <div className="loading-row"><div className="spinner" /></div>
              : corrFig
                ? <PlotlyChart figureJson={corrFig} height={450} />
                : <div className="alert alert-info">Korelasyon için yeterli sayisal sutun yok.</div>
          )}
        </div>
      </div>
    </div>
  )
}
