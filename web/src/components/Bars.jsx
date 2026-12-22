import { fmtDuration } from '../domain.js'

// Barras de foco por dia. data: [{ key, label, sec }]. Linha tracejada = meta.
export default function Bars({ data, goalSec }) {
  const max = Math.max(goalSec, ...data.map((d) => d.sec), 1)
  const goalTop = 100 - (goalSec / max) * 100
  return (
    <div className="goal-line">
      <div className="line" style={{ top: `${goalTop}%` }} title={`Meta ${fmtDuration(goalSec)}`} />
      <div className="bars">
        {data.map((d) => (
          <div className="col" key={d.key}>
            <div
              className={`fill${d.sec >= goalSec && d.sec > 0 ? ' met' : ''}`}
              style={{ height: `${(d.sec / max) * 100}%` }}
              title={`${d.label}: ${fmtDuration(d.sec)}`}
            />
            <span className="xl">{d.label}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
