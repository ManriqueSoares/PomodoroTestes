import { useState } from 'react'
import Bars from '../components/Bars.jsx'
import Heatmap from '../components/Heatmap.jsx'
import { dateKey, fmtDuration } from '../domain.js'

const DOW = 'DSTQQSS' // dom seg ter qua qui sex sáb

function lastNDays(n) {
  const out = []
  for (let i = n - 1; i >= 0; i--) {
    const d = new Date(); d.setDate(d.getDate() - i); out.push(d)
  }
  return out
}

function streakDays(stats, goalSec) {
  let s = 0
  const d = new Date()
  // Permite começar por ontem se hoje ainda não bateu a meta.
  if ((stats[dateKey(d)] || 0) < goalSec) d.setDate(d.getDate() - 1)
  while ((stats[dateKey(d)] || 0) >= goalSec) { s++; d.setDate(d.getDate() - 1) }
  return s
}

export default function Stats({ stats, settings }) {
  const [view, setView] = useState('semana')
  const goalSec = settings.dailyGoalMin * 60
  const today = stats[dateKey()] || 0
  const week7 = lastNDays(7).reduce((a, d) => a + (stats[dateKey(d)] || 0), 0)

  const weekData = lastNDays(7).map((d) => ({
    key: dateKey(d), label: DOW[d.getDay()], sec: stats[dateKey(d)] || 0,
  }))

  const now = new Date()
  const daysInMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate()
  const monthData = Array.from({ length: daysInMonth }, (_, i) => {
    const d = new Date(now.getFullYear(), now.getMonth(), i + 1)
    const day = i + 1
    return { key: dateKey(d), label: day % 5 === 1 ? String(day) : '', sec: stats[dateKey(d)] || 0 }
  })

  return (
    <div className="screen">
      <div className="screen-title">Estatísticas</div>
      <div className="screen-sub">Seu tempo de foco ao longo do tempo.</div>

      <div className="card">
        <div className="stat-row">
          <div className="stat">
            <div className="n tnum">{fmtDuration(today)}</div>
            <div className="l">Hoje · meta {fmtDuration(goalSec)}</div>
          </div>
          <div className="stat">
            <div className="n tnum">{fmtDuration(week7)}</div>
            <div className="l">Últimos 7 dias</div>
          </div>
          <div className="stat">
            <div className="n tnum">{streakDays(stats, goalSec)}<small> d</small></div>
            <div className="l">Sequência na meta</div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="seg">
          {['semana', 'mês', 'ano'].map((v) => (
            <button key={v} className={view === v ? 'active' : ''} onClick={() => setView(v)}>
              {v[0].toUpperCase() + v.slice(1)}
            </button>
          ))}
        </div>
        {view === 'semana' && <Bars data={weekData} goalSec={goalSec} />}
        {view === 'mês' && <Bars data={monthData} goalSec={goalSec} />}
        {view === 'ano' && <Heatmap stats={stats} goalSec={goalSec} />}
      </div>
    </div>
  )
}
