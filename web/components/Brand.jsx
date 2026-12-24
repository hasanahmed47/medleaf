import LeafMark from '@/components/LeafMark'
import './Brand.css'

export default function Brand() {
  return (
    <div className="brand">
      <span className="brand__mark">
        <LeafMark size={18} />
      </span>
      <span className="brand__name">MedLeaf</span>
    </div>
  )
}
