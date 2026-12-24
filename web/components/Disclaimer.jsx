import { DEFAULT_DISCLAIMER } from '@/lib/constants'
import './Disclaimer.css'

export default function Disclaimer({ text }) {
  return <p className="disclaimer">{text || DEFAULT_DISCLAIMER}</p>
}
