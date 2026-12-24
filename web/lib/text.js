export function humanize(value = '') {
  return String(value).replace(/_/g, ' ').replace(/\s+/g, ' ').trim()
}

export function sentenceCase(value = '') {
  const text = humanize(value).toLowerCase()
  return text.charAt(0).toUpperCase() + text.slice(1)
}

export function titleCase(value = '') {
  return humanize(value)
    .toLowerCase()
    .replace(/(^|[\s(/-])([a-z])/g, (match, edge, letter) => edge + letter.toUpperCase())
}

export function normalizeKey(value = '') {
  return humanize(value).toLowerCase()
}

export function formatSeconds(seconds) {
  const value = Number(seconds)
  if (!Number.isFinite(value)) return ''
  return `${value.toFixed(1)}s`
}

export function formatScore(score) {
  const value = Number(score)
  if (!Number.isFinite(value)) return ''
  return value.toFixed(2)
}
