import { useEffect, useState } from 'react'

/**
 * Loads the two static JSON files export_summary.py and geo.py produce,
 * from /public/data (summary.json, attackers.json).
 */
export function useDashboardData() {
  const [state, setState] = useState({
    summary: null,
    attackers: null,
    loading: true,
    error: null,
  })

  useEffect(() => {
    let cancelled = false

    Promise.all([
      fetch('/data/summary.json').then((r) => {
        if (!r.ok) throw new Error(`summary.json: ${r.status}`)
        return r.json()
      }),
      fetch('/data/attackers.json').then((r) => {
        if (!r.ok) throw new Error(`attackers.json: ${r.status}`)
        return r.json()
      }),
    ])
      .then(([summary, attackers]) => {
        if (!cancelled) setState({ summary, attackers, loading: false, error: null })
      })
      .catch((error) => {
        if (!cancelled) setState({ summary: null, attackers: null, loading: false, error })
      })

    return () => {
      cancelled = true
    }
  }, [])

  return state
}
