import { useEffect, useState } from 'react'
import { useApp } from '../context'
import * as api from '../api'
import { exportPrepUrl } from '../api'
import PlotlyChart from '../components/PlotlyChart'
import { DataTable } from './DataView'

const TYPE_COLORS = {
  numeric:     '#3b82f6',
  categorical: '#8b5cf6',
  datetime:    '#10b981',
}

const TYPE_LABELS = {
  numeric:     'Sayısal',
  categorical: 'Kategorik',
  datetime:    'Tarih',
}

function RowManager({ sessionId, dataInfo, colStats, loading, onApply }) {
  const cols = (colStats?.columns || []).map(c => c.name)
  const [dropIndices, setDropIndices] = useState('')
  const [missingThreshold, setMissingThreshold] = useState(50)
  const [filterCol, setFilterCol] = useState('')
  const [filterOp, setFilterOp] = useState('>')
  const [filterVal, setFilterVal] = useState('')

  const OPERATORS = [
    { value: '>',        label: '> büyüktür' },
    { value: '>=',       label: '>= büyük eşit' },
    { value: '<',        label: '< küçüktür' },
    { value: '<=',       label: '<= küçük eşit' },
    { value: '==',       label: '== eşittir' },
    { value: '!=',       label: '!= eşit değil' },
    { value: 'contains', label: 'içerir (metin)' },
    { value: 'is_nan',   label: 'NaN olanlar' },
    { value: 'not_nan',  label: 'NaN olmayanlar' },
  ]

  const handleDropIndices = () => {
    const raw = dropIndices.split(/[\s,;]+/).filter(Boolean)
    const indices = raw.map(Number).filter(n => !isNaN(n))
    if (!indices.length) return
    onApply({ op: 'drop_rows_by_index', params: { indices } })
    setDropIndices('')
  }

  const handleMissingDrop = () => {
    onApply({ op: 'drop_rows_missing_pct', params: { threshold: Number(missingThreshold) } })
  }

  const handleFilter = () => {
    if (!filterCol) return
    if (!['is_nan', 'not_nan'].includes(filterOp) && filterVal === '') return
    onApply({
      op: 'filter_rows',
      params: { col: filterCol, operator: filterOp, value: filterVal }
    })
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      {/* Genel satır işlemleri */}
      <div>
        <div style={{ fontWeight: 700, fontSize: 11, textTransform: 'uppercase', letterSpacing: '.06em', color: 'var(--text-muted)', marginBottom: 10 }}>
          Genel Satır İşlemleri
        </div>
        <div className="prep-global-bar">
          <button className="prep-btn" disabled={loading}
            title="Birebir aynı satırları sil"
            onClick={() => onApply({ op: 'drop_duplicates' })}>
            ⊗ Tekrar Satırları Sil
          </button>
          <button className="prep-btn" disabled={loading}
            title="Tüm hücreleri NaN olan satırları sil"
            onClick={() => onApply({ op: 'drop_all_nan_rows' })}>
            ⊘ Tamamen Boş Satırları Sil
          </button>
          {loading && <span className="spinner" style={{ marginLeft: 4 }} />}
        </div>
      </div>

      {/* İndekse göre satır sil */}
      <div className="prep-card" style={{ maxWidth: 520 }}>
        <div className="prep-card-header">
          <span style={{ fontWeight: 600 }}>İndekse Göre Satır Sil</span>
        </div>
        <div style={{ padding: '8px 0', fontSize: 12, color: 'var(--text-muted)', marginBottom: 8 }}>
          Silinecek satır numaralarını virgül veya boşlukla ayırarak girin (0 tabanlı).
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <input
            type="text"
            value={dropIndices}
            onChange={e => setDropIndices(e.target.value)}
            placeholder="örn: 0, 3, 7, 12"
            style={{ flex: 1, padding: '6px 10px', borderRadius: 6, border: '1px solid var(--border)', background: 'var(--bg-card)', color: 'var(--text)', fontSize: 12 }}
          />
          <button className="prep-btn danger" disabled={loading || !dropIndices.trim()} onClick={handleDropIndices}>
            Sil
          </button>
        </div>
      </div>

      {/* Eksiklik eşiğine göre satır sil */}
      <div className="prep-card" style={{ maxWidth: 520 }}>
        <div className="prep-card-header">
          <span style={{ fontWeight: 600 }}>Eksiklik Oranına Göre Satır Sil</span>
        </div>
        <div style={{ padding: '8px 0', fontSize: 12, color: 'var(--text-muted)', marginBottom: 8 }}>
          Belirtilen orandan fazla eksik değer içeren satırları sil.
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <span style={{ fontSize: 12, color: 'var(--text-secondary)', whiteSpace: 'nowrap' }}>Eksiklik &gt;</span>
          <input
            type="number"
            min={1} max={100} step={1}
            value={missingThreshold}
            onChange={e => setMissingThreshold(e.target.value)}
            style={{ width: 70, padding: '6px 10px', borderRadius: 6, border: '1px solid var(--border)', background: 'var(--bg-card)', color: 'var(--text)', fontSize: 12 }}
          />
          <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>%</span>
          <button className="prep-btn danger" disabled={loading} onClick={handleMissingDrop}>
            Sil
          </button>
        </div>
      </div>

      {/* Koşula göre satır filtrele */}
      <div className="prep-card" style={{ maxWidth: 600 }}>
        <div className="prep-card-header">
          <span style={{ fontWeight: 600 }}>Koşula Göre Satırları Tut</span>
        </div>
        <div style={{ padding: '8px 0', fontSize: 12, color: 'var(--text-muted)', marginBottom: 8 }}>
          Koşulu sağlayan satırları <strong>tutar</strong>, diğerlerini siler.
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
          <select
            value={filterCol}
            onChange={e => setFilterCol(e.target.value)}
            style={{ padding: '6px 10px', borderRadius: 6, border: '1px solid var(--border)', background: 'var(--bg-card)', color: 'var(--text)', fontSize: 12 }}
          >
            <option value="">Sütun seçin</option>
            {cols.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
          <select
            value={filterOp}
            onChange={e => setFilterOp(e.target.value)}
            style={{ padding: '6px 10px', borderRadius: 6, border: '1px solid var(--border)', background: 'var(--bg-card)', color: 'var(--text)', fontSize: 12 }}
          >
            {OPERATORS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
          {!['is_nan', 'not_nan'].includes(filterOp) && (
            <input
              type="text"
              value={filterVal}
              onChange={e => setFilterVal(e.target.value)}
              placeholder="değer"
              style={{ width: 120, padding: '6px 10px', borderRadius: 6, border: '1px solid var(--border)', background: 'var(--bg-card)', color: 'var(--text)', fontSize: 12 }}
            />
          )}
          <button
            className="prep-btn accent"
            disabled={loading || !filterCol || (!['is_nan','not_nan'].includes(filterOp) && filterVal === '')}
            onClick={handleFilter}
          >
            Filtrele
          </button>
        </div>
      </div>
    </div>
  )
}

function NLPDropdown({ colName, apply, disabled, isTextLike }) {
  const [open, setOpen] = useState(false)
  const [maxFeatures, setMaxFeatures] = useState(20)

  const NLP_OPS = [
    { op: 'nlp_tfidf',            label: 'TF-IDF',                    desc: 'Her terimin ağırlıklı frekansını sütun olarak ekler' },
    { op: 'nlp_bow',              label: 'Bag of Words',               desc: 'Her terimin ham sayısını sütun olarak ekler' },
    { op: 'nlp_sentiment',        label: 'Duygu Skoru (0-1)',          desc: '0=negatif, 0.5=nötr, 1=pozitif — TextBlob/anahtar kelime' },
    { op: 'nlp_gemini_sentiment', label: '✦ Gemini Duygu Skoru (AI)', desc: 'Gemini AI ile bağlam anlayan duygu analizi (0-1)', isGemini: true },
  ]

  return (
    <div style={{ position: 'relative', display: 'inline-block' }}>
      <button
        className={`prep-btn${isTextLike ? ' accent' : ''}`}
        disabled={disabled}
        title={isTextLike ? 'Metin sütunu algılandı — NLP işlemleri önerilir' : 'NLP metin işlemleri'}
        onClick={() => setOpen(o => !o)}
        style={isTextLike ? { fontWeight: 700 } : {}}
      >
        {isTextLike ? '★ ' : ''}NLP ▾
      </button>
      {open && (
        <>
          <div
            style={{ position: 'fixed', inset: 0, zIndex: 99 }}
            onClick={() => setOpen(false)}
          />
          <div style={{
            position: 'absolute', top: '100%', left: 0, zIndex: 100,
            background: 'var(--bg-card)', border: '1px solid var(--border)',
            borderRadius: 8, boxShadow: '0 4px 16px rgba(0,0,0,.35)',
            minWidth: 200, padding: '6px 0',
          }}>
            <div style={{ padding: '4px 12px 8px', borderBottom: '1px solid var(--border)', marginBottom: 4 }}>
              <span style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '.05em' }}>Maks. özellik sayısı</span>
              <input
                type="number" min={5} max={200} step={5}
                value={maxFeatures}
                onChange={e => setMaxFeatures(Number(e.target.value))}
                onClick={e => e.stopPropagation()}
                style={{ display: 'block', width: '100%', marginTop: 4, padding: '4px 8px',
                  borderRadius: 5, border: '1px solid var(--border)',
                  background: 'var(--bg-main)', color: 'var(--text)', fontSize: 12 }}
              />
            </div>
            {NLP_OPS.map(item => (
              <button
                key={item.op}
                title={item.desc}
                style={{
                  display: 'block', width: '100%', textAlign: 'left',
                  padding: '8px 14px', background: 'none', border: 'none',
                  cursor: 'pointer', fontSize: 12,
                  color: item.isGemini ? 'var(--accent, #7c6af7)' : 'var(--text)',
                  borderTop: item.isGemini ? '1px solid var(--border)' : 'none',
                  marginTop: item.isGemini ? 4 : 0,
                }}
                onMouseEnter={e => e.currentTarget.style.background = 'var(--bg-hover, rgba(255,255,255,.07))'}
                onMouseLeave={e => e.currentTarget.style.background = 'none'}
                onClick={() => {
                  const useMax = ['nlp_tfidf','nlp_bow'].includes(item.op)
                  apply(item.op, useMax ? { max_features: maxFeatures } : {})
                  setOpen(false)
                }}
              >
                {item.label}
                <span style={{ display: 'block', fontSize: 10, color: 'var(--text-muted)', marginTop: 1 }}>{item.desc}</span>
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

function ColCard({ col, onApply, disabled, totalRows }) {
  const [renaming, setRenaming] = useState(false)
  const [renameVal, setRenameVal] = useState(col.name)

  const apply = (op, params = {}) => onApply({ op, col: col.name, params })

  // Heuristic: likely free text if categorical AND unique ratio > 20% AND >5 unique values
  const isTextLike = col.type === 'categorical' &&
    col.unique > 5 &&
    totalRows > 0 &&
    (col.unique / totalRows) > 0.2

  const confirmRename = () => {
    const trimmed = renameVal.trim()
    if (trimmed && trimmed !== col.name) {
      onApply({ op: 'rename_col', col: col.name, params: { new_name: trimmed } })
    }
    setRenaming(false)
  }

  return (
    <div className="prep-card" style={{ opacity: disabled ? 0.6 : 1 }}>
      {/* Header: ad + tip */}
      <div className="prep-card-header">
        <div className="prep-card-name">
          {renaming ? (
            <input
              autoFocus
              value={renameVal}
              onChange={e => setRenameVal(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter') confirmRename()
                if (e.key === 'Escape') { setRenaming(false); setRenameVal(col.name) }
              }}
            />
          ) : (
            <span title={col.name}>{col.name}</span>
          )}
        </div>
        <span
          className="prep-type-badge"
          style={{ background: TYPE_COLORS[col.type] || '#64748b' }}
        >
          {TYPE_LABELS[col.type] || col.type}
        </span>
      </div>

      {/* İstatistikler */}
      <div className="prep-card-stats">
        <span className={
          col.missing_pct > 30 ? 'prep-stat danger' :
          col.missing_pct > 0  ? 'prep-stat warning' :
                                  'prep-stat ok'
        }>
          Eksik: {col.missing_pct}%
        </span>
        <span className="prep-stat">Benzersiz: {col.unique}</span>
        {col.type === 'numeric' && col.min != null && (
          <span className="prep-stat">
            {col.min} – {col.max}
          </span>
        )}
        {col.type === 'categorical' && col.top && (
          <span className="prep-stat" title="En sık görülen değer">
            En sık: "{col.top}"
          </span>
        )}
      </div>

      {/* Örnek değerler */}
      <div className="prep-card-sample" title="İlk 3 değer">
        {col.sample.length > 0 ? col.sample.slice(0, 3).join(' · ') : '(boş)'}
      </div>

      {/* Aksiyonlar */}
      <div className="prep-card-actions">
        {col.type === 'numeric' && (
          <>
            <button
              className="prep-btn"
              disabled={disabled}
              title="IQR × 1.5 kuralıyla aykırı değerleri kırp"
              onClick={() => apply('clip_outliers')}
            >
              Aykırı Kırp
            </button>
            <button
              className="prep-btn"
              disabled={disabled}
              title="z-score normalizasyonu: (x − μ) / σ"
              onClick={() => apply('scale_standard')}
            >
              Z-Score
            </button>
            <button
              className="prep-btn"
              disabled={disabled}
              title="0–1 aralığına normalize et: (x − min) / (max − min)"
              onClick={() => apply('scale_minmax')}
            >
              Min-Max
            </button>
          </>
        )}

        {col.type === 'categorical' && (
          <>
            <button
              className="prep-btn"
              disabled={disabled}
              title="Her kategoriyi bir tamsayıya ata (A→0, B→1, ...)"
              onClick={() => apply('encode_label')}
            >
              Label Encode
            </button>
            <button
              className="prep-btn"
              disabled={disabled}
              title="Her kategori için ayrı 0/1 sütunu oluştur"
              onClick={() => apply('encode_onehot')}
            >
              One-Hot
            </button>
            <button
              className="prep-btn"
              disabled={disabled}
              title="Sayısal değer içeriyorsa sayıya dönüştür"
              onClick={() => apply('cast_numeric')}
            >
              → Sayı
            </button>
            <NLPDropdown
              colName={col.name}
              apply={apply}
              disabled={disabled}
              isTextLike={isTextLike}
            />
          </>
        )}

        {!renaming ? (
          <button
            className="prep-btn"
            disabled={disabled}
            title="Sütun adını değiştir"
            onClick={() => { setRenaming(true); setRenameVal(col.name) }}
          >
            Yeniden Adlandır
          </button>
        ) : (
          <button className="prep-btn accent" onClick={confirmRename}>
            ✓ Onayla
          </button>
        )}

        <button
          className="prep-btn danger"
          disabled={disabled}
          title="Bu sütunu veri setinden sil"
          onClick={() => {
            if (window.confirm(`"${col.name}" sütununu silmek istiyor musunuz?`)) {
              apply('drop_col')
            }
          }}
        >
          Sil
        </button>
      </div>
    </div>
  )
}

export default function PrepView() {
  const { sessionId, dataInfo, setDataInfo, setActiveView } = useApp()
  const [colStats, setColStats]   = useState(null)
  const [log, setLog]             = useState([])
  const [loading, setLoading]     = useState(false)
  const [error, setError]         = useState(null)
  const [prepTab, setPrepTab]     = useState('columns')
  const [prepPreview, setPrepPreview]     = useState(null)
  const [prepCorrChart, setPrepCorrChart] = useState(null)
  const [prepChartLoading, setPrepChartLoading] = useState(false)
  const [prepChartError, setPrepChartError]     = useState(null)

  const refreshStats = async (sid) => {
    const stats = await api.getColumnStats(sid)
    setColStats(stats)
  }

  const switchPrepTab = async (t) => {
    setPrepTab(t)
    if (t === 'preview') {
      if (!prepPreview) {
        try {
          const d = await api.getPreview(sessionId)
          setPrepPreview(d)
        } catch {}
      }
    }
    if (t === 'correlation') {
      if (!prepCorrChart) {
        setPrepChartLoading(true)
        setPrepChartError(null)
        try {
          const d = await api.getDataCorrelationChart(sessionId)
          setPrepCorrChart(d.figure)
        } catch (e) {
          setPrepChartError(e.message)
        } finally {
          setPrepChartLoading(false)
        }
      }
    }
  }

  useEffect(() => {
    if (!sessionId || !dataInfo) return
    refreshStats(sessionId).catch(() => {})
  }, [sessionId, dataInfo])

  const applyStep = async (step) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.preprocess(sessionId, [step])
      setDataInfo(result.data_info)
      const now = new Date().toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
      setLog(prev => {
        const nextNo = prev.length + 1
        const newEntries = result.log.map((msg, i) => ({
          no: nextNo + i,
          msg,
          time: now,
        }))
        return [...prev, ...newEntries]
      })
      await refreshStats(sessionId)
      // Invalidate caches
      setPrepPreview(null)
      setPrepCorrChart(null)
      // If already on preview/correlation tab, reload immediately so changes are visible
      if (prepTab === 'preview') {
        try {
          const d = await api.getPreview(sessionId)
          setPrepPreview(d)
        } catch {}
      } else if (prepTab === 'correlation') {
        setPrepChartLoading(true)
        setPrepChartError(null)
        try {
          const d = await api.getDataCorrelationChart(sessionId)
          setPrepCorrChart(d.figure)
        } catch (e) {
          setPrepChartError(e.message)
        } finally {
          setPrepChartLoading(false)
        }
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  if (!dataInfo) {
    return (
      <div className="empty-state">
        <div className="icon">⚙</div>
        <h3>Veri Yüklenmedi</h3>
        <p>Sol panelden önce bir veri seti yükleyin.</p>
      </div>
    )
  }

  const numericCount     = (colStats?.columns || []).filter(c => c.type === 'numeric').length
  const categoricalCount = (colStats?.columns || []).filter(c => c.type === 'categorical').length
  const colsWithMissing  = (colStats?.columns || []).filter(c => c.missing_count > 0).length

  const PREP_TABS = [
    { id: 'columns',  label: 'Sütun İşlemleri' },
    { id: 'rows',     label: 'Satır Yönetimi' },
    { id: 'preview',  label: 'Güncel Veri' },
    { id: 'correlation', label: 'Korelasyon Analizi' },
  ]

  return (
    <div>
      {/* Üst metrikler */}
      <div className="metrics-row mb-16">
        <div className="metric">
          <div className="metric-label">Satır</div>
          <div className="metric-value">{dataInfo.rows?.toLocaleString()}</div>
        </div>
        <div className="metric">
          <div className="metric-label">Sütun</div>
          <div className="metric-value">{dataInfo.cols}</div>
        </div>
        <div className={`metric ${dataInfo.missing_pct > 30 ? 'danger' : dataInfo.missing_pct > 10 ? 'warning' : 'success'}`}>
          <div className="metric-label">Eksiklik</div>
          <div className="metric-value">{dataInfo.missing_pct}%</div>
          <div className="metric-sub">{dataInfo.missing_count?.toLocaleString()} hücre</div>
        </div>
        <div className="metric">
          <div className="metric-label">Eksik Sütun</div>
          <div className="metric-value">{colsWithMissing}</div>
          <div className="metric-sub">{numericCount} sayısal · {categoricalCount} kategorik</div>
        </div>
      </div>

      {/* Hata */}
      {error && (
        <div className="alert alert-error mb-16" style={{ cursor: 'pointer' }} onClick={() => setError(null)}>
          {error} <span style={{ marginLeft: 8, opacity: 0.6 }}>✕</span>
        </div>
      )}

      {/* Sekme çubuğu */}
      <div className="card" style={{ marginBottom: 16 }}>
        <div className="topbar" style={{ height: 40, borderBottom: '1px solid var(--border)' }}>
          {PREP_TABS.map(t => (
            <button key={t.id}
                    className={`tab-btn${prepTab === t.id ? ' active' : ''}`}
                    style={{ height: 40, fontSize: 12 }}
                    onClick={() => switchPrepTab(t.id)}>
              {t.label}
            </button>
          ))}
        </div>

        <div className="card-body">

          {/* ── Sütun İşlemleri sekmesi ── */}
          {prepTab === 'columns' && (
            <>
              {/* Genel işlemler */}
              <div className="prep-global-bar">
                <span style={{ fontSize: 11, fontWeight: 700, letterSpacing: '.05em', textTransform: 'uppercase', color: 'var(--text-muted)', marginRight: 4 }}>
                  Genel İşlemler:
                </span>
                <button
                  className="prep-btn"
                  disabled={loading}
                  title="Birebir aynı olan satırları sil"
                  onClick={() => applyStep({ op: 'drop_duplicates' })}
                >
                  ⊗ Tekrar Satırları Sil
                </button>
                <button
                  className="prep-btn"
                  disabled={loading}
                  title="Tüm hücreleri NaN olan satırları sil"
                  onClick={() => applyStep({ op: 'drop_all_nan_rows' })}
                >
                  ⊘ Tamamen Boş Satırları Sil
                </button>
                {loading && <span className="spinner" style={{ marginLeft: 4 }} />}
              </div>

              {/* Sütun kartları */}
              {colStats ? (
                <div className="prep-grid">
                  {colStats.columns.map(col => (
                    <ColCard
                      key={col.name}
                      col={col}
                      onApply={applyStep}
                      disabled={loading}
                      totalRows={colStats.total_rows}
                    />
                  ))}
                </div>
              ) : (
                <div className="loading-row">
                  <span className="spinner" />
                  Sütun bilgileri yükleniyor...
                </div>
              )}
            </>
          )}

          {/* ── Satır Yönetimi sekmesi ── */}
          {prepTab === 'rows' && (
            <RowManager
              sessionId={sessionId}
              dataInfo={dataInfo}
              colStats={colStats}
              loading={loading}
              onApply={applyStep}
            />
          )}

          {/* ── Güncel Veri sekmesi ── */}
          {prepTab === 'preview' && (
            prepPreview
              ? <DataTable data={prepPreview} />
              : <div className="loading-row"><div className="spinner" /> Veri yükleniyor...</div>
          )}

          {/* ── Korelasyon sekmesi ── */}
          {prepTab === 'correlation' && (
            prepChartError
              ? <div className="alert alert-error">{prepChartError}</div>
              : prepChartLoading
                ? <div className="loading-row"><div className="spinner" /> Grafik oluşturuluyor...</div>
                : prepCorrChart
                  ? <PlotlyChart figureJson={prepCorrChart} height={600} />
                  : <div className="loading-row"><div className="spinner" /> Yükleniyor...</div>
          )}

        </div>
      </div>

      {/* İşlem günlüğü + indirme */}
      {log.length > 0 && (
        <div className="card mb-16" style={{ padding: '14px 16px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
            <div style={{ fontWeight: 600, fontSize: 12, letterSpacing: '.05em', textTransform: 'uppercase', color: 'var(--text-secondary)' }}>
              İşlem Günlüğü ({log.length})
            </div>
            <div style={{ display: 'flex', gap: 6 }}>
              <a
                href={exportPrepUrl(sessionId, 'csv')}
                download="preprocessed_data.csv"
                className="btn btn-outline btn-sm"
                style={{ textDecoration: 'none', fontSize: 12 }}
              >
                ⬇ CSV İndir
              </a>
              <a
                href={exportPrepUrl(sessionId, 'excel')}
                download="preprocessed_data.xlsx"
                className="btn btn-outline btn-sm"
                style={{ textDecoration: 'none', fontSize: 12 }}
              >
                ⬇ Excel İndir
              </a>
            </div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            {log.map((entry) => (
              <div key={entry.no} className="prep-log-entry" style={{ display: 'flex', alignItems: 'baseline', gap: 8 }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10, color: 'var(--text-muted)', minWidth: 22, textAlign: 'right' }}>#{entry.no}</span>
                <span style={{ flex: 1 }}>✓ {entry.msg}</span>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10, color: 'var(--text-muted)', whiteSpace: 'nowrap' }}>{entry.time}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Navigasyon */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 8 }}>
        <button
          className="btn btn-outline btn-sm"
          onClick={() => setActiveView('data')}
        >
          ← Veri Önizleme
        </button>
        <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
          {log.length > 0 ? `${log.length} işlem uygulandı` : 'İsteğe bağlı — işlem yapmadan da devam edebilirsiniz'}
        </div>
        <button
          className="btn btn-primary btn-sm"
          onClick={() => setActiveView('recommend')}
        >
          Yöntem Önerileri →
        </button>
      </div>
    </div>
  )
}
