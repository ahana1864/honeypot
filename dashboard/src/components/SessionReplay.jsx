import { useState } from 'react'

function formatDuration(ms) {
  const totalSeconds = Math.round(ms / 1000)
  const minutes = Math.floor(totalSeconds / 60)
  const seconds = totalSeconds % 60
  return minutes > 0 ? `${minutes}m ${seconds}s` : `${seconds}s`
}

export function SessionReplay({ sessions }) {
  const [selectedId, setSelectedId] = useState(sessions[0]?.session ?? null)
  const selected = sessions.find((s) => s.session === selectedId) ?? null

  return (
    <div className="grid grid-cols-1 border border-line md:grid-cols-[260px_1fr]">
      <div className="thin-scroll max-h-[440px] overflow-y-auto border-line md:border-r">
        {sessions.map((s) => (
          <button
            key={s.session}
            onClick={() => setSelectedId(s.session)}
            className={`block w-full border-b border-line/60 px-4 py-3 text-left transition-colors last:border-0 ${
              s.session === selectedId ? 'bg-accent/10' : 'hover:bg-ink/5'
            }`}
          >
            <p className="font-mono text-sm text-ink">{s.srcIp}</p>
            <p className="text-xs text-ink-faint">
              {formatDuration(s.durationMs)} &middot; {s.commands.length} cmds
            </p>
          </button>
        ))}
      </div>

      <div className="thin-scroll max-h-[440px] overflow-y-auto p-5">
        {!selected && <p className="text-sm text-ink-faint">Select a session to replay it.</p>}
        {selected && (
          <div>
            <div className="mb-4 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-ink-dim">
              <span className="font-mono text-ink">{selected.srcIp}</span>
              <span>{new Date(selected.startTime).toLocaleString()}</span>
              <span>{formatDuration(selected.durationMs)}</span>
              {selected.username && (
                <span>
                  login:{' '}
                  <span className="font-mono text-ink">
                    {selected.username}/{selected.password}
                  </span>{' '}
                  <span className={selected.loginSuccess ? 'text-accent' : 'text-danger'}>
                    {selected.loginSuccess ? 'success' : 'failed'}
                  </span>
                </span>
              )}
            </div>

            {selected.commands.length === 0 ? (
              <p className="font-mono text-sm text-ink-faint">
                (no commands typed -- attacker connected and stayed idle)
              </p>
            ) : (
              <pre className="whitespace-pre-wrap font-mono text-sm leading-relaxed text-ink">
                {selected.commands.map((c, i) => (
                  <div key={i}>
                    <span className="text-ink-faint">$ </span>
                    {c.input}
                  </div>
                ))}
              </pre>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
