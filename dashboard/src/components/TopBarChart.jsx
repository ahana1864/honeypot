import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

export function TopBarChart({ data, color = '#d99a4e' }) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data} layout="vertical" margin={{ top: 0, right: 16, bottom: 0, left: 0 }}>
        <CartesianGrid strokeDasharray="2 4" stroke="#27251f" horizontal={false} />
        <XAxis type="number" stroke="#5c5a54" fontSize={11} tickLine={false} />
        <YAxis
          type="category"
          dataKey="value"
          stroke="#8c8a82"
          fontSize={12}
          width={110}
          tickLine={false}
          axisLine={false}
          tickFormatter={(v) => (v === '' ? '(empty)' : v)}
        />
        <Tooltip
          contentStyle={{ background: '#131210', border: '1px solid #27251f', fontSize: 12 }}
          labelFormatter={(v) => (v === '' ? '(empty)' : v)}
        />
        <Bar dataKey="count" fill={color} radius={[0, 2, 2, 0]} isAnimationActive={false} />
      </BarChart>
    </ResponsiveContainer>
  )
}
