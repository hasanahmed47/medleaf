'use client'

import { useMemo } from 'react'
import { motion } from 'framer-motion'
import SourceList from '@/components/SourceList'
import { parseAnswer, normalizeSource } from '@/lib/parseAnswer'
import './AnswerSlip.css'

export default function AnswerSlip({ result }) {
  const { segments, citations } = useMemo(
    () => parseAnswer(result.answer, result.sources || []),
    [result.answer, result.sources]
  )

  const sources = citations.length
    ? citations
    : (result.sources || []).map((source) => ({ ...normalizeSource(source), number: null }))

  return (
    <motion.article
      className="answer"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
    >
      <p className="answer__text">
        {segments.map((segment, index) =>
          segment.type === 'cite' ? (
            <sup className="answer__cite" key={index}>
              {segment.numbers.join(',')}
            </sup>
          ) : (
            <span key={index}>{segment.value}</span>
          )
        )}
      </p>

      <SourceList items={sources} />
    </motion.article>
  )
}
