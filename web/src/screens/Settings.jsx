import { fmtDuration } from '../domain.js'

const FIELDS = [
  { key: 'focusMin', label: 'Concentração', hint: 'Duração do foco', min: 5, max: 90, step: 5, unit: 'min' },
  { key: 'shortBreakMin', label: 'Intervalo', hint: 'Pausa curta', min: 1, max: 30, step: 1, unit: 'min' },
  { key: 'longBreakMin', label: 'Intervalo longo', hint: 'Pausa longa', min: 5, max: 45, step: 5, unit: 'min' },
  { key: 'cyclesUntilLong', label: 'Ciclos p/ longo', hint: 'Focos até o intervalo longo', min: 2, max: 8, step: 1, unit: '' },
  { key: 'dailyGoalMin', label: 'Meta diária', hint: 'Tempo de foco por dia', min: 30, max: 600, step: 15, unit: 'goal' },
]

export default function Settings({ settings, onChange }) {
  const set = (key, v) => onChange({ ...settings, [key]: v })
  return (
    <div className="screen">
      <div className="screen-title">Configurações</div>
      <div className="screen-sub">Ajuste o seu ciclo de Pomodoro.</div>
      <div className="card">
        {FIELDS.map((f) => {
          const v = settings[f.key]
          const show = f.unit === 'goal' ? fmtDuration(v * 60) : `${v}${f.unit ? ' ' + f.unit : ''}`
          return (
            <div className="field" key={f.key}>
              <div className="k">{f.label}<small>{f.hint}</small></div>
              <div className="stepper">
                <button onClick={() => set(f.key, Math.max(f.min, v - f.step))} aria-label="menos">−</button>
                <span className="val tnum">{show}</span>
                <button onClick={() => set(f.key, Math.min(f.max, v + f.step))} aria-label="mais">+</button>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
