import { NavLink } from 'react-router-dom'
import { Shield, Eye, UploadCloud, LayoutDashboard, FolderOpen } from 'lucide-react'

export default function Navbar() {
  return (
    <nav className="navbar">
      <NavLink to="/" className="logo">
        <span style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Shield size={22} color="var(--clr-primary)" />
          <span className="gradient-text">TruthLens AI</span>
        </span>
      </NavLink>

      <ul className="nav-links">
        <li>
          <NavLink to="/" end className={({isActive}) => isActive ? 'active' : ''}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Eye size={15} /> Home
            </span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/upload" className={({isActive}) => isActive ? 'active' : ''}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <UploadCloud size={15} /> Detect
            </span>
          </NavLink>
        </li>
        <li>
          <NavLink to="/dashboard" className={({isActive}) => isActive ? 'active' : ''}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <LayoutDashboard size={15} /> Dashboard
            </span>
          </NavLink>
        </li>
      </ul>
    </nav>
  )
}
