'use client'

import { useEffect, useRef } from 'react'
import Composer from '@/components/Composer'
import Disclaimer from '@/components/Disclaimer'
import Exchange from '@/components/Exchange'
import Intro from '@/components/Intro'
import './Chat.css'

export default function Chat({ chatKey, thread, busy, onAsk, onRetry }) {
  const previousCount = useRef(0)
  const previousKey = useRef(chatKey)
  const isEmpty = thread.length === 0

  useEffect(() => {
    if (previousKey.current !== chatKey) {
      previousKey.current = chatKey
      previousCount.current = thread.length
      window.scrollTo({ top: 0 })
      return
    }

    if (thread.length > previousCount.current) {
      const latest = thread[thread.length - 1]
      document
        .getElementById(`exchange-${latest.id}`)
        ?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }

    previousCount.current = thread.length
  }, [chatKey, thread])

  const lastWithDisclaimer = [...thread].reverse().find((item) => item.result?.disclaimer)
  const disclaimer = <Disclaimer text={lastWithDisclaimer?.result.disclaimer} />

  if (isEmpty) {
    return (
      <section className="chat chat--empty" aria-label="Ask about a medicine">
        <div className="chat__center">
          <Intro />
          <Composer onSend={onAsk} busy={busy} large />
        </div>
        <div className="chat__footer">{disclaimer}</div>
      </section>
    )
  }

  return (
    <section className="chat" aria-label="Ask about a medicine">
      <div className="chat__thread" aria-live="polite">
        {thread.map((item) => (
          <Exchange key={item.id} item={item} onRetry={onRetry} />
        ))}
      </div>

      <div className="chat__dock">
        <Composer onSend={onAsk} busy={busy} />
        {disclaimer}
      </div>
    </section>
  )
}