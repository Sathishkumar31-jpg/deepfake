import { useState, useEffect } from 'react'
import axios from 'axios'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from 'recharts'
import { Image, Film, Music, FileText, RefreshCw, Clock, ShieldCheck, ShieldX } from 'lucide-react'
import styles from './Dashboard.module.css'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const TYPE_ICONS = { image: Image, video: Film, audio: Music, text: FileText }
const PIE_COLORS = { Real: '#22c55e', Fake: '#ef4444' }

function timeAgo(ts) {
  const d = Date.now() / 1000 - ts
  if (d < 60)    return `${Math.round(d)}s ago`
  if (d < 3600)  return `${Math.round(d/60)}m ago`
  if (d < 86400) return `${Math.round(d/3600)}h ago`
  return `${Math.round(d/86400)}d ago`
}

export default function Dashboard() {
  const [data, setData]       = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError]     = useState('')

  const fetchData = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await axios.get(`${API}/history?limit=100`)
      setData(res.data)
    } catch (e) {
      setError('Cannot connect to backend. Make sure FastAPI is running on port 8000.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  if (loading) return (
    <div className={styles.page}>
      <div className="container" style={{ textAlign: 'center', paddingTop: 80 }}>
        <div className="spinner" style={{ margin: '0 auto 16px' }} />
        <p style={{ color: 'var(--clr-text-dim)' }}>Loading dashboard…</p>
      </div>
    </div>
  )

  if (error) return (
    <div className={styles.page}>
      <div className="container" style={{ textAlign: 'center', paddingTop: 80 }}>
        <p style={{ color: 'var(--clr-fake)', marginBottom: 16 }}>{error}</p>
        <button className="btn btn-outline" onClick={fetchData}><RefreshCw size={14} /> Retry</button>
      </div>
    </div>
  )

  const stats = data?.stats || {}
  const items = data?.items || []

  // Bar chart: type distribution
  const typeCounts = items.reduce((acc, item) => {
    acc[item.type] = (acc[item.type] || 0) + 1
    return acc
  }, {})
  const barData = Object.entries(typeCounts).map(([type, count]) => ({ type, count }))

  // Pie chart: real vs fake
  const pieData = [
    { name: 'Real', value: stats.real || 0 },
    { name: 'Fake', value: stats.fake || 0 },
  ]

  return (
    <div className={styles.page}>
      <div className="container">
        <div className={styles.header}>
          <div>
            <h1>Detection <span className="gradient-text">Dashboard</span></h1>
            <p>{stats.total || 0} total analyses performed</p>
          </div>
          <button className="btn btn-outline" onClick={fetchData}>
            <RefreshCw size={14} /> Refresh
          </button>
        </div>

        {/* Stat cards */}
        <div className={styles.statCards}>
          <div className={`card ${styles.statCard}`}>
            <span className={styles.statIcon}><ShieldCheck size={24} color="var(--clr-real)" /></span>
            <span className={styles.statNum} style={{ color: 'var(--clr-real)' }}>{stats.real || 0}</span>
            <span className={styles.statLbl}>Authentic</span>
          </div>
          <div className={`card ${styles.statCard}`}>
            <span className={styles.statIcon}><ShieldX size={24} color="var(--clr-fake)" /></span>
            <span className={styles.statNum} style={{ color: 'var(--clr-fake)' }}>{stats.fake || 0}</span>
            <span className={styles.statLbl}>Fake Detected</span>
          </div>
          <div className={`card ${styles.statCard}`}>
            <span className={styles.statIcon} style={{ fontSize: '1.5rem' }}>📊</span>
            <span className={styles.statNum} style={{ color: 'var(--clr-primary)' }}>
              {stats.total ? Math.round((stats.fake / stats.total) * 100) : 0}%
            </span>
            <span className={styles.statLbl}>Fake Rate</span>
          </div>
          <div className={`card ${styles.statCard}`}>
            <span className={styles.statIcon} style={{ fontSize: '1.5rem' }}>🔍</span>
            <span className={styles.statNum} style={{ color: 'var(--clr-accent-2)' }}>{stats.total || 0}</span>
            <span className={styles.statLbl}>Total Scans</span>
          </div>
        </div>

        {/* Charts */}
        {items.length > 0 && (
          <div className={styles.charts}>
            <div className={`card ${styles.chartCard}`}>
              <h3 className={styles.chartTitle}>Scans by Content Type</h3>
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={barData}>
                  <XAxis dataKey="type" tick={{ fill: 'var(--clr-text-dim)', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: 'var(--clr-text-dim)', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ background: 'var(--clr-surface)', border: '1px solid var(--clr-border)', borderRadius: 8, color: 'var(--clr-text)' }} />
                  <Bar dataKey="count" fill="url(#barGrad)" radius={[6,6,0,0]} />
                  <defs>
                    <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#00d4ff" />
                      <stop offset="100%" stopColor="#7c3aed" />
                    </linearGradient>
                  </defs>
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className={`card ${styles.chartCard}`}>
              <h3 className={styles.chartTitle}>Real vs Fake Distribution</h3>
              <ResponsiveContainer width="100%" height={200}>
                <PieChart>
                  <Pie data={pieData} cx="50%" cy="50%" outerRadius={80} dataKey="value" label={({name,percent}) => `${name} ${(percent*100).toFixed(0)}%`} labelLine={false}>
                    {pieData.map((entry) => (
                      <Cell key={entry.name} fill={PIE_COLORS[entry.name]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ background: 'var(--clr-surface)', border: '1px solid var(--clr-border)', borderRadius: 8 }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* History table */}
        <div className={`card ${styles.historyCard}`}>
          <h3 className={styles.chartTitle}>Recent Analysis History</h3>
          {items.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '40px', color: 'var(--clr-text-muted)' }}>
              <p>No analyses yet. <a href="/upload" style={{ color: 'var(--clr-primary)' }}>Upload content</a> to get started.</p>
            </div>
          ) : (
            <div className={styles.tableWrapper}>
              <table className={styles.table}>
                <thead>
                  <tr>
                    <th>File</th><th>Type</th><th>Result</th><th>AI Score</th><th>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((item, i) => {
                    const Icon = TYPE_ICONS[item.type] || FileText
                    const isFake = item.result === 'Fake'
                    return (
                      <tr key={i} className={styles.tableRow}>
                        <td>
                          <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <Icon size={14} color="var(--clr-text-muted)" />
                            {(item.filename || 'Unknown').substring(0, 30)}
                          </span>
                        </td>
                        <td><span className="badge badge-warn">{item.type}</span></td>
                        <td>
                          <span className={`badge ${isFake ? 'badge-fake' : 'badge-real'}`}>
                            {isFake ? '⚠ Fake' : '✓ Real'}
                          </span>
                        </td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <div className="progress-bar" style={{ width: 80, height: 6 }}>
                              <div className="progress-fill" style={{
                                width: `${item.ai_percentage ?? (isFake ? item.confidence : 100 - item.confidence)}%`,
                                background: isFake ? 'var(--clr-fake)' : 'success'
                              }} />
                            </div>
                            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', color: isFake ? 'var(--clr-fake)' : 'var(--clr-real)' }}>
                              {(item.ai_percentage ?? (isFake ? item.confidence : 100 - item.confidence)).toFixed(1)}%
                            </span>
                          </div>
                        </td>
                        <td>
                          <span style={{ display: 'flex', alignItems: 'center', gap: 4, color: 'var(--clr-text-muted)', fontSize: '0.82rem' }}>
                            <Clock size={12} />{timeAgo(item.timestamp)}
                          </span>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
