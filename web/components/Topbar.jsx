import { Plus, SidebarSimple } from '@phosphor-icons/react'
import Brand from '@/components/Brand'
import './Topbar.css'

export default function Topbar({ sidebarOpen, onToggle, onNew }) {
  return (
    <header className={sidebarOpen ? 'topbar topbar--sidebar-open' : 'topbar'}>
      <div className="topbar__left">
        <button className="topbar__button" type="button" onClick={onToggle} aria-label="Open sidebar">
          <SidebarSimple size={20} />
        </button>
        <Brand />
      </div>
      <button className="topbar__button" type="button" onClick={onNew} aria-label="New chat">
        <Plus size={20} />
      </button>
    </header>
  )
}
