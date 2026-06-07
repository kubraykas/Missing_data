import { useEffect, useState } from 'react'
import { useApp } from './context'
import Sidebar from './components/Sidebar'
import DataView from './views/DataView'
import PrepView from './views/PrepView'
import RecommendView from './views/RecommendView'
import ApplyView from './views/ApplyView'
import ResultsView from './views/ResultsView'
import ExportView from './views/ExportView'
import * as api from './api'

const TABS = [
  { id: 'data',     label: 'Veri Önizleme' },
  { id: 'prep',     label: 'Ön İşleme' },
  { id: 'recommend',label: 'Yöntem Önerileri' },
  { id: 'apply',    label: 'Yöntem Uygula' },
  { id: 'results',  label: 'Sonuçlar' },
  { id: 'export',   label: 'Dışa Aktar' },
]

export default function App() {
  const { activeView, setActiveView, error, setError } = useApp()
  const [methods, setMethods] = useState([])

  useEffect(() => {
    let attempts = 0
    const load = () => {
      api.listMethods()
        .then(list => { if (list?.length) setMethods(list) })
        .catch(() => {
          if (attempts < 10) {
            attempts++
            setTimeout(load, 2000)
          }
        })
    }
    load()
  }, [])

  const view = activeView

  return (
    <div className="layout">
      <Sidebar methods={methods} />
      <div className="main">
        {/* Topbar */}
        <nav className="topbar">
          {TABS.map(t => (
            <button
              key={t.id}
              className={`tab-btn${view === t.id ? ' active' : ''}`}
              onClick={() => setActiveView(t.id)}
            >
              {t.label}
            </button>
          ))}
        </nav>

        {/* Content */}
        <div className="content">
          {error && (
            <div className="alert alert-error mb-16"
                 style={{ cursor: 'pointer' }}
                 onClick={() => setError(null)}>
              {error} <span style={{ marginLeft: 8, opacity: 0.6 }}>✕</span>
            </div>
          )}
          {view === 'data'      && <DataView />}
          {view === 'prep'      && <PrepView />}
          {view === 'recommend' && <RecommendView />}
          {view === 'apply'     && <ApplyView />}
          {view === 'results'   && <ResultsView />}
          {view === 'export'    && <ExportView />}
        </div>
      </div>
    </div>
  )
}
