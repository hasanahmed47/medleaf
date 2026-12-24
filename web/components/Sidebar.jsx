'use client'

import { AnimatePresence, motion } from 'framer-motion'
import { Plus, SidebarSimple, Trash } from '@phosphor-icons/react'
import Brand from '@/components/Brand'
import './Sidebar.css'

export default function Sidebar({ open, chats, activeId, onToggle, onNew, onSelect, onDelete }) {
  return (
    <aside className={open ? 'sidebar sidebar--open' : 'sidebar'} aria-label="Chat history">
      <div className="sidebar__top">
        <Brand />
        <button className="sidebar__toggle" type="button" onClick={onToggle} aria-label="Close sidebar">
          <SidebarSimple size={20} />
        </button>
      </div>

      <button className="sidebar__new" type="button" onClick={onNew}>
        <span className="sidebar__plus">
          <Plus size={14} weight="bold" />
        </span>
        New chat
      </button>

      <nav className="sidebar__recents">
        {chats.length > 0 && <p className="sidebar__heading">Recents</p>}
        <ul className="sidebar__list">
          <AnimatePresence initial={false}>
            {chats.map((chat) => (
              <motion.li
                key={chat.id}
                className={chat.id === activeId ? 'sidebar__row sidebar__row--active' : 'sidebar__row'}
                layout
                initial={{ opacity: 0, y: -6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, x: -14 }}
                transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
              >
                <button className="sidebar__item" type="button" onClick={() => onSelect(chat.id)}>
                  {chat.title}
                </button>
                <button
                  className="sidebar__delete"
                  type="button"
                  aria-label={`Delete chat: ${chat.title}`}
                  onClick={() => onDelete(chat.id)}
                >
                  <Trash size={15} />
                </button>
              </motion.li>
            ))}
          </AnimatePresence>
        </ul>
      </nav>

      <p className="sidebar__note">Chats are saved in this browser only.</p>
    </aside>
  )
}
