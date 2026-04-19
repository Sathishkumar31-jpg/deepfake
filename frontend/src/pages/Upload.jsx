import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import {
  UploadCloud, Image as ImageIcon, Film, Music, FileText,
  X, Loader, AlertCircle, ChevronRight
} from 'lucide-react'
import styles from './Upload.module.css'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const TABS = [
  { id: 'image', label: 'Image',  icon: ImageIcon, accept: { 'image/*': ['.jpg','.jpeg','.png','.webp','.bmp'] }, endpoint: '/detect/image' },
  { id: 'video', label: 'Video',  icon: Film,      accept: { 'video/*': ['.mp4','.avi','.mov','.webm','.mkv'] }, endpoint: '/detect/video' },
  { id: 'audio', label: 'Audio',  icon: Music,     accept: { 'audio/*': ['.mp3','.wav','.ogg','.flac','.m4a'] }, endpoint: '/detect/audio' },
  { id: 'text',  label: 'Text',   icon: FileText,  accept: null, endpoint: '/detect/text' },
]

export default function Upload() {
  const [activeTab, setActiveTab] = useState('image')
  const [file, setFile]           = useState(null)
  const [text, setText]           = useState('')
  const [loading, setLoading]     = useState(false)
  const [error, setError]         = useState('')
  const [progress, setProgress]   = useState(0)
  const navigate = useNavigate()

  const tab = TABS.find(t => t.id === activeTab)

  const onDrop = useCallback((accepted) => {
    setError('')
    if (accepted[0]) setFile(accepted[0])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: tab.accept || {},
    multiple: false,
    disabled: activeTab === 'text',
  })

  const handleSubmit = async () => {
    setError('')
    setLoading(true)
    setProgress(0)

    try {
      let result
      
      if (activeTab === 'text') {
        if (!text.trim()) throw new Error('Please enter some text to analyze.')
        
        // First: Get initial detection
        const detectionRes = await axios.post(`${API}/detect/text`, { text, source: 'manual' })
        const initialResult = detectionRes.data
        setProgress(50)
        
        // Second: Get deep analysis with LLM
        try {
          const analysisRes = await axios.post(`${API}/analyze/deep`, {
            content: text,
            content_type: 'text',
            initial_result: initialResult.result,
            initial_confidence: initialResult.confidence,
            hard_ai_signal: initialResult.hard_ai_signal,
            filename: 'text_analysis',
            source: 'manual'
          })
          result = analysisRes.data
        } catch (analysisErr) {
          // Fallback: Use initial detection if deep analysis fails
          console.warn('Deep analysis failed, using initial result:', analysisErr)
          result = initialResult
        }
      } else {
        if (!file) throw new Error('Please select a file.')
        
        // Get detection only for image/audio/video
        const fd = new FormData()
        fd.append('file', file)
        const detectionRes = await axios.post(`${API}${tab.endpoint}`, fd, {
          headers: { 'Content-Type': 'multipart/form-data' },
          onUploadProgress: e => setProgress(Math.round((e.loaded / e.total) * 100)),
        })
        result = detectionRes.data
      }
      
      setProgress(100)
      navigate('/result', { state: { result, filename: file?.name || 'Text Input', type: activeTab } })
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Detection failed. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.page}>
      <div className="container">
        <div className={styles.header}>
          <h1>Content <span className="gradient-text">Analyzer</span></h1>
          <p>Upload any content and receive an AI-powered authenticity verdict.</p>
        </div>

        {/* Tabs */}
        <div className={styles.tabs}>
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`${styles.tab} ${activeTab === id ? styles.tabActive : ''}`}
              onClick={() => { setActiveTab(id); setFile(null); setError('') }}
            >
              <Icon size={16} />
              {label}
            </button>
          ))}
        </div>

        {/* Drop Zone / Text Area */}
        <div className={styles.uploadCard}>
          {activeTab === 'text' ? (
            <div className={styles.textArea}>
              <textarea
                placeholder="Paste or type the text you want to analyze for AI generation…"
                value={text}
                onChange={e => setText(e.target.value)}
                className={styles.textarea}
                rows={10}
              />
              <div className={styles.textMeta}>
                <span style={{ color: 'var(--clr-text-muted)', fontSize: '0.85rem' }}>
                  {text.length} characters
                </span>
                <span className="badge badge-warn">Min 20 · Max 50,000 chars</span>
              </div>
            </div>
          ) : (
            <div
              {...getRootProps()}
              className={`${styles.dropzone} ${isDragActive ? styles.dragActive : ''} ${file ? styles.hasFile : ''}`}
            >
              <input {...getInputProps()} />
              {file ? (
                <div className={styles.fileInfo}>
                  <tab.icon size={40} color="var(--clr-primary)" />
                  <p className={styles.fileName}>{file.name}</p>
                  <p className={styles.fileSize}>{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                  <button className="btn btn-outline" style={{ marginTop: 12 }} onClick={e => { e.stopPropagation(); setFile(null) }}>
                    <X size={14} /> Remove
                  </button>
                </div>
              ) : (
                <div className={styles.dropContent}>
                  <div className={styles.dropIcon}>
                    <UploadCloud size={40} color="var(--clr-primary)" />
                  </div>
                  <p className={styles.dropTitle}>
                    {isDragActive ? 'Drop it here!' : `Drag & drop your ${activeTab} file`}
                  </p>
                  <p className={styles.dropSub}>or click to browse</p>
                  <div style={{ marginTop: 16, display: 'flex', gap: 8, flexWrap: 'wrap', justifyContent: 'center' }}>
                    {Object.values(tab.accept || {}).flat().map(ext => (
                      <span key={ext} className="badge badge-warn">{ext}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Progress bar while uploading */}
          {loading && (
            <div style={{ marginTop: 16 }}>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${progress}%`, background: 'var(--grad-primary)' }} />
              </div>
              <p style={{ textAlign: 'center', color: 'var(--clr-text-dim)', marginTop: 8, fontSize: '0.85rem' }}>
                Analyzing… {progress}%
              </p>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className={styles.errorBox}>
              <AlertCircle size={16} /> {error}
            </div>
          )}

          {/* Submit */}
          <button
            className="btn btn-primary"
            style={{ width: '100%', justifyContent: 'center', marginTop: 20, padding: '16px', fontSize: '1rem' }}
            onClick={handleSubmit}
            disabled={loading}
            id="analyze-btn"
          >
            {loading ? (
              <><Loader size={18} className={styles.spin} /> Analyzing…</>
            ) : (
              <>Analyze {activeTab.charAt(0).toUpperCase() + activeTab.slice(1)} <ChevronRight size={18} /></>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}
