'use client'

import { motion } from 'framer-motion'
import AnswerSlip from '@/components/AnswerSlip'
import EmergencyAlert from '@/components/EmergencyAlert'
import RefusalNote from '@/components/RefusalNote'
import Thinking from '@/components/Thinking'
import './Exchange.css'

function Reply({ item, onRetry }) {
  if (item.status === 'loading') return <Thinking />

  if (item.status === 'error') {
    return <RefusalNote variant="error" body={item.error} onRetry={() => onRetry(item.id, item.question)} />
  }

  if (item.result.emergency) return <EmergencyAlert message={item.result.answer} />
  if (item.result.refused) return <RefusalNote body={item.result.answer} />

  return <AnswerSlip result={item.result} />
}

export default function Exchange({ item, onRetry }) {
  return (
    <motion.article
      id={`exchange-${item.id}`}
      className="exchange"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
    >
      <p className="exchange__question">{item.question}</p>
      <Reply item={item} onRetry={onRetry} />
    </motion.article>
  )
}
