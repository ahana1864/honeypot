import { useMemo, useState } from 'react'

const TABS = [
  { key: 'countries', label: 'Top countries' },
  { key: 'networks', label: 'Top networks (ASN)' },
]

function aggregate(attackers, keyFn) {
  const byKey = new Map()
  for (const a of attackers) {
    const key = keyFn(a)
    if (!key) continue
    const entry = byKey.get(key) ?? { key, connections: 0, ips: 0 }
    entry.connections += a.connections
    entry.ips += 1
    byKey.set(key, entry)
  }
  return [...byKey.values()].sort((a, b) => b.connections - a.connections).slice(0, 10)
}

export function CountriesTable({ attackers }) {
  const [tab, setTab] = useState('countries')

  const countries = useMemo(() => aggregate(attackers, (a) => a.country), [attackers])
  const networks = useMemo(() => aggregate(attackers, (a) => a.asn), [attackers])
  const rows = tab === 'countries' ? countries : networks

  return (
    <div className="border border-line p-5">
      <div className="mb-4 flex flex-wrap gap-x-6 gap-y-2">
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
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="text-xs text-ink-faint">
            <th className="border-b border-line pb-2 font-normal">
              {tab === 'countries' ? 'Country' : 'Network'}
            </th>
            <th className="border-b border-line pb-2 text-right font-normal">Attacker IPs</th>
            <th className="border-b border-line pb-2 text-right font-normal">Connections</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.key} className="border-b border-line/60 last:border-0">
              <td className="py-2 pr-2 text-ink">{row.key}</td>
              <td className="tabular py-2 text-right text-ink-dim">{row.ips}</td>
              <td className="tabular py-2 text-right text-ink-dim">
                {row.connections.toLocaleString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
