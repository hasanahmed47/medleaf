'use client'

import { motion } from 'framer-motion'
import { ArrowCounterClockwise } from '@phosphor-icons/react'
import './RefusalNote.css'

export default function RefusalNote({ variant = 'refusal', body, onRetry }) {
  const isError = variant === 'error'

  return (
    <motion.div
      className="note"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
    >
      <p className="note__label">{isError ? 'Could not get an answer' : 'Not in the leaflet'}</p>
      <p className="note__body">{body}</p>
      {isError && (
        <button className="note__retry" type="button" onClick={onRetry}>
          <ArrowCounterClockwise size={14} weight="bold" />
          Try again
        </button>
      )}
    </motion.div>
  )
}
