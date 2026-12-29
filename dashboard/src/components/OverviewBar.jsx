const FIELDS = [
  { key: 'connections', label: 'Connections' },
  { key: 'uniqueAttackerIps', label: 'Attacker IPs' },
  { key: 'loginAttempts', label: 'Login attempts' },
  { key: 'successfulLogins', label: 'Logins succeeded' },
  { key: 'commandsTyped', label: 'Commands typed' },
  { key: 'downloadAttempts', label: 'Download attempts' },
]

export function OverviewBar({ overview }) {
  return (
    <div className="flex flex-wrap gap-x-10 gap-y-4 border-b border-line pb-6">
      {FIELDS.map(({ key, label }) => (
        <div key={key}>
          <p className="text-sm text-ink-dim">{label}</p>
          <p className="tabular text-3xl text-ink">{(overview[key] ?? 0).toLocaleString()}</p>
        </div>
      ))}
    </div>
  )
}
