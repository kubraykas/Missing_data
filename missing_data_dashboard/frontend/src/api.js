const BASE = '/api'

async function req(path, opts = {}) {
  const res = await fetch(BASE + path, opts)
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || res.statusText)
  }
  return res
}

export async function createSession() {
  const r = await req('/session', { method: 'POST' })
  return r.json()
}

export async function pingSession(sid) {
  try {
    const r = await fetch(`${BASE}/session/${sid}`)
    return r.ok
  } catch {
    return false
  }
}

export async function uploadFile(sid, file) {
  const fd = new FormData()
  fd.append('file', file)
  const r = await req(`/session/${sid}/upload`, { method: 'POST', body: fd })
  return r.json()
}

export async function loadDemo(sid, name) {
  const r = await req(`/session/${sid}/demo/${name}`)
  return r.json()
}

export async function getPreview(sid, n = 50) {
  const r = await req(`/session/${sid}/preview?n=${n}`)
  return r.json()
}

export async function getMissingStats(sid) {
  const r = await req(`/session/${sid}/missing-stats`)
  return r.json()
}

export async function getMissingBarChart(sid) {
  const r = await req(`/session/${sid}/charts/missing-bar`)
  return r.json()
}

export async function getMissingMatrixChart(sid) {
  const r = await req(`/session/${sid}/charts/missing-matrix`)
  return r.json()
}

export async function getMissingHeatmapChart(sid) {
  const r = await req(`/session/${sid}/charts/missing-heatmap`)
  return r.json()
}

export async function getDataCorrelationChart(sid) {
  const r = await req(`/session/${sid}/charts/data-correlation`)
  return r.json()
}

export async function getProfile(sid) {
  const r = await req(`/session/${sid}/profile`)
  return r.json()
}

export async function listMethods() {
  const r = await req('/methods')
  return r.json()
}

export async function getMethod(mid) {
  const r = await req(`/methods/${mid}`)
  return r.json()
}

export async function applyMethod(sid, mid, params = {}) {
  const r = await req(`/session/${sid}/apply/${mid}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ params }),
  })
  return r.json()
}

export async function getResultPreview(sid) {
  const r = await req(`/session/${sid}/result/preview`)
  return r.json()
}

export async function getResultInfo(sid) {
  const r = await req(`/session/${sid}/result/info`)
  return r.json()
}

export async function getDistributionCharts(sid) {
  const r = await req(`/session/${sid}/result/charts/distributions`)
  return r.json()
}

export async function getCorrelationChart(sid) {
  const r = await req(`/session/${sid}/result/charts/correlation`)
  return r.json()
}

export function exportUrl(sid, type) {
  return `${BASE}/session/${sid}/export/${type}`
}

export async function getColumnStats(sid) {
  const r = await req(`/session/${sid}/column-stats`)
  return r.json()
}

export async function preprocess(sid, steps) {
  const r = await req(`/session/${sid}/preprocess`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ steps }),
  })
  return r.json()
}

export function exportPrepUrl(sid, type) {
  return `${BASE}/session/${sid}/export/prep/${type}`
}
