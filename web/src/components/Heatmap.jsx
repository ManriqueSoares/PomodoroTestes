import { HEAT, levelFor, dateKey, fmtDuration } from '../domain.js'

const MONTHS = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']

// Heatmap anual estilo GitHub, rampa azul. Colunas = semanas (dom→sáb).
export default function Heatmap({ stats, goalSec, year = new Date().getFullYear() }) {
  const start = new Date(year, 0, 1)
  start.setDate(start.getDate() - start.getDay())
  const end = new Date(year, 11, 31)

  const weeks = []
  const cur = new Date(start)
  while (cur <= end) {
    const week = []
    for (let i = 0; i < 7; i++) { week.push(new Date(cur)); cur.setDate(cur.getDate() + 1) }
    weeks.push(week)
  }

  return (
    <div>
      <div className="heat-months">
        {weeks.map((w, i) => {
          const first = w[0]
          const show = first.getFullYear() === year && first.getDate() <= 7
          return <span key={i} style={{ width: 13, minWidth: 13 }}>{show ? MONTHS[first.getMonth()] : ''}</span>
        })}
      </div>
      <div className="heat">
        {weeks.map((week, wi) => (
          <div className="week" key={wi}>
            {week.map((d, di) => {
              const inYear = d.getFullYear() === year
              if (!inYear) return <div className="cell" key={di} style={{ background: 'transparent' }} />
              const k = dateKey(d)
              const sec = stats[k] || 0
              const lvl = levelFor(sec, goalSec)
              return (
                <div
                  className="cell"
                  key={di}
                  style={{ background: HEAT[lvl] }}
                  title={`${k}: ${fmtDuration(sec)}`}
                />
              )
            })}
          </div>
        ))}
      </div>
      <div className="heat-legend">
        Menos
        {HEAT.map((c, i) => <span className="cell" key={i} style={{ background: c }} />)}
        Mais
      </div>
    </div>
  )
}
