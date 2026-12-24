'use client'

import { motion } from 'framer-motion'
import LeafMark from '@/components/LeafMark'
import './Intro.css'

export default function Intro() {
  return (
    <motion.h1
      className="intro"
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
    >
      <LeafMark className="intro__mark" size={34} />
      Your medicine&rsquo;s leaflet, answered.
    </motion.h1>
  )
}
