import { useEffect, useState } from 'react'
import { useApp } from '../context'
import * as api from '../api'
import PlotlyChart from '../components/PlotlyChart'
// getDataCorrelationChart is used via api.*

export function DataTable({ data }) {
  if (!data) return null
  const { columns, rows } = data
  return (
    <div className="tbl-wrap">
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

function MissingStatsTable({ stats }) {
  if (!stats) return null
  const { columns, data: rows, index } = stats
  return (
    <div className="tbl-wrap">
      <table>
        <thead>
          <tr>
            <th>Sutun</th>
            {columns.map(c => <th key={c}>{c}</th>)}
          </tr>
        </thead>
        <tbody>
          {(index || []).map((idx, ri) => (
            <tr key={ri}>
              <td style={{ fontWeight: 500 }}>{idx}</td>
              {(rows[ri] || []).map((v, ci) => (
                <td key={ci} className="num">
                  {typeof v === 'number' ? (Number.isInteger(v) ? v : v.toFixed(2)) : String(v)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function DataView() {
  const { sessionId, dataInfo, loadVersion } = useApp()
  const [preview, setPreview] = useState(null)
  const [missingStats, setMissingStats] = useState(null)
  const [barChart, setBarChart] = useState(null)
  const [matChart, setMatChart] = useState(null)
  const [heatChart, setHeatChart] = useState(null)
  const [corrChart, setCorrChart] = useState(null)
  const [loading, setLoading] = useState(false)
  const [chartLoading, setChartLoading] = useState(false)
  const [chartError, setChartError] = useState(null)
  const [activeTab, setActiveTab] = useState('table')
  const [showAll, setShowAll] = useState(false)
  const [allPreview, setAllPreview] = useState(null)
  const [allLoading, setAllLoading] = useState(false)

  useEffect(() => {
    if (!sessionId || !dataInfo) return
    setLoading(true)
    setPreview(null)
    setMissingStats(null)
    setBarChart(null)
    setMatChart(null)
    setHeatChart(null)
    setCorrChart(null)
    setShowAll(false)
    setAllPreview(null)
    Promise.all([
      api.getPreview(sessionId),
      api.getMissingStats(sessionId),
    ]).then(([prev, stats]) => {
      setPreview(prev)
      setMissingStats(stats)
      setLoading(false)
    }).catch(() => setLoading(false))
  }, [sessionId, loadVersion])

  const loadAllRows = async () => {
    if (!sessionId || !dataInfo) return
    setAllLoading(true)
    try {
      const data = await api.getPreview(sessionId, dataInfo.rows)
      setAllPreview(data)
      setShowAll(true)
    } catch {}
    finally { setAllLoading(false) }
  }

  const loadChart = async (name) => {
    if (!sessionId) return
    setChartError(null)
    try {
      if (name === 'bar' && !barChart) {
        setChartLoading(true)
        const d = await api.getMissingBarChart(sessionId)
        setBarChart(d.figure)
      } else if (name === 'matrix' && !matChart) {
        setChartLoading(true)
        const d = await api.getMissingMatrixChart(sessionId)
        setMatChart(d.figure)
      } else if (name === 'heatmap' && !heatChart) {
        setChartLoading(true)
        const d = await api.getMissingHeatmapChart(sessionId)
        setHeatChart(d.figure)
      } else if (name === 'correlation' && !corrChart) {
        setChartLoading(true)
        const d = await api.getDataCorrelationChart(sessionId)
        setCorrChart(d.figure)
      }
    } catch (e) {
      setChartError(e.message)
    } finally {
      setChartLoading(false)
    }
  }

  const switchTab = (t) => {
    setActiveTab(t)
    if (t !== 'table' && t !== 'stats') loadChart(t)
  }

  if (!dataInfo) {
    return (
      <div className="empty-state">
        <div className="icon">◫</div>
        <h3>Veri Yüklenmedi</h3>
        <p>Sol panelden CSV/Excel dosyası yükleyin veya demo veriyi seçin.</p>
      </div>
    )
  }

  const TABS = [
    { id: 'table',       label: 'Veri Tablosu' },
    { id: 'stats',       label: 'Eksiklik Özeti' },
    { id: 'bar',         label: 'Sütun Grafiği' },
    { id: 'matrix',      label: 'Eksiklik Matrisi' },
    { id: 'correlation', label: 'Korelasyon Isı Haritası' },
  ]

  return (
    <div>
      {/* Metrics */}
      <div className="metrics-row mb-16">
        <div className="metric">
          <div className="metric-label">Satir</div>
          <div className="metric-value">{dataInfo.rows?.toLocaleString()}</div>
        </div>
        <div className="metric">
          <div className="metric-label">Sutun</div>
          <div className="metric-value">{dataInfo.cols}</div>
        </div>
        <div className={`metric ${dataInfo.missing_pct > 30 ? 'danger' : dataInfo.missing_pct > 10 ? 'warning' : 'success'}`}>
          <div className="metric-label">Eksiklik</div>
          <div className="metric-value">{dataInfo.missing_pct}%</div>
          <div className="metric-sub">{dataInfo.missing_count?.toLocaleString()} hücre</div>
        </div>
        <div className="metric accent">
          <div className="metric-label">Toplam Hücre</div>
          <div className="metric-value">{(dataInfo.rows * dataInfo.cols)?.toLocaleString()}</div>
        </div>
      </div>

      {/* Sub-tabs */}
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
          {loading && <div className="loading-row"><div className="spinner" /> Veriler yükleniyor...</div>}
          {!loading && activeTab === 'table' && (
            <>
              <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 8, gap: 8 }}>
                {showAll
                  ? <button className="btn btn-outline btn-sm" onClick={() => setShowAll(false)}>İlk 50 Satırı Göster</button>
                  : <button className="btn btn-outline btn-sm" onClick={loadAllRows} disabled={allLoading}>
                      {allLoading ? <><span className="spinner" style={{ marginRight: 4 }} /> Yükleniyor...</> : `Tümünü Göster (${dataInfo?.rows?.toLocaleString()} satır)`}
                    </button>
                }
              </div>
              <DataTable data={showAll && allPreview ? allPreview : preview} />
            </>
          )}
          {!loading && activeTab === 'stats'   && <MissingStatsTable stats={missingStats} />}
          {!loading && ['bar','matrix','correlation'].includes(activeTab) && (
            chartError
              ? <div className="alert alert-error">{chartError}</div>
              : chartLoading
                ? <div className="loading-row"><div className="spinner" /> Grafik oluşturuluyor...</div>
                : <>
                    {activeTab === 'bar'         && <PlotlyChart figureJson={barChart}  height={380} />}
                    {activeTab === 'matrix'      && <PlotlyChart figureJson={matChart}  height={480} />}
                    {activeTab === 'correlation' && <PlotlyChart figureJson={corrChart} height={600} />}
                  </>
          )}
        </div>
      </div>
    </div>
  )
}
