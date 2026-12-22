// Modelo de domínio do Pomodoro — funções puras + persistência (localStorage).
// Espelha flet/domain.py. Ver DESIGN.md.

export const DEFAULT_SETTINGS = {
  focusMin: 25,
  shortBreakMin: 5,
  longBreakMin: 15,
  cyclesUntilLong: 4,
  dailyGoalMin: 180,
}

export const PHASE = { FOCUS: 'focus', SHORT: 'short', LONG: 'long' }

export const PHASE_META = {
  focus: { label: 'Foco', color: '#4C8DFF' },
  short: { label: 'Intervalo', color: '#2BD4A8' },
  long: { label: 'Intervalo longo', color: '#8B7CF6' },
}

// Rampa azul sequencial do heatmap (nível 0..4).
export const HEAT = ['#19212E', '#173A5A', '#1E5E96', '#2E84CE', '#57A6F0']

export function phaseDurationSec(phase, s) {
  if (phase === PHASE.FOCUS) return s.focusMin * 60
  if (phase === PHASE.SHORT) return s.shortBreakMin * 60
  return s.longBreakMin * 60
}

// Próxima fase ao terminar `phase`. `completedFocus` = total de focos já concluídos.
export function nextPhase(phase, completedFocus, s) {
  if (phase !== PHASE.FOCUS) return PHASE.FOCUS
  return completedFocus % s.cyclesUntilLong === 0 ? PHASE.LONG : PHASE.SHORT
}

export function levelFor(sec, goalSec) {
  if (!sec) return 0
  const r = sec / goalSec
  if (r >= 1) return 4
  if (r >= 0.66) return 3
  if (r >= 0.33) return 2
  return 1
}

export function dateKey(d = new Date()) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

export const fmtClock = (sec) => {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

// "2h20" / "45min" a partir de segundos.
export function fmtDuration(sec) {
  const m = Math.round(sec / 60)
  if (m < 60) return `${m}min`
  const h = Math.floor(m / 60)
  const r = m % 60
  return r ? `${h}h${String(r).padStart(2, '0')}` : `${h}h`
}

// --- persistência ---
const K_SETTINGS = 'pomo.settings'
const K_STATS = 'pomo.stats'

export function loadSettings() {
  try {
    return { ...DEFAULT_SETTINGS, ...JSON.parse(localStorage.getItem(K_SETTINGS) || '{}') }
  } catch {
    return { ...DEFAULT_SETTINGS }
  }
}
export const saveSettings = (s) => localStorage.setItem(K_SETTINGS, JSON.stringify(s))

export function loadStats() {
  try {
    return JSON.parse(localStorage.getItem(K_STATS) || '{}')
  } catch {
    return {}
  }
}
export const saveStats = (st) => localStorage.setItem(K_STATS, JSON.stringify(st))
