'use client'

import { useEffect, useState } from 'react'
import Chat from '@/components/Chat'
import Sidebar from '@/components/Sidebar'
import Topbar from '@/components/Topbar'
import { useChats } from '@/hooks/useChats'
import './Shell.css'

const DESKTOP_QUERY = '(min-width: 900px)'

export default function Shell() {
  const { chats, activeId, thread, busy, ask, retry, newChat, selectChat, deleteChat } = useChats()
  const [open, setOpen] = useState(false)

  useEffect(() => {
    setOpen(window.matchMedia(DESKTOP_QUERY).matches)
  }, [])

  function closeOnMobile() {
    if (!window.matchMedia(DESKTOP_QUERY).matches) setOpen(false)
  }

  function handleNew() {
    newChat()
    closeOnMobile()
  }

  function handleSelect(id) {
    selectChat(id)
    closeOnMobile()
  }

  return (
    <div className="shell">
      <Sidebar
        open={open}
        chats={chats}
        activeId={activeId}
        onToggle={() => setOpen((value) => !value)}
        onNew={handleNew}
        onSelect={handleSelect}
        onDelete={deleteChat}
      />

      {open && <button className="shell__backdrop" type="button" aria-label="Close sidebar" onClick={() => setOpen(false)} />}

      <div className="shell__main">
        <Topbar sidebarOpen={open} onToggle={() => setOpen((value) => !value)} onNew={handleNew} />
        <Chat chatKey={activeId} thread={thread} busy={busy} onAsk={ask} onRetry={retry} />
      </div>
    </div>
  )
}
