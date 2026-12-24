import { normalizeKey } from '@/lib/text'

const BRACKET_SOURCE = '\\s*\\[([^\\[\\]]+)\\]'

function cleanText(text) {
  return String(text || '')
    .replace(/\*\*/g, '')
    .replace(/^\s*[*-]\s+/gm, '• ')
}

export function normalizeSource(source) {
  return {
    medicine: source.medicine ?? source.drug ?? source.medicine_name ?? '',
    section: source.section ?? source.section_name ?? '',
    score: source.score ?? source.similarity ?? null,
    url: source.url ?? source.link ?? source.dailymed_url ?? source.source_url ?? '',
  }
}

function sourceKey(medicine, section) {
  return `${normalizeKey(medicine)}|${normalizeKey(section)}`
}

function parseCitationParts(content) {
  return content
    .split(';')
    .map((part) => {
      const text = part.trim()
      const index = text.indexOf(' - ')
      if (index === -1) return null

      const medicine = text.slice(0, index).trim()
      const section = text.slice(index + 3).trim()
      return medicine && section ? { medicine, section } : null
    })
    .filter(Boolean)
}

export function parseAnswer(answer, sources = []) {
  const text = cleanText(answer)
  const pattern = new RegExp(BRACKET_SOURCE, 'g')
  const knownSources = new Map()

  sources.map(normalizeSource).forEach((source) => {
    const key = sourceKey(source.medicine, source.section)
    if (!knownSources.has(key)) knownSources.set(key, source)
  })

  const numbers = new Map()
  const citations = []
  const segments = []
  let cursor = 0
  let match = pattern.exec(text)

  while (match) {
    const parts = parseCitationParts(match[1])

    if (parts.length) {
      const before = text.slice(cursor, match.index)
      if (before) segments.push({ type: 'text', value: before })

      const cited = []

      parts.forEach(({ medicine, section }) => {
        const key = sourceKey(medicine, section)

        if (!numbers.has(key)) {
          const known = knownSources.get(key)
          numbers.set(key, citations.length + 1)
          citations.push({
            number: citations.length + 1,
            medicine: known?.medicine || medicine,
            section: known?.section || section,
            score: known?.score ?? null,
            url: known?.url || '',
          })
        }

        cited.push(numbers.get(key))
      })

      const last = segments[segments.length - 1]

      if (last && last.type === 'cite') {
        cited.forEach((number) => {
          if (!last.numbers.includes(number)) last.numbers.push(number)
        })
        last.numbers.sort((a, b) => a - b)
      } else {
        segments.push({ type: 'cite', numbers: [...new Set(cited)].sort((a, b) => a - b) })
      }

      cursor = match.index + match[0].length
    }

    match = pattern.exec(text)
  }

  const rest = text.slice(cursor)
  if (rest) segments.push({ type: 'text', value: rest })

  return { segments, citations }
}