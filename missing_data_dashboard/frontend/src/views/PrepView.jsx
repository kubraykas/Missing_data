import { useEffect, useState } from 'react'
import { useApp } from '../context'
import * as api from '../api'
import { exportPrepUrl } from '../api'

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

function ColCard({ col, onApply, disabled }) {
  const [renaming, setRenaming] = useState(false)
  const [renameVal, setRenameVal] = useState(col.name)

  const apply = (op, params = {}) => onApply({ op, col: col.name, params })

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

  const refreshStats = async (sid) => {
    const stats = await api.getColumnStats(sid)
    setColStats(stats)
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
      setLog(prev => [...result.log, ...prev])
      await refreshStats(sessionId)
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
            />
          ))}
        </div>
      ) : (
        <div className="loading-row">
          <span className="spinner" />
          Sütun bilgileri yükleniyor...
        </div>
      )}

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
            {log.map((entry, i) => (
              <div key={i} className="prep-log-entry">
                ✓ {entry}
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
