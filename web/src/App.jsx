import { useEffect, useState } from 'react'
import { usePomodoro } from './usePomodoro.js'
import { loadSettings, saveSettings, PHASE_META, fmtClock } from './domain.js'
import Timer from './screens/Timer.jsx'
import Stats from './screens/Stats.jsx'
import Settings from './screens/Settings.jsx'

const TABS = [
  { id: 'foco', label: 'Foco', icon: 'M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm0 18a8 8 0 1 1 8-8 8 8 0 0 1-8 8zm1-13h-2v6l5 3 1-1.7-4-2.3z' },
  { id: 'stats', label: 'Estatísticas', icon: 'M4 20V10M10 20V4M16 20v-7M22 20H2' },
  { id: 'config', label: 'Config', icon: 'M12 8a4 4 0 1 0 4 4 4 4 0 0 0-4-4zm9 4a7 7 0 0 0-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 0 0-2-1.2L16 2H8l-.5 2.6a7 7 0 0 0-2 1.2l-2.4-1-2 3.4 2 1.6A7 7 0 0 0 3 12a7 7 0 0 0 .1 1.2l-2 1.6 2 3.4 2.4-1a7 7 0 0 0 2 1.2L8 22h8l.5-2.6a7 7 0 0 0 2-1.2l2.4 1 2-3.4-2-1.6A7 7 0 0 0 21 12z' },
]

export default function App() {
  const [tab, setTab] = useState('foco')
  const [settings, setSettings] = useState(loadSettings)
  const pomo = usePomodoro(settings)

  const updateSettings = (s) => { setSettings(s); saveSettings(s) }

  // Título da aba do navegador = relógio quando rodando.
  useEffect(() => {
    document.title = pomo.running
      ? `${fmtClock(pomo.remaining)} · ${PHASE_META[pomo.phase].label}`
      : 'Pomodoro Foco'
  }, [pomo.remaining, pomo.running, pomo.phase])

  return (
    <div className="app">
      {tab === 'foco' && <Timer pomo={pomo} settings={settings} />}
      {tab === 'stats' && <Stats stats={pomo.stats} settings={settings} />}
      {tab === 'config' && <Settings settings={settings} onChange={updateSettings} />}

      <nav className="tabbar">
        {TABS.map((t) => (
          <button key={t.id} className={`tab${tab === t.id ? ' active' : ''}`} onClick={() => setTab(t.id)}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d={t.icon} />
            </svg>
            {t.label}
          </button>
        ))}
      </nav>
    </div>
  )
}
