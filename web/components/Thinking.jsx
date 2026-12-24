import './Thinking.css'

export default function Thinking() {
  return (
    <p className="thinking" role="status">
      Reading the label
      <span className="thinking__dots" aria-hidden="true">
        <span />
        <span />
        <span />
      </span>
    </p>
  )
}
