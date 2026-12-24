'use client'

import { motion } from 'framer-motion'
import { ArrowUpRight } from '@phosphor-icons/react'
import { sentenceCase, titleCase } from '@/lib/text'
import './SourceList.css'

const list = {
  hidden: {},
  show: { transition: { staggerChildren: 0.06, delayChildren: 0.2 } },
}

const row = {
  hidden: { opacity: 0, y: 6 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
}

function SourceLabel({ entry }) {
  return (
    <>
      <span className="sources__number">{entry.number ?? '–'}</span>
      <span className="sources__label">
        {titleCase(entry.medicine)}
        <span className="sources__section"> · {sentenceCase(entry.section)}</span>
      </span>
    </>
  )
}

export default function SourceList({ items }) {
  if (!items.length) return null

  return (
    <div className="sources">
      <p className="sources__heading">Sources</p>
      <motion.ul className="sources__list" variants={list} initial="hidden" animate="show">
        {items.map((entry, index) => (
          <motion.li key={`${entry.medicine}-${entry.section}-${index}`} variants={row}>
            {entry.url ? (
              <a className="sources__row sources__row--link" href={entry.url} target="_blank" rel="noopener noreferrer">
                <SourceLabel entry={entry} />
                <ArrowUpRight className="sources__arrow" size={14} weight="bold" />
              </a>
            ) : (
              <span className="sources__row">
                <SourceLabel entry={entry} />
              </span>
            )}
          </motion.li>
        ))}
      </motion.ul>
    </div>
  )
}
