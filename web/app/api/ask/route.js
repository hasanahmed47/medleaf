import { NextResponse } from 'next/server'

export const dynamic = 'force-dynamic'
export const maxDuration = 120

const API_URL = process.env.MEDLEAF_API_URL || 'http://localhost:8000'
const API_KEY = process.env.MEDLEAF_API_KEY || ''
const UPSTREAM_PATH = '/ask'
const MAX_LENGTH = 500
const WAKE_DEADLINE_MS = 100000
const RETRY_DELAY_MS = 4000
const WAKING_STATUSES = new Set([502, 503, 504, 520, 521, 522, 523, 524, 525, 526])

function fail(status, message, headers) {
  return NextResponse.json({ error: message }, { status, headers })
}

function clientIp(request) {
  const forwarded = request.headers.get('x-forwarded-for') || ''
  return forwarded.split(',')[0].trim() || request.headers.get('x-real-ip') || ''
}

function upstreamHeaders(request) {
  const headers = { 'Content-Type': 'application/json' }
  if (API_KEY) headers['X-Api-Key'] = API_KEY
  const ip = clientIp(request)
  if (ip) headers['X-Client-IP'] = ip
  return headers
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

function isServerWaking(response) {
  if (!WAKING_STATUSES.has(response.status)) return false
  const type = response.headers.get('content-type') || ''
  return !type.includes('application/json')
}

async function callUpstream(request, question) {
  const deadline = Date.now() + WAKE_DEADLINE_MS

  while (true) {
    const remaining = deadline - Date.now()

    try {
      const response = await fetch(`${API_URL}${UPSTREAM_PATH}`, {
        method: 'POST',
        headers: upstreamHeaders(request),
        body: JSON.stringify({ question }),
        signal: AbortSignal.timeout(remaining),
        cache: 'no-store',
      })

      if (!isServerWaking(response)) return response
      await response.arrayBuffer().catch(() => null)
    } catch {
      if (Date.now() >= deadline) return null
    }

    if (deadline - Date.now() <= RETRY_DELAY_MS) return null
    await sleep(RETRY_DELAY_MS)
  }
}

export async function POST(request) {
  let body

  try {
    body = await request.json()
  } catch {
    return fail(400, 'That request could not be read.')
  }

  const question = typeof body?.question === 'string' ? body.question.trim() : ''

  if (!question) return fail(400, 'Please type a question.')
  if (question.length > MAX_LENGTH) {
    return fail(400, `Please keep your question under ${MAX_LENGTH} characters.`)
  }

  try {
    const upstream = await callUpstream(request, question)

    if (!upstream) {
      return fail(502, 'The server is still waking up. Please try again in a minute.')
    }

    if (upstream.status === 429) {
      const retryAfter = upstream.headers.get('retry-after')
      const detail = await upstream.json().catch(() => null)
      const message =
        typeof detail?.detail === 'string'
          ? detail.detail
          : 'Too many questions right now. Please wait a few minutes and try again.'
      return fail(429, message, retryAfter ? { 'Retry-After': retryAfter } : undefined)
    }

    if (!upstream.ok) {
      return fail(502, 'MedLeaf could not answer just now. Please try again in a moment.')
    }

    const data = await upstream.json()
    return NextResponse.json(data)
  } catch {
    return fail(502, 'MedLeaf is not reachable right now. Please try again in a moment.')
  }
}