import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

export function DailyActivityChart({ data }) {
  return (
    <div className="border border-line p-5">
      <h3 className="mb-4 text-sm text-ink-dim">Connections &amp; commands, per day</h3>
      <ResponsiveContainer width="100%" height={240}>
        <LineChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid strokeDasharray="2 4" stroke="#27251f" vertical={false} />
          <XAxis dataKey="date" stroke="#5c5a54" fontSize={11} tickLine={false} />
          <YAxis stroke="#5c5a54" fontSize={11} tickLine={false} axisLine={false} />
          <Tooltip contentStyle={{ background: '#131210', border: '1px solid #27251f', fontSize: 12 }} />
          <Legend wrapperStyle={{ fontSize: 12, color: '#8c8a82' }} />
          <Line type="monotone" dataKey="connections" stroke="#6b6861" strokeWidth={2} dot={false} />
          <Line type="monotone" dataKey="commands" stroke="#d99a4e" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
