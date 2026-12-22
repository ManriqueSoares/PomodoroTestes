import Ring from '../components/Ring.jsx'
import { PHASE, PHASE_META, fmtClock, fmtDuration } from '../domain.js'

export default function Timer({ pomo, settings }) {
  const meta = PHASE_META[pomo.phase]
  const progress = 1 - pomo.remaining / pomo.duration
  const goalSec = settings.dailyGoalMin * 60
  const goalPct = Math.min(100, (pomo.todaySec / goalSec) * 100)

  // Pontos do ciclo: quantos focos já feitos na "rodada" atual até o intervalo longo.
  const inRound = pomo.completedFocus % settings.cyclesUntilLong
  const done = pomo.phase === PHASE.FOCUS ? inRound : (inRound || (pomo.completedFocus ? settings.cyclesUntilLong : 0))

  const primaryClass = pomo.phase === PHASE.SHORT ? 'break' : pomo.phase === PHASE.LONG ? 'long' : ''

  return (
    <div className="screen" style={{ display: 'flex', flexDirection: 'column' }}>
      <div className="timer-wrap">
        <div className="phase-pill" style={{ marginBottom: 26 }}>
          <span className="phase-dot" style={{ background: meta.color }} />
          {meta.label}
        </div>

        <Ring progress={progress} color={meta.color} time={fmtClock(pomo.remaining)} />

        <div className="cycle-dots">
          {Array.from({ length: settings.cyclesUntilLong }).map((_, i) => (
            <span key={i} className={i < done ? 'on' : ''} />
          ))}
        </div>

        <div className="controls">
          <button className="btn icon" onClick={pomo.reset} aria-label="Reiniciar">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="1 4 1 10 7 10" />
              <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10" />
            </svg>
          </button>
          <button className={`btn primary ${primaryClass}`} onClick={pomo.toggle}>
            {pomo.running
              ? <><Icon path="M8 5h3v14H8zM13 5h3v14h-3z" solid /> Pausar</>
              : <><Icon path="M8 5v14l11-7z" solid /> Iniciar</>}
          </button>
          <button className="btn icon" onClick={pomo.skip} aria-label="Pular fase">
            <Icon path="M6 18l8.5-6L6 6v12zM16 6h2v12h-2z" solid />
          </button>
        </div>
      </div>

      <div className="card">
        <div className="goal">
          <b className="tnum">{fmtDuration(pomo.todaySec)}</b>
          <small>meta {fmtDuration(goalSec)}</small>
        </div>
        <div className="track"><i style={{ width: `${goalPct}%` }} /></div>
      </div>
    </div>
  )
}

function Icon({ path, solid }) {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill={solid ? 'currentColor' : 'none'} stroke={solid ? 'none' : 'currentColor'} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d={path} />
    </svg>
  )
}
