import { useEffect, useState } from 'react'
import { useApp } from '../context'
import * as api from '../api'

function MechanismBadge({ mechanism }) {
  const map = {
    'MCAR':      'badge-green',
    'MAR / MNAR':'badge-yellow',
    'Belirsiz':  'badge-gray',
  }
  return <span className={`badge ${map[mechanism] || 'badge-gray'}`}>{mechanism}</span>
}

function PriorityBadge({ p }) {
  if (p === 1) return <span className="badge badge-green">Yüksek</span>
  if (p === 2) return <span className="badge badge-yellow">Orta</span>
  return <span className="badge badge-gray">Düsük</span>
}

export default function RecommendView() {
  const { sessionId, dataInfo, setSelectedMethod, setActiveView } = useApp()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState(null)

  useEffect(() => {
    if (!sessionId || !dataInfo) return
    setLoading(true)
    setErr(null)
    api.getProfile(sessionId)
      .then(setData)
      .catch(e => setErr(e.message))
      .finally(() => setLoading(false))
  }, [sessionId, dataInfo])

  if (!dataInfo) {
    return (
      <div className="empty-state">
        <div className="icon">◈</div>
        <h3>Veri Yüklenmedi</h3>
        <p>Önce sol panelden veri yükleyin; otomatik analiz yapılacaktır.</p>
      </div>
    )
  }
  if (loading) return <div className="loading-row"><div className="spinner" /> Profil analiz ediliyor...</div>
  if (err) return <div className="alert alert-error">{err}</div>
  if (!data) return null

  const { profile, mechanism, mcar, recommendations } = data
  const flags = [
    { key: 'has_time_structure',  label: 'Zaman Yapisi' },
    { key: 'has_latent_structure',label: 'Gizli Faktör' },
    { key: 'has_outliers',        label: 'Aykiri Deger' },
    { key: 'has_censoring_hint',  label: 'Sansür' },
    { key: 'is_multivariate',     label: 'Cok Degiskenli' },
    { key: 'n_categorical',       label: 'Kategorik Sutun', isCount: true },
  ]

  const selectRec = (id) => {
    setSelectedMethod(id)
    setActiveView('apply')
  }

  return (
    <div>
      {/* Metrics */}
      <div className="metrics-row mb-16">
        <div className="metric">
          <div className="metric-label">Satir</div>
          <div className="metric-value">{profile.n_rows?.toLocaleString()}</div>
        </div>
        <div className="metric">
          <div className="metric-label">Sutun</div>
          <div className="metric-value">{profile.n_cols}</div>
        </div>
        <div className={`metric ${profile.overall_missing_pct > 30 ? 'danger' : profile.overall_missing_pct > 10 ? 'warning' : 'success'}`}>
          <div className="metric-label">Toplam Eksiklik</div>
          <div className="metric-value">{profile.overall_missing_pct?.toFixed(1)}%</div>
          <div className="metric-sub">{profile.total_missing} hücre</div>
        </div>
        <div className={`metric ${profile.max_col_missing_pct > 50 ? 'danger' : profile.max_col_missing_pct > 20 ? 'warning' : ''}`}>
          <div className="metric-label">Max Sutun Eksiklik</div>
          <div className="metric-value">{profile.max_col_missing_pct?.toFixed(1)}%</div>
        </div>
      </div>

      {/* Feature flags */}
      <div className="flags-row mb-16">
        {flags.map(f => {
          const val = profile[f.key]
          const on  = f.isCount ? val > 0 : !!val
          return (
            <span key={f.key} className={`flag ${on ? 'on' : 'off'}`}>
              {on ? '✓' : '—'} {f.label}{f.isCount && val > 0 ? ` (${val})` : ''}
            </span>
          )
        })}
      </div>

      <div className="grid-2 mb-16">
        {/* MCAR test */}
        <div className="card">
          <div className="card-header">
            <h2>Little MCAR Testi</h2>
            <MechanismBadge mechanism={mechanism} />
          </div>
          <div className="card-body">
            {mcar?.error
              ? <div className="alert alert-warning">{mcar.error}</div>
              : mcar?.p_value != null
                ? <>
                    <div style={{ marginBottom: 8 }}>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: 13 }}>
                        χ² = {mcar.chi2?.toFixed(3)} &nbsp;·&nbsp; df = {mcar.df} &nbsp;·&nbsp; p = {mcar.p_value?.toFixed(4)}
                      </span>
                    </div>
                    <div className="alert alert-info" style={{ marginBottom: 0 }}>
                      {mcar.p_value > 0.05
                        ? 'p > 0.05 → Veri MCAR olabilir. Basit yöntemler uygulanabilir.'
                        : 'p ≤ 0.05 → Veri MAR veya MNAR olabilir. Gelismis yöntemler önerilir.'}
                    </div>
                  </>
                : <div className="alert alert-warning">Test çalıştırılamadı.</div>
            }
          </div>
        </div>

        {/* Column table */}
        <div className="card">
          <div className="card-header">
            <h2>Sutun Bazli Eksiklik</h2>
            <span className="subtitle">Kritik &gt; 50%</span>
          </div>
          <div className="card-body" style={{ padding: 0 }}>
            <div className="tbl-wrap" style={{ maxHeight: 240, overflowY: 'auto', border: 'none' }}>
              <table>
                <thead>
                  <tr><th>Sutun</th><th>Eksiklik %</th><th></th></tr>
                </thead>
                <tbody>
                  {Object.entries(profile.per_col_missing || {})
                    .filter(([, v]) => v > 0)
                    .sort(([, a], [, b]) => b - a)
                    .map(([col, pct]) => {
                      const cls = pct > 50 ? 'danger' : pct > 30 ? 'warning' : pct > 10 ? '' : 'success'
                      return (
                        <tr key={col}>
                          <td style={{ fontWeight: 500 }}>{col}</td>
                          <td className="num" style={{ color: pct > 50 ? 'var(--danger)' : pct > 30 ? 'var(--warning)' : 'inherit' }}>
                            {pct.toFixed(1)}%
                          </td>
                          <td style={{ width: 80 }}>
                            <div className="progress-bar">
                              <div className={`progress-fill ${cls}`} style={{ width: `${Math.min(pct, 100)}%` }} />
                            </div>
                          </td>
                        </tr>
                      )
                    })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      {/* Recommendations */}
      <div className="card">
        <div className="card-header">
          <h2>Önerilen Yöntemler</h2>
          <span className="subtitle">{recommendations?.length} öneri</span>
        </div>
        <div className="card-body">
          {(recommendations || []).length === 0
            ? <div className="alert alert-info">Veri profiline göre öneri üretilemedi.</div>
            : (recommendations || []).map(r => (
              <div key={r.id} className="rec-row" onClick={() => selectRec(r.id)}>
                  <span className={`priority-${r.oncelik}`}>{['', 'P1', 'P2', 'P3'][r.oncelik]}</span>
                  <PriorityBadge p={r.oncelik} />
                  <div style={{ minWidth: 0 }}>
                    <div className="rec-name">{r.name}</div>
                    <div className="rec-reason">{r.gerekce}</div>
                  </div>
                  <button className="btn btn-ghost btn-sm" style={{ flexShrink: 0 }}>Seç →</button>
                </div>
              ))}
        </div>
      </div>
    </div>
  )
}
