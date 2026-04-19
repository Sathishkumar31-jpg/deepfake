import { useState, useEffect } from 'react'
import axios from 'axios'
import { 
  File, Image as ImageIcon, Film, Music, FileText, 
  ChevronRight, ChevronDown, Search, Filter, 
  LayoutGrid, List, Clock, ShieldCheck, ShieldX, 
  MoreVertical, Download, ExternalLink, Trash2
} from 'lucide-react'
import styles from './FileManager.module.css'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const TYPE_ICONS = {
  image: ImageIcon,
  video: Film,
  audio: Music,
  text: FileText,
  unknown: File
}

export default function FileManager() {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all') // all, image, video, audio, text, image-ai, image-real
  const [search, setSearch] = useState('')
  const [viewMode, setViewMode] = useState('grid') // grid, list
  const [isPictureExpanded, setIsPictureExpanded] = useState(true)

  useEffect(() => {
    fetchHistory()
  }, [])

  const fetchHistory = async () => {
    setLoading(true)
    try {
      const res = await axios.get(`${API}/history?limit=100`)
      setData(res.data.items || [])
    } catch (e) {
      console.error("Failed to fetch history:", e)
    } finally {
      setLoading(false)
    }
  }

  const filteredData = data.filter(item => {
    const matchesSearch = item.filename?.toLowerCase().includes(search.toLowerCase()) || 
                          item.type?.toLowerCase().includes(search.toLowerCase())
    
    if (filter === 'all') return matchesSearch
    if (filter === 'image') return item.type === 'image' && matchesSearch
    if (filter === 'image-ai') return item.type === 'image' && item.result === 'Fake' && matchesSearch
    if (filter === 'image-real') return item.type === 'image' && item.result === 'Real' && matchesSearch
    if (filter === 'video') return item.type === 'video' && matchesSearch
    if (filter === 'audio') return item.type === 'audio' && matchesSearch
    if (filter === 'text') return item.type === 'text' && matchesSearch
    
    return matchesSearch
  })

  const stats = {
    total: data.length,
    ai: data.filter(i => i.result === 'Fake').length,
    real: data.filter(i => i.result === 'Real').length
  }

  const getTimeAgo = (ts) => {
    const d = Date.now() / 1000 - ts
    if (d < 60) return 'Just now'
    if (d < 3600) return `${Math.round(d/60)}m ago`
    if (d < 86400) return `${Math.round(d/3600)}h ago`
    return `${Math.round(d/86400)}d ago`
  }

  return (
    <div className={styles.fileManager}>
      {/* Sidebar */}
      <aside className={styles.sidebar}>
        <div className={styles.sidebarHeader}>
          <h3>Library</h3>
        </div>
        
        <nav className={styles.nav}>
          <button 
            className={`${styles.navItem} ${filter === 'all' ? styles.active : ''}`}
            onClick={() => setFilter('all')}
          >
            <LayoutGrid size={18} />
            <span>All Analyses</span>
            <span className={styles.count}>{stats.total}</span>
          </button>

          <div className={styles.navGroup}>
            <button 
              className={`${styles.navItem} ${filter.startsWith('image') ? styles.active : ''}`}
              onClick={() => {
                setFilter('image')
                setIsPictureExpanded(!isPictureExpanded)
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flex: 1 }}>
                <ImageIcon size={18} />
                <span>Pictures</span>
              </div>
              {isPictureExpanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
            </button>
            
            {isPictureExpanded && (
              <div className={styles.subNav}>
                <button 
                  className={`${styles.subNavItem} ${filter === 'image-ai' ? styles.subActive : ''}`}
                  onClick={() => setFilter('image-ai')}
                >
                  <div className={styles.dot} style={{ background: 'var(--clr-fake)' }} />
                  <span>AI Content</span>
                </button>
                <button 
                  className={`${styles.subNavItem} ${filter === 'image-real' ? styles.subActive : ''}`}
                  onClick={() => setFilter('image-real')}
                >
                  <div className={styles.dot} style={{ background: 'var(--clr-real)' }} />
                  <span>Original Image</span>
                </button>
              </div>
            )}
          </div>

          <button 
            className={`${styles.navItem} ${filter === 'video' ? styles.active : ''}`}
            onClick={() => setFilter('video')}
          >
            <Film size={18} />
            <span>Videos</span>
          </button>

          <button 
            className={`${styles.navItem} ${filter === 'audio' ? styles.active : ''}`}
            onClick={() => setFilter('audio')}
          >
            <Music size={18} />
            <span>Audio</span>
          </button>

          <button 
            className={`${styles.navItem} ${filter === 'text' ? styles.active : ''}`}
            onClick={() => setFilter('text')}
          >
            <FileText size={18} />
            <span>Text Scan</span>
          </button>
        </nav>

        <div className={styles.sidebarFooter}>
          <div className={styles.storageCard}>
            <div className={styles.storageInfo}>
              <span>Analysis Capacity</span>
              <span>{stats.total}/500</span>
            </div>
            <div className={styles.progressBar}>
              <div className={styles.progressFill} style={{ width: `${(stats.total/500)*100}%` }} />
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className={styles.main}>
        <header className={styles.mainHeader}>
          <div className={styles.searchBar}>
            <Search size={18} className={styles.searchIcon} />
            <input 
              type="text" 
              placeholder="Search by filename or type..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          
          <div className={styles.actions}>
            <div className={styles.viewToggle}>
              <button 
                className={viewMode === 'grid' ? styles.activeToggle : ''} 
                onClick={() => setViewMode('grid')}
              >
                <LayoutGrid size={16} />
              </button>
              <button 
                className={viewMode === 'list' ? styles.activeToggle : ''} 
                onClick={() => setViewMode('list')}
              >
                <List size={16} />
              </button>
            </div>
            <button className={styles.btnRefresh} onClick={fetchHistory}>
              <Filter size={16} /> Filter
            </button>
          </div>
        </header>

        <div className={styles.content}>
          <div className={styles.contentHeader}>
            <h2>{filter === 'all' ? 'All Recent Files' : filter.replace('-', ' ')}</h2>
            <span className={styles.resultsCount}>{filteredData.length} items found</span>
          </div>

          {loading ? (
            <div className={styles.loadingState}>
              <div className="spinner" />
              <p>Scanning directory...</p>
            </div>
          ) : filteredData.length === 0 ? (
            <div className={styles.emptyState}>
              <File size={48} color="var(--clr-text-muted)" />
              <p>No results found for this category.</p>
            </div>
          ) : viewMode === 'grid' ? (
            <div className={styles.grid}>
              {filteredData.map((item, index) => {
                const Icon = TYPE_ICONS[item.type] || File
                const isFake = item.result === 'Fake'
                return (
                  <div key={index} className={styles.fileCard}>
                    <div className={styles.filePreview}>
                      <Icon size={40} className={styles.fileIcon} />
                      <div className={`${styles.statusBadge} ${isFake ? styles.fake : styles.real}`}>
                        {isFake ? <ShieldX size={12} /> : <ShieldCheck size={12} />}
                        {isFake ? 'AI' : 'Original'}
                      </div>
                    </div>
                    <div className={styles.fileInfo}>
                      <p className={styles.fileName}>{item.filename?.substring(0, 24) || 'Unnamed File'}</p>
                      <div className={styles.fileMeta}>
                        <span>{item.type.toUpperCase()}</span>
                        <span>•</span>
                        <span>{getTimeAgo(item.timestamp)}</span>
                      </div>
                      <div className={styles.scoreRow}>
                        <div className={styles.miniProgress}>
                          <div 
                            className={styles.miniFill} 
                            style={{ 
                              width: `${item.confidence}%`,
                              background: isFake ? 'var(--clr-fake)' : 'var(--clr-real)' 
                            }} 
                          />
                        </div>
                        <span className={isFake ? styles.textFake : styles.textReal}>{Math.round(item.confidence)}%</span>
                      </div>
                    </div>
                    <button className={styles.cardMenu}><MoreVertical size={16} /></button>
                  </div>
                )
              })}
            </div>
          ) : (
            <div className={styles.list}>
              <table className={styles.table}>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Type</th>
                    <th>Verdict</th>
                    <th>Confidence</th>
                    <th>Date</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {filteredData.map((item, index) => {
                    const Icon = TYPE_ICONS[item.type] || File
                    const isFake = item.result === 'Fake'
                    return (
                      <tr key={index} className={styles.tableRow}>
                        <td>
                          <div className={styles.listName}>
                            <Icon size={18} color="var(--clr-text-dim)" />
                            <span>{item.filename || 'Unnamed'}</span>
                          </div>
                        </td>
                        <td><span className={styles.typeTag}>{item.type}</span></td>
                        <td>
                          <span className={`${styles.verdictTag} ${isFake ? styles.vFake : styles.vReal}`}>
                            {isFake ? 'AI Content' : 'Original Image'}
                          </span>
                        </td>
                        <td>
                          <div className={styles.scoreGroup}>
                            <div className={styles.miniProgress} style={{ width: 60 }}>
                              <div 
                                className={styles.miniFill} 
                                style={{ 
                                  width: `${item.confidence}%`,
                                  background: isFake ? 'var(--clr-fake)' : 'var(--clr-real)' 
                                }} 
                              />
                            </div>
                            <span>{Math.round(item.confidence)}%</span>
                          </div>
                        </td>
                        <td>{getTimeAgo(item.timestamp)}</td>
                        <td>
                          <div className={styles.rowActions}>
                            <button title="View"><ExternalLink size={14} /></button>
                            <button title="Download"><Download size={14} /></button>
                            <button title="Delete" className={styles.textFake}><Trash2 size={14} /></button>
                          </div>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  )
}
