const ROWS = [
  { key: 'days', label: 'Days covered' },
  { key: 'connections', label: 'Connections' },
  { key: 'connectionsPerDay', label: 'Connections / day' },
  { key: 'loginSuccesses', label: 'Successful logins' },
  { key: 'loginFailures', label: 'Failed logins' },
  { key: 'loginSuccessRatePct', label: 'Login success rate', suffix: '%' },
  { key: 'sessionsWithCommands', label: 'Sessions with commands' },
  { key: 'avgCommandsPerSession', label: 'Avg commands / session' },
  { key: 'realDownloads', label: 'Real downloads (with URL)' },
  { key: 'fileUploads', label: 'File uploads' },
]

function formatValue(value, suffix) {
  if (typeof value !== 'number') return value
  return suffix ? `${value}${suffix}` : value.toLocaleString()
}

export function BeforeAfter({ beforeAfter }) {
  const { before, after, cutoff } = beforeAfter

  return (
    <div className="border border-line p-5">
      <h3 className="text-sm text-ink-dim">Before vs. after hardening</h3>
      <p className="mb-4 text-xs text-ink-faint">
        Cutoff {cutoff} UTC &mdash; restricted to 4 accepted passwords, host renamed{' '}
        <span className="text-ink-dim">web-prod-01</span>
      </p>
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="text-xs text-ink-faint">
            <th className="border-b border-line pb-2 font-normal">Metric</th>
            <th className="border-b border-line pb-2 text-right font-normal">Before</th>
            <th className="border-b border-line pb-2 text-right font-normal">After</th>
          </tr>
        </thead>
        <tbody>
          {ROWS.map(({ key, label, suffix }) => (
            <tr key={key} className="border-b border-line/60 last:border-0">
              <td className="py-2 pr-2 text-ink-dim">{label}</td>
              <td className="tabular py-2 text-right text-ink-dim">
                {formatValue(before[key], suffix)}
              </td>
              <td className="tabular py-2 text-right text-ink">{formatValue(after[key], suffix)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
