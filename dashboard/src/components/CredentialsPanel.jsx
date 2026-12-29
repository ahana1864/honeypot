import { useState } from 'react'
import { TopBarChart } from './TopBarChart'

const TABS = [
  { key: 'passwords', label: 'Passwords' },
  { key: 'usernames', label: 'Usernames' },
  { key: 'pairs', label: 'Username / password pairs' },
]

export function CredentialsPanel({ topPasswords, topUsernames, topCredentialPairs }) {
  const [tab, setTab] = useState('passwords')
  const data = { passwords: topPasswords, usernames: topUsernames, pairs: topCredentialPairs }[tab]

  return (
    <div className="border border-line p-5">
      <div className="mb-1 flex flex-wrap items-baseline gap-x-6 gap-y-2">
        <h3 className="text-sm text-ink-dim">Top 10, attempted credentials</h3>
        <div className="flex gap-4">
          {TABS.map((t) => (
            <button
              key={t.key}
              onClick={() => setTab(t.key)}
              className={`text-sm transition-colors ${
                tab === t.key ? 'text-accent' : 'text-ink-faint hover:text-ink-dim'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>
      <TopBarChart data={data} />
    </div>
  )
}
