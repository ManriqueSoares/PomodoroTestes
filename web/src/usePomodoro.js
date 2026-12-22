import { useEffect, useReducer, useRef, useState } from 'react'
import {
  PHASE, phaseDurationSec, nextPhase, dateKey, loadStats, saveStats,
} from './domain'

// Motor do timer. Estado mutável em ref + 1s de setInterval; força render a cada tick.
// Acumula 1s em stats[hoje] por segundo de foco rodando. Ver DESIGN.md.
export function usePomodoro(settings) {
  const [, force] = useReducer((x) => x + 1, 0)
  const [stats, setStats] = useState(loadStats)
  const eng = useRef(null)
  const settingsRef = useRef(settings)
  settingsRef.current = settings

  if (eng.current === null) {
    eng.current = { phase: PHASE.FOCUS, remaining: phaseDurationSec(PHASE.FOCUS, settings), running: false, completedFocus: 0 }
  }

  useEffect(() => { saveStats(stats) }, [stats])

  // Ao mudar settings com o timer parado, re-sincroniza a duração da fase atual.
  useEffect(() => {
    const e = eng.current
    if (!e.running) { e.remaining = phaseDurationSec(e.phase, settings); force() }
  }, [settings])

  useEffect(() => {
    const id = setInterval(() => {
      const e = eng.current
      if (!e.running) return
      if (e.phase === PHASE.FOCUS) {
        const k = dateKey()
        setStats((s) => ({ ...s, [k]: (s[k] || 0) + 1 }))
      }
      e.remaining -= 1
      if (e.remaining <= 0) {
        if (e.phase === PHASE.FOCUS) e.completedFocus += 1
        const np = nextPhase(e.phase, e.completedFocus, settingsRef.current)
        e.phase = np
        e.remaining = phaseDurationSec(np, settingsRef.current)
      }
      force()
    }, 1000)
    return () => clearInterval(id)
  }, [])

  const e = eng.current
  const advance = () => {
    if (e.phase === PHASE.FOCUS) e.completedFocus += 1
    const np = nextPhase(e.phase, e.completedFocus, settingsRef.current)
    e.phase = np
    e.remaining = phaseDurationSec(np, settingsRef.current)
    force()
  }

  return {
    phase: e.phase,
    remaining: e.remaining,
    running: e.running,
    completedFocus: e.completedFocus,
    duration: phaseDurationSec(e.phase, settingsRef.current),
    todaySec: stats[dateKey()] || 0,
    stats,
    toggle: () => { e.running = !e.running; force() },
    reset: () => { e.running = false; e.remaining = phaseDurationSec(e.phase, settingsRef.current); force() },
    skip: advance,
  }
}
