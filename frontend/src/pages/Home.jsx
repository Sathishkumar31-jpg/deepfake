import { useNavigate } from 'react-router-dom'
import { Shield, Zap, Eye, Brain, Cpu, Globe, ArrowRight, CheckCircle } from 'lucide-react'
import styles from './Home.module.css'

const FEATURES = [
  { icon: Eye,   title: 'Image Detection',  desc: 'EfficientNet CNN analyzes facial inconsistencies & GAN artifacts in images.' },
  { icon: Cpu,   title: 'Video Analysis',   desc: 'Frame-by-frame deepfake detection with temporal consistency scoring.' },
  { icon: Zap,   title: 'Audio Forensics',  desc: 'Mel-spectrogram + MFCC analysis exposes voice cloning & TTS synthesis.' },
  { icon: Brain, title: 'Text Detection',   desc: 'Statistical fingerprinting + RoBERTa classifier identifies AI-written text.' },
  { icon: Globe, title: 'Chrome Extension', desc: 'Real-time social media scanning – flag fake content before you share it.' },
  { icon: Shield, title: 'Explainable AI',  desc: 'Every prediction comes with a confidence score and human-readable reason.' },
]

const STATS = [
  { label: 'Detection Accuracy', value: '96%' },
  { label: 'Avg Response Time',  value: '<2s' },
  { label: 'Content Types',      value: '4' },
  { label: 'XAI Reasons',       value: '20+' },
]

export default function Home() {
  const navigate = useNavigate()
  return (
    <div className={styles.page}>
      {/* Ambient blobs */}
      <div className={`blob ${styles.blob1}`} style={{ width: 600, height: 600, background: 'var(--clr-primary)', top: -200, left: -200 }} />
      <div className={`blob ${styles.blob2}`} style={{ width: 500, height: 500, background: 'var(--clr-accent)', top: 300, right: -200 }} />

      {/* Hero */}
      <section className={`grid-bg ${styles.hero}`}>
        <div className="container">
          <div className={styles.heroBadge}>
            <span className={`badge badge-real`}>✦ Live Detection Platform</span>
          </div>
          <h1 className={styles.heroTitle}>
            Detect Deepfakes<br />
            <span className="gradient-text">Before They Deceive</span>
          </h1>
          <p className={styles.heroSub}>
            TruthLens AI uses state-of-the-art machine learning to detect synthetic content across
            images, video, audio, and text — with full explainability in under 2 seconds.
          </p>
          <div className={styles.heroCtas}>
            <button className="btn btn-primary" onClick={() => navigate('/upload')}>
              Start Detection <ArrowRight size={18} />
            </button>
            <button className="btn btn-outline" onClick={() => navigate('/dashboard')}>
              View Dashboard
            </button>
          </div>

          {/* Stats row */}
          <div className={styles.statsRow}>
            {STATS.map(s => (
              <div key={s.label} className={styles.stat}>
                <span className={styles.statValue}>{s.value}</span>
                <span className={styles.statLabel}>{s.label}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className={styles.features}>
        <div className="container">
          <h2 className={styles.sectionTitle}>
            Multi-Modal <span className="gradient-text">Detection Engine</span>
          </h2>
          <p className={styles.sectionSub}>
            Every content type handled by a specialized AI model pipeline
          </p>
          <div className={styles.featureGrid}>
            {FEATURES.map(({ icon: Icon, title, desc }) => (
              <div key={title} className={`card ${styles.featureCard}`}>
                <div className={styles.featureIcon}>
                  <Icon size={24} color="var(--clr-primary)" />
                </div>
                <h3 className={styles.featureTitle}>{title}</h3>
                <p className={styles.featureDesc}>{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className={styles.howItWorks}>
        <div className="container">
          <h2 className={styles.sectionTitle}>How <span className="gradient-text">It Works</span></h2>
          <div className={styles.steps}>
            {[
              { n: '01', t: 'Upload Content',   d: 'Drag & drop or select any image, video, audio file, or paste text.' },
              { n: '02', t: 'AI Analysis',       d: 'Our pipeline extracts features and runs multi-model ensemble inference.' },
              { n: '03', t: 'Explainable Result', d: 'Get a Real/Fake verdict, confidence score, and plain-English reason.' },
            ].map(s => (
              <div key={s.n} className={styles.step}>
                <div className={styles.stepNum}>{s.n}</div>
                <h4>{s.t}</h4>
                <p>{s.d}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className={styles.ctaSection}>
        <div className="container">
          <div className={styles.ctaCard}>
            <h2>Ready to <span className="gradient-text">Verify Content?</span></h2>
            <p>Upload any file and get an AI-powered verdict in seconds.</p>
            <button className="btn btn-primary" onClick={() => navigate('/upload')}>
              Try TruthLens AI Free <ArrowRight size={18} />
            </button>
          </div>
        </div>
      </section>
    </div>
  )
}
