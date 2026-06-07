import { useEffect, useState, useRef, useCallback } from 'react'
import { useApp } from '../context'
import * as api from '../api'

const CATEGORIES = [
  { label: 'Temel Yaklasimlar',         ids: ['01','02','03','04','05','06','07'] },
  { label: 'Coklu Atama / EM',           ids: ['08','09','10','11','12','13','14','15','16','17','18','19','20','21','22'] },
  { label: 'Regresyon Tabanli',          ids: ['23','24'] },
  { label: 'Zaman Serisi',               ids: ['25','26','27'] },
  { label: 'Saglamblik / Olcum',         ids: ['28','29','30','31','32','33'] },
  { label: 'MNAR / Duyarlilik',          ids: ['34','35','36','37','38'] },
  { label: 'Agirliklandirma / Teorik',   ids: ['39','40','41','42','43','44','45','46','47','48','49'] },
]

export default function Sidebar({ methods }) {
  const { sessionId, dataInfo, selectedMethod, setSelectedMethod, setActiveView,
          ensureSession, handleDataLoaded, setError } = useApp()
  const [open, setOpen] = useState({ 0: true })
  const [loading, setLoading] = useState(null)
  const fileRef = useRef()

  const loadDemo = async (name) => {
    setLoading(name)
    try {
      const sid = await ensureSession()
      const info = await api.loadDemo(sid, name)
      handleDataLoaded(info)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(null)
    }
  }

  const [uploadDone, setUploadDone] = useState(false)

  const onFile = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setLoading('upload')
    try {
      const sid = await ensureSession()
      const info = await api.uploadFile(sid, file)
      handleDataLoaded(info)
      setActiveView('prep')
      setUploadDone(true)
      setTimeout(() => setUploadDone(false), 2500)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(null)
      e.target.value = ''
    }
  }

  const selectMethod = (id) => {
    setSelectedMethod(id)
    setActiveView('apply')
  }

  const byId = {}
  ;(methods || []).forEach(m => { byId[m.id] = m })

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h1>Eksik Veri<br/>Analizi</h1>
        <p>v2.0 · {(methods || []).length} yöntem
          {(methods || []).length === 0 && (
            <span style={{ color: '#f87171', marginLeft: 6 }}>● bağlanıyor...</span>
          )}
        </p>
      </div>

      {/* Upload */}
      <div className="upload-btn-wrap">
        <label className="upload-label" style={uploadDone ? { background: '#16a34a' } : {}}>
          {loading === 'upload' ? 'Yukleniyor...' : uploadDone ? '✓ Veri Yüklendi!' : 'Dosya Yükle (CSV / Excel)'}
          <input ref={fileRef} type="file" accept=".csv,.xlsx,.xls"
                 style={{ display: 'none' }} onChange={onFile} />
        </label>
      </div>

      {/* Demo links */}
      <div style={{ display: 'flex', gap: 12, justifyContent: 'center', marginBottom: 8 }}>
        <span style={{ fontSize: 11, color: 'var(--text-muted, #94a3b8)' }}>Demo:</span>
        <button onClick={() => loadDemo('iris')} disabled={!!loading}
          style={{ background: 'none', border: 'none', color: '#60a5fa', fontSize: 11, cursor: 'pointer', padding: 0, textDecoration: 'underline' }}>
          Iris
        </button>
        <button onClick={() => loadDemo('housing')} disabled={!!loading}
          style={{ background: 'none', border: 'none', color: '#60a5fa', fontSize: 11, cursor: 'pointer', padding: 0, textDecoration: 'underline' }}>
          Housing
        </button>
      </div>

      {/* Method list */}
      <div className="sidebar-scroll">
        {CATEGORIES.map((cat, ci) => (
          <div key={ci} className="sidebar-section">
            <button className="sidebar-cat"
                    onClick={() => setOpen(o => ({ ...o, [ci]: !o[ci] }))}>
              {cat.label}
              <span className={`sidebar-cat-arrow${open[ci] ? ' open' : ''}`}>▶</span>
            </button>
            {open[ci] && cat.ids.map(id => {
              const m = byId[id]
              if (!m) return null
              return (
                <button key={id}
                        className={`sidebar-btn${selectedMethod === id ? ' active' : ''}`}
                        onClick={() => selectMethod(id)}
                        title={m.name_tr || m.id}>
                  <span className="mid">{id}</span>
                  {(m.name_tr || m.id).slice(0, 28)}
                </button>
              )
            })}
          </div>
        ))}
      </div>

      {/* Data info */}
      <div className="sidebar-footer">
        {dataInfo ? (
          <div className="data-badge">
            <div>Satir  <span className="val">{dataInfo.rows?.toLocaleString()}</span></div>
            <div>Sutun  <span className="val">{dataInfo.cols}</span></div>
            <div>Eksik  <span className="val">{dataInfo.missing_pct}%</span></div>
          </div>
        ) : (
          <div className="data-badge" style={{ color: '#334155' }}>Veri yüklenmedi</div>
        )}
      </div>
    </aside>
  )
}
