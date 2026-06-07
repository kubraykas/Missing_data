import { useEffect, useState } from 'react'
import { useApp } from '../context'
import * as api from '../api'
import 'katex/dist/katex.min.css'
import { InlineMath, BlockMath } from 'react-katex'

/** Basit Markdown+KaTeX renderer:
 *  $$...$$ → BlockMath, $...$ → InlineMath, **...** → <strong>, *...* → <em>
 *  Geri kalan satırlar düz metin olarak gösterilir.
 */
function MathText({ text }) {
  if (!text) return null
  // Blok matematik ($$...$$) parçalara ayır
  const blockParts = text.split(/(^\$\$[\s\S]+?\$\$|\n\$\$[\s\S]+?\$\$)/m)
  return (
    <div style={{ lineHeight: 1.8 }}>
      {text.split('\n').map((line, i) => {
        // Başlık: **text** satırı
        if (/^\*\*(.+)\*\*$/.test(line.trim())) {
          return <p key={i} style={{ fontWeight: 700, marginTop: 10, marginBottom: 2 }}>{line.replace(/\*\*/g, '')}</p>
        }
        // Blok math: $$...$$ tek satır
        if (/^\s*\$\$(.+)\$\$\s*$/.test(line)) {
          const expr = line.trim().slice(2, -2)
          return <div key={i} style={{ overflowX: 'auto', margin: '6px 0' }}><BlockMath math={expr} /></div>
        }
        // Inline mixed: normal metin içinde $...$ parçaları
        const segments = line.split(/(\$[^$]+\$)/)
        if (segments.length > 1) {
          return (
            <p key={i} style={{ margin: '3px 0' }}>
              {segments.map((seg, j) => {
                if (/^\$[^$]+\$$/.test(seg)) {
                  return <InlineMath key={j} math={seg.slice(1, -1)} />
                }
                // **bold** inside line
                const bolds = seg.split(/(\*\*[^*]+\*\*)/)
                return bolds.map((b, k) =>
                  /^\*\*[^*]+\*\*$/.test(b)
                    ? <strong key={k}>{b.slice(2, -2)}</strong>
                    : b
                )
              })}
            </p>
          )
        }
        // Boş satır → küçük boşluk
        if (line.trim() === '') return <div key={i} style={{ height: 6 }} />
        // Düz metin satırı
        return <p key={i} style={{ margin: '3px 0' }}>{line}</p>
      })}
    </div>
  )
}

function ParamField({ schema, value, onChange }) {
  const { key, type, default: def, label, description, detail } = schema
  const displayLabel = label || key.replace(/_/g, ' ')
  const [detailOpen, setDetailOpen] = useState(false)

  const inputEl = () => {
    if (type === 'boolean') {
      return (
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 4 }}>
          <input type="checkbox" id={key} checked={!!value}
                 onChange={e => onChange(key, e.target.checked)} />
          <label htmlFor={key} style={{ margin: 0, fontWeight: 500 }}>{displayLabel}</label>
        </div>
      )
    }
    if (type === 'integer') {
      return (
        <>
          <label htmlFor={key}>{displayLabel}</label>
          <input type="number" id={key} value={value ?? def}
                 step="1" min="0"
                 onChange={e => onChange(key, parseInt(e.target.value, 10) || def)} />
        </>
      )
    }
    if (type === 'float') {
      return (
        <>
          <label htmlFor={key}>{displayLabel}</label>
          <input type="number" id={key} value={value ?? def}
                 step="0.01"
                 onChange={e => onChange(key, parseFloat(e.target.value) || def)} />
        </>
      )
    }
    return (
      <>
        <label htmlFor={key}>{displayLabel}</label>
        <input type="text" id={key} value={value ?? String(def)}
               onChange={e => onChange(key, e.target.value)} />
      </>
    )
  }

  return (
    <div className="field" style={{ marginBottom: 14 }}>
      {inputEl()}
      {description && (
        <p style={{ fontSize: 12, color: 'var(--text-secondary)', margin: '4px 0 0', lineHeight: 1.5 }}>
          {description}
        </p>
      )}
      {detail && (
        <>
          <button
            onClick={() => setDetailOpen(o => !o)}
            style={{
              background: 'none', border: 'none', padding: 0, cursor: 'pointer',
              fontSize: 11, color: '#6366f1', fontWeight: 600, marginTop: 3,
              display: 'flex', alignItems: 'center', gap: 3,
            }}
          >
            {detailOpen ? '▲' : '▶'} Detay
          </button>
          {detailOpen && (
            <div style={{
              fontSize: 12, color: '#374151', background: '#f8fafc',
              border: '1px solid var(--border)', borderRadius: 4,
              padding: '8px 10px', marginTop: 4, lineHeight: 1.7,
            }}>
              {detail}
            </div>
          )}
        </>
      )}
    </div>
  )
}

export default function ApplyView() {
  const { sessionId, dataInfo, selectedMethod, handleResultReady, setActiveView } = useApp()
  const [methodInfo, setMethodInfo] = useState(null)
  const [params, setParams]         = useState({})
  const [loading, setLoading]       = useState(false)
  const [applying, setApplying]     = useState(false)
  const [result, setResult]         = useState(null)
  const [err, setErr]               = useState(null)
  const [mathOpen, setMathOpen]     = useState(false)

  useEffect(() => {
    if (!selectedMethod) return
    setLoading(true)
    setResult(null)
    setErr(null)
    api.getMethod(selectedMethod).then(info => {
      setMethodInfo(info)
      setParams({ ...info.default_params })
      setLoading(false)
    }).catch(e => { setErr(e.message); setLoading(false) })
  }, [selectedMethod])

  const setParam = (key, val) => setParams(p => ({ ...p, [key]: val }))

  const apply = async () => {
    if (!sessionId || !selectedMethod) return
    setApplying(true)
    setErr(null)
    try {
      const res = await api.applyMethod(sessionId, selectedMethod, params)
      setResult(res)
      handleResultReady(res)
    } catch (e) {
      setErr(e.message)
    } finally {
      setApplying(false)
    }
  }

  if (!selectedMethod) {
    return (
      <div className="empty-state">
        <div className="icon">⌬</div>
        <h3>Yöntem Seçilmedi</h3>
        <p>Sol panelden bir yöntem seçin veya "Yöntem Önerileri" sekmesinden otomatik öneri alın.</p>
      </div>
    )
  }
  if (loading) return <div className="loading-row"><div className="spinner" /> Yöntem bilgisi alınıyor...</div>

  const COMPLEXITY_MAP = {
    low: { cls: 'badge-green',  label: 'Düsük' },
    medium: { cls: 'badge-yellow', label: 'Orta' },
    high: { cls: 'badge-red',   label: 'Yüksek' },
  }
  const cx = methodInfo ? (COMPLEXITY_MAP[methodInfo.complexity] || COMPLEXITY_MAP.medium) : null

  return (
    <div className="grid-2" style={{ alignItems: 'start' }}>
      {/* Left: method info + params */}
      <div>
        {methodInfo && (
          <div className="card mb-16">
            <div className="card-header">
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: 11,
                             background: '#f1f5f9', border: '1px solid var(--border)',
                             borderRadius: 2, padding: '2px 7px' }}>
                {selectedMethod}
              </span>
              <h2>{methodInfo.name_tr || methodInfo.id}</h2>
              {cx && <span className={`badge ${cx.cls} ml-auto`}>{cx.label}</span>}
            </div>
            <div className="card-body">
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: 10 }}>
                {methodInfo.description_tr || methodInfo.description || '—'}
              </p>
              {methodInfo.assumption && (
                <div className="alert alert-info" style={{ fontSize: 12 }}>
                  <strong>Varsayim:</strong> {methodInfo.assumption}
                </div>
              )}

              {/* ── Matematiksel Detay (genişletilebilir) ── */}
              {methodInfo.math_detail && (
                <div style={{ marginTop: 12 }}>
                  <button
                    onClick={() => setMathOpen(o => !o)}
                    style={{
                      display: 'flex', alignItems: 'center', gap: 6,
                      background: 'none', border: '1px solid var(--border)',
                      borderRadius: 6, padding: '5px 12px', cursor: 'pointer',
                      fontSize: 12, color: 'var(--text-secondary)',
                      fontWeight: 600, width: '100%', justifyContent: 'space-between'
                    }}
                  >
                    <span>📐 Matematiksel Detay</span>
                    <span style={{ fontSize: 16 }}>{mathOpen ? '▲' : '▼'}</span>
                  </button>
                  {mathOpen && (
                    <div style={{
                      border: '1px solid var(--border)', borderTop: 'none',
                      borderRadius: '0 0 6px 6px', padding: '14px 16px',
                      background: '#f8fafc', fontSize: 13
                    }}>
                      <MathText text={methodInfo.math_detail} />
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        )}

        {methodInfo?.param_schema?.length > 0 && (
          <div className="card">
            <div className="card-header"><h2>Parametreler</h2></div>
            <div className="card-body">
              {methodInfo.param_schema.map(s => (
                <ParamField key={s.key} schema={s} value={params[s.key]} onChange={setParam} />
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Right: run + result */}
      <div>
        <div className="card mb-16">
          <div className="card-header"><h2>Uygula</h2></div>
          <div className="card-body">
            <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 14 }}>
              Seçili yöntemi mevcut veri üzerine uygular ve sonucu kaydeder.
            </p>
            <button className="btn btn-primary"
                    onClick={apply}
                    disabled={applying || !dataInfo}
                    style={{ width: '100%', justifyContent: 'center' }}>
              {applying
                ? <><div className="spinner" style={{ borderTopColor: '#fff' }} /> Uygulanıyor...</>
                : 'Yöntemi Uygula'}
            </button>
            {!dataInfo && (
              <div className="alert alert-info mt-16" style={{ fontSize: 12 }}>
                Yöntemi uygulamak için önce sol panelden veri yükleyin.
              </div>
            )}
            {err && <div className="alert alert-error mt-16">{err}</div>}
          </div>
        </div>

        {result && (
          <div className="card">
            <div className="card-header">
              <h2>Sonuç</h2>
              <span className="badge badge-green ml-auto">Başarili</span>
            </div>
            <div className="card-body">
              <div className="metrics-row" style={{ gridTemplateColumns: '1fr 1fr' }}>
                <div className="metric success">
                  <div className="metric-label">Doldurulan Hücre</div>
                  <div className="metric-value">{result.total_filled?.toLocaleString()}</div>
                </div>
                <div className={`metric ${result.remaining_missing > 0 ? 'warning' : 'success'}`}>
                  <div className="metric-label">Kalan Eksik</div>
                  <div className="metric-value">{result.remaining_missing?.toLocaleString()}</div>
                </div>
              </div>
              <div className="divider" />
              <div style={{ display: 'flex', gap: 8 }}>
                <button className="btn btn-outline btn-sm" onClick={() => setActiveView('results')}>
                  Sonuçları Gör
                </button>
                <button className="btn btn-outline btn-sm" onClick={() => setActiveView('export')}>
                  Dışa Aktar
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
