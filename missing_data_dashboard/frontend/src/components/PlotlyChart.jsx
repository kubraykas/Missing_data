import { useEffect, useRef } from 'react'

export default function PlotlyChart({ figureJson, height }) {
  const ref = useRef()
  const id  = useRef('plot-' + Math.random().toString(36).slice(2))

  useEffect(() => {
    if (!figureJson) return
    let fig
    try { fig = typeof figureJson === 'string' ? JSON.parse(figureJson) : figureJson }
    catch { return }

    if (!window.Plotly) {
      import('plotly.js-dist-min').then(Plotly => {
        window.Plotly = Plotly.default || Plotly
        render(window.Plotly, fig)
      })
    } else {
      render(window.Plotly, fig)
    }

    function render(Plotly, fig) {
      const layout = {
        ...fig.layout,
        autosize: true,
        height: height || fig.layout?.height || 320,
        margin: fig.layout?.margin || { l: 50, r: 20, t: 40, b: 50 },
        paper_bgcolor: 'white',
        font: { family: 'Roboto, sans-serif', size: 12 },
      }
      Plotly.react(ref.current, fig.data || [], layout, {
        responsive: true,
        displayModeBar: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['sendDataToCloud', 'autoScale2d', 'hoverClosestCartesian',
                                  'hoverCompareCartesian', 'toggleSpikelines'],
      })
    }

    return () => {
      if (window.Plotly && ref.current) {
        try { window.Plotly.purge(ref.current) } catch {}
      }
    }
  }, [figureJson, height])

  return <div ref={ref} style={{ width: '100%' }} />
}
