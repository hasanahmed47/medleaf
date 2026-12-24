'use client'

import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { API_PATH } from '@/lib/constants'

const STORAGE_KEY = 'medleaf.chats.v1'
const MAX_CHATS = 30
const MAX_TITLE_LENGTH = 80
const FALLBACK_ERROR = 'Something went wrong. Please try again.'

function createId() {
  return `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}`
}

function createTitle(question) {
  return question.replace(/\s+/g, ' ').trim().slice(0, MAX_TITLE_LENGTH)
}

function sortChats(chats) {
  return [...chats].sort((a, b) => b.updatedAt - a.updatedAt)
}

function readStored() {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY)
    const parsed = raw ? JSON.parse(raw) : []
    if (!Array.isArray(parsed)) return []
    return parsed.filter((chat) => chat && chat.id && Array.isArray(chat.thread))
  } catch {
    return []
  }
}

function writeStored(chats) {
  try {
    const clean = sortChats(chats)
      .map((chat) => ({
        ...chat,
        thread: chat.thread.filter((item) => item.status === 'done'),
      }))
      .filter((chat) => chat.thread.length > 0)
      .slice(0, MAX_CHATS)

    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(clean))
  } catch {
    return
  }
}

export function useChats() {
  const [chats, setChats] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [hydrated, setHydrated] = useState(false)
  const activeRef = useRef(null)
  const requests = useRef(new Map())

  useEffect(() => {
    setChats(readStored())
    setHydrated(true)
  }, [])

  useEffect(() => {
    if (hydrated) writeStored(chats)
  }, [chats, hydrated])

  const activate = useCallback((id) => {
    activeRef.current = id
    setActiveId(id)
  }, [])

  const updateItem = useCallback((chatId, itemId, patch) => {
    setChats((items) =>
      items.map((chat) =>
        chat.id === chatId
          ? {
              ...chat,
              thread: chat.thread.map((item) => (item.id === itemId ? { ...item, ...patch } : item)),
            }
          : chat
      )
    )
  }, [])

  const run = useCallback(
    async (chatId, itemId, question) => {
      const controller = new AbortController()
      requests.current.set(itemId, { controller, chatId })

      try {
        const response = await fetch(API_PATH, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question }),
          signal: controller.signal,
        })
        const data = await response.json().catch(() => null)

        if (!response.ok || !data) {
          throw new Error(data?.error || FALLBACK_ERROR)
        }

        updateItem(chatId, itemId, { status: 'done', result: data, error: '' })
      } catch (error) {
        if (error.name === 'AbortError') return
        updateItem(chatId, itemId, { status: 'error', error: error.message || FALLBACK_ERROR })
      } finally {
        requests.current.delete(itemId)
      }
    },
    [updateItem]
  )

  const ask = useCallback(
    (question) => {
      const itemId = createId()
      const now = Date.now()
      const item = { id: itemId, question, status: 'loading', result: null, error: '' }
      const chatId = activeRef.current || createId()

      if (!activeRef.current) activate(chatId)

      setChats((items) => {
        const exists = items.some((chat) => chat.id === chatId)

        if (!exists) {
          return [{ id: chatId, title: createTitle(question), updatedAt: now, thread: [item] }, ...items]
        }

        return items.map((chat) =>
          chat.id === chatId ? { ...chat, updatedAt: now, thread: [...chat.thread, item] } : chat
        )
      })

      run(chatId, itemId, question)
    },
    [activate, run]
  )

  const retry = useCallback(
    (itemId, question) => {
      const chatId = activeRef.current
      if (!chatId) return
      updateItem(chatId, itemId, { status: 'loading', error: '' })
      run(chatId, itemId, question)
    },
    [run, updateItem]
  )

  const deleteChat = useCallback(
    (id) => {
      requests.current.forEach((request, itemId) => {
        if (request.chatId !== id) return
        request.controller.abort()
        requests.current.delete(itemId)
      })

      setChats((items) => items.filter((chat) => chat.id !== id))
      if (activeRef.current === id) activate(null)
    },
    [activate]
  )

  const sortedChats = useMemo(() => sortChats(chats), [chats])
  const thread = useMemo(() => chats.find((chat) => chat.id === activeId)?.thread ?? [], [chats, activeId])
  const busy = thread.some((item) => item.status === 'loading')

  return {
    chats: sortedChats,
    activeId,
    thread,
    busy,
    ask,
    retry,
    newChat: () => activate(null),
    selectChat: activate,
    deleteChat,
  }
}
