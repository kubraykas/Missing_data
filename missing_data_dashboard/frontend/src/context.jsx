import { createContext, useContext, useState, useCallback } from 'react'
import * as api from './api'

const Ctx = createContext(null)

export function AppProvider({ children }) {
  const [sessionId, setSessionId] = useState(null)
  const [dataInfo, setDataInfo]   = useState(null)
  const [hasResult, setHasResult] = useState(false)
  const [resultInfo, setResultInfo] = useState(null)
  const [selectedMethod, setSelectedMethod] = useState(null)
  const [activeView, setActiveView] = useState('data')
  const [error, setError] = useState(null)
  const [loadVersion, setLoadVersion] = useState(0)

  const ensureSession = useCallback(async () => {
    if (sessionId) {
      // Backend yeniden başlamış olabilir — session hâlâ var mı kontrol et
      const alive = await api.pingSession(sessionId)
      if (alive) return sessionId
      // Eski session geçersiz, yenisini oluştur
    }
    const { session_id } = await api.createSession()
    setSessionId(session_id)
    return session_id
  }, [sessionId])

  const handleDataLoaded = useCallback((info) => {
    setDataInfo(info)
    setHasResult(false)
    setResultInfo(null)
    setSelectedMethod(null)
    setActiveView('data')
    setError(null)
    setLoadVersion(v => v + 1)
  }, [])

  const handleResultReady = useCallback((info) => {
    setHasResult(true)
    setResultInfo(info)
  }, [])

  return (
    <Ctx.Provider value={{
      sessionId, setSessionId,
      dataInfo, setDataInfo,
      hasResult, setHasResult,
      resultInfo, setResultInfo,
      selectedMethod, setSelectedMethod,
      activeView, setActiveView,
      error, setError,
      loadVersion,
      ensureSession,
      handleDataLoaded,
      handleResultReady,
    }}>
      {children}
    </Ctx.Provider>
  )
}

export function useApp() {
  return useContext(Ctx)
}
