'use client'

import { motion } from 'framer-motion'
import { Siren } from '@phosphor-icons/react'
import './EmergencyAlert.css'

export default function EmergencyAlert({ message }) {
  return (
    <motion.div
      className="alert"
      role="alert"
      initial={{ opacity: 0, scale: 0.97 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
    >
      <span className="alert__icon">
        <Siren size={22} weight="fill" />
      </span>
      <div className="alert__content">
        <p className="alert__kicker">Urgent</p>
        <h3 className="alert__title">Please get help now</h3>
        <p className="alert__body">{message}</p>
      </div>
    </motion.div>
  )
}
