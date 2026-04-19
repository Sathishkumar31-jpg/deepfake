import { useLocation, useNavigate } from 'react-router-dom'
import { RadialBarChart, RadialBar, ResponsiveContainer, Tooltip, BarChart, Bar, XAxis, YAxis, CartesianGrid, Legend } from 'recharts'
import { ShieldCheck, ShieldX, AlertCircle, ArrowLeft, UploadCloud, Info, Activity } from 'lucide-react'
import styles from './Result.module.css'

export default function Result() {
  const { state } = useLocation()
  const navigate  = useNavigate()

  if (!state?.result) {
    return (
      <div className={styles.page}>
        <div className="container" style={{ textAlign: 'center', paddingTop: 80 }}>
          <AlertCircle size={48} color="var(--clr-warn)" />
          <h2 style={{ marginTop: 16 }}>No Result Found</h2>
          <p style={{ color: 'var(--clr-text-dim)', margin: '12px 0 24px' }}>
            Please upload content first.
          </p>
          <button className="btn btn-primary" onClick={() => navigate('/upload')}>
            <UploadCloud size={16} /> Go to Upload
          </button>
        </div>
      </div>
    )
  }

  const { result } = state
  const isFake = result.result === 'Fake'
  const conf   = Math.round(result.confidence)

  // Deep analysis data with fallbacks
  const aiPct = result.ai_percentage ?? 0
  const realPct = result.real_percentage ?? 0
  const fakePct = result.fake_percentage ?? 0
  const analysisTextContent = result.analysis || result.reason || "Analysis complete"

  // Bar chart data for AI vs Real vs Fake
  const analysisChartData = [
    { category: 'Detection Metrics', AI: aiPct, Real: realPct, Fake: fakePct }
  ]

  // Individual percentage bars
  const percentageData = [
    { name: 'AI Content', value: aiPct, color: '#f59e0b' },
    { name: 'Real/Authentic', value: realPct, color: '#10b981' },
    { name: 'Fake/Synthetic', value: fakePct, color: '#ef4444' }
  ]

  const chartData = [{ name: 'Confidence', value: conf, fill: isFake ? '#ef4444' : '#22c55e' }]

  return (
    <div className={styles.page}>
      <div className="container">
        {/* Back */}
        <button className="btn btn-outline" style={{ marginBottom: 32 }} onClick={() => navigate('/upload')}>
          <ArrowLeft size={16} /> New Analysis
        </button>

        <div className={styles.grid}>
          {/* Verdict Card */}
          <div className={`card ${styles.verdictCard} ${isFake ? styles.fakeCard : styles.realCard}`}>
            <div className={styles.verdictIcon}>
              {isFake
                ? <ShieldX size={48} color="var(--clr-fake)" />
                : <ShieldCheck size={48} color="var(--clr-real)" />
              }
            </div>
            <span className={`badge ${isFake ? 'badge-fake' : 'badge-real'}`} style={{ fontSize: '0.9rem', padding: '8px 20px' }}>
              {isFake ? '⚠ FAKE DETECTED' : '✓ AUTHENTIC'}
            </span>
            <h2 className={styles.verdictText} style={{ color: isFake ? 'var(--clr-fake)' : 'var(--clr-real)' }}>
              {result.result}
            </h2>
            <p className={styles.contentType}>
              {(state.filename || 'Content').substring(0, 40)} · {result.type?.toUpperCase()}
            </p>
          </div>

          {/* Confidence Gauge */}
          <div className={`card ${styles.gaugeCard}`}>
            <h3 className={styles.cardTitle}>Confidence Score</h3>
            <div style={{ width: '100%', height: 200 }}>
              <ResponsiveContainer>
                <RadialBarChart cx="50%" cy="60%" innerRadius="60%" outerRadius="100%" data={chartData} startAngle={180} endAngle={0}>
                  <RadialBar dataKey="value" cornerRadius={8} background={{ fill: 'var(--clr-surface-2)' }} />
                  <Tooltip formatter={(v) => [`${v}%`, 'Confidence']} contentStyle={{ background: 'var(--clr-surface)', border: '1px solid var(--clr-border)', borderRadius: 8 }} />
                </RadialBarChart>
              </ResponsiveContainer>
            </div>
            <div style={{ textAlign: 'center', marginTop: -20 }}>
              <span style={{
                fontSize: '3rem', fontWeight: 900,
                color: isFake ? 'var(--clr-fake)' : 'var(--clr-real)'
              }}>{conf}%</span>
              <p style={{ color: 'var(--clr-text-muted)', fontSize: '0.85rem' }}>model confidence</p>
            </div>
          </div>

          {/* Deep Analysis - AI vs Real vs Fake */}
          <div className={`card ${styles.analysisCard}`}>
            <h3 className={styles.cardTitle}><Activity size={16} /> Deep Analysis Breakdown</h3>
            
            {/* Bar Chart */}
            <div style={{ width: '100%', height: 250, marginBottom: 20 }}>
              <ResponsiveContainer>
                <BarChart data={analysisChartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--clr-border)" />
                  <XAxis dataKey="category" stroke="var(--clr-text-muted)" />
                  <YAxis stroke="var(--clr-text-muted)" label={{ value: 'Percentage (%)', angle: -90, position: 'insideLeft' }} />
                  <Tooltip 
                    formatter={(v) => [`${v.toFixed(1)}%`, '']}
                    contentStyle={{ background: 'var(--clr-surface)', border: '1px solid var(--clr-border)', borderRadius: 8 }}
                  />
                  <Legend />
                  <Bar dataKey="AI" fill="#f59e0b" radius={[8, 8, 0, 0]} />
                  <Bar dataKey="Real" fill="#10b981" radius={[8, 8, 0, 0]} />
                  <Bar dataKey="Fake" fill="#ef4444" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            
            {/* Percentage Breakdown Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12 }}>
              {percentageData.map((item) => (
                <div key={item.name} style={{
                  background: 'var(--clr-surface-2)',
                  padding: '12px',
                  borderRadius: '8px',
                  textAlign: 'center',
                  borderLeft: `4px solid ${item.color}`
                }}>
                  <div style={{
                    fontSize: '1.8rem',
                    fontWeight: 'bold',
                    color: item.color,
                    marginBottom: '4px'
                  }}>
                    {item.value.toFixed(1)}%
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--clr-text-muted)' }}>
                    {item.name}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Reason / XAI & Deep Analysis */}
          <div className={`card ${styles.reasonCard}`}>
            <h3 className={styles.cardTitle}><Info size={16} /> Analysis & Reasoning</h3>
            <p className={styles.reasonText}>{analysisTextContent}</p>
            <div className={styles.confBar}>
              <div className="progress-bar" style={{ marginTop: 16 }}>
                <div className="progress-fill" style={{
                  width: `${conf}%`,
                  background: isFake ? 'var(--grad-fake)' : 'var(--grad-real)'
                }} />
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 6, fontSize: '0.8rem', color: 'var(--clr-text-muted)' }}>
                <span>0%</span><span>{conf}% confidence</span><span>100%</span>
              </div>
            </div>
          </div>

          {/* Details */}
          {result.details && Object.keys(result.details).length > 0 && (
            <div className={`card ${styles.detailsCard}`}>
              <h3 className={styles.cardTitle}>Analysis Details</h3>
              <div className={styles.detailsGrid}>
                {Object.entries(result.details).map(([key, val]) => {
                  if (key === 'scores' || key === 'features' || key === 'per_frame_summary') return null
                  return (
                    <div key={key} className={styles.detailItem}>
                      <span className={styles.detailKey}>{key.replace(/_/g, ' ')}</span>
                      <span className={styles.detailVal}>{String(val)}</span>
                    </div>
                  )
                })}
              </div>

              {/* Feature scores if available */}
              {(result.details.scores || result.details.features) && (
                <div style={{ marginTop: 20 }}>
                  <h4 style={{ fontSize: '0.9rem', color: 'var(--clr-text-dim)', marginBottom: 12 }}>Feature Analysis</h4>
                  {Object.entries(result.details.scores || result.details.features || {}).map(([k, v]) => (
                    <div key={k} style={{ marginBottom: 10 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: 4 }}>
                        <span style={{ color: 'var(--clr-text-dim)' }}>{k.replace(/_/g, ' ')}</span>
                        <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--clr-primary)' }}>{(Number(v) * 100).toFixed(1)}%</span>
                      </div>
                      <div className="progress-bar" style={{ height: 6 }}>
                        <div className="progress-fill" style={{
                          width: `${Math.min(100, Math.abs(Number(v)) * 100)}%`,
                          background: 'var(--grad-primary)'
                        }} />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Actions */}
        <div style={{ display: 'flex', gap: 16, marginTop: 32, flexWrap: 'wrap' }}>
          <button className="btn btn-primary" onClick={() => navigate('/upload')}>
            <UploadCloud size={16} /> Analyze Another
          </button>
          <button className="btn btn-outline" onClick={() => navigate('/dashboard')}>
            View History
          </button>
        </div>
      </div>
    </div>
  )
}
