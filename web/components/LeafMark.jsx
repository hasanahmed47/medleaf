export default function LeafMark({ className, size = 18 }) {
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M5 19C5 11 10 5 19 5C19 13 14 19 5 19Z" />
      <path d="M5 19L14 10" />
    </svg>
  )
}
