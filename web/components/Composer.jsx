'use client'

import { useRef, useState } from 'react'
import { ArrowUp } from '@phosphor-icons/react'
import { MAX_QUESTION_LENGTH } from '@/lib/constants'
import './Composer.css'

export default function Composer({ onSend, busy, large }) {
  const [value, setValue] = useState('')
  const fieldRef = useRef(null)
  const canSend = value.trim().length > 0 && !busy

  function submit() {
    if (!canSend) return
    onSend(value.trim())
    setValue('')
    fieldRef.current?.focus()
  }

  function handleSubmit(event) {
    event.preventDefault()
    submit()
  }

  function handleKeyDown(event) {
    if (event.key !== 'Enter' || event.shiftKey || event.nativeEvent.isComposing) return
    event.preventDefault()
    submit()
  }

  return (
    <form className={large ? 'composer composer--large' : 'composer'} onSubmit={handleSubmit}>
      <textarea
        ref={fieldRef}
        className="composer__input"
        rows={1}
        value={value}
        maxLength={MAX_QUESTION_LENGTH}
        placeholder="Ask about a medicine in English or Roman Urdu"
        aria-label="Your question"
        onChange={(event) => setValue(event.target.value)}
        onKeyDown={handleKeyDown}
      />
      <button className="composer__send" type="submit" disabled={!canSend} aria-label="Send question">
        <ArrowUp size={18} weight="bold" />
      </button>
    </form>
  )
}
