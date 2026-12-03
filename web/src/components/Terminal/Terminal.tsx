import { useEffect, useRef, useState, useCallback } from 'react'
import { Terminal as XTerm } from 'xterm'
import { FitAddon } from '@xterm/addon-fit'
import { WebLinksAddon } from '@xterm/addon-web-links'
import { SearchAddon } from '@xterm/addon-search'
import { Unicode11Addon } from '@xterm/addon-unicode11'
import 'xterm/css/xterm.css'
import { X, Maximize2, Minimize2, Trash2, Loader2 } from 'lucide-react'
import { clsx } from 'clsx'
import { useLanguage } from '@/contexts/LanguageContext'
import { Button } from '@/components/ui/Button'

interface TerminalProps {
  sessionId?: string
  onClose?: () => void
  initialCols?: number
  initialRows?: number
  className?: string
}

export function Terminal({
  sessionId: initialSessionId,
  onClose,
  initialCols = 120,
  initialRows = 30,
  className = '',
}: TerminalProps) {
  const { t } = useLanguage()
  const terminalRef = useRef<HTMLDivElement>(null)
  const xtermRef = useRef<XTerm | null>(null)
  const fitAddonRef = useRef<FitAddon | null>(null)
  const searchAddonRef = useRef<SearchAddon | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const sessionIdRef = useRef<string>(initialSessionId || '')
  const [isConnected, setIsConnected] = useState(false)
  const [isConnecting, setIsConnecting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [cols, setCols] = useState(initialCols)
  const [rows, setRows] = useState(initialRows)
  const [searchTerm, setSearchTerm] = useState('')
  const [searchActive, setSearchActive] = useState(false)

  const connect = useCallback(async () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return
    
    setIsConnecting(true)
    setError(null)

    try {
      // Create session via REST API (gateway proxies /v1/terminal/* to terminal service)
      const response = await fetch(`${getTerminalBaseUrl()}/terminal/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cols, rows }),
      })
      
      if (!response.ok) throw new Error('Failed to create terminal session')
      
      const data = await response.json()
      sessionIdRef.current = data.session_id
      
      // Connect WebSocket - use gateway proxy for WebSocket
      const wsUrl = `${getWsBaseUrl()}/v1/terminal/ws/${data.session_id}?cols=${cols}&rows=${rows}`
      const ws = new WebSocket(wsUrl)
      ws.binaryType = 'arraybuffer'
      wsRef.current = ws

      ws.onopen = () => {
        setIsConnected(true)
        setIsConnecting(false)
        // Resize after connection
        if (xtermRef.current) {
          fitAddonRef.current?.fit()
          sendResize()
        }
      }

      ws.onmessage = (event) => {
        if (event.data instanceof ArrayBuffer) {
          const decoder = new TextDecoder('utf-8')
          const text = decoder.decode(event.data)
          xtermRef.current?.write(text)
        } else if (typeof event.data === 'string') {
          xtermRef.current?.write(event.data)
        }
      }

      ws.onclose = () => {
        setIsConnected(false)
        setIsConnecting(false)
      }

      ws.onerror = () => {
        setError(t('terminal.connectionError') || 'Connection error')
        setIsConnecting(false)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
      setIsConnecting(false)
    }
  }, [cols, rows, t])

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
    setIsConnected(false)
    
    // Clean up session via REST API
    if (sessionIdRef.current) {
      fetch(`${getTerminalBaseUrl()}/terminal/${sessionIdRef.current}`, {
        method: 'DELETE',
      }).catch(() => {})
    }
  }, [])

  const sendResize = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN && xtermRef.current) {
      const newCols = xtermRef.current.cols
      const newRows = xtermRef.current.rows
      if (newCols !== cols || newRows !== rows) {
        setCols(newCols)
        setRows(newRows)
        wsRef.current.send(JSON.stringify({ type: 'resize', cols: newCols, rows: newRows }))
      }
    }
  }, [cols, rows])

  const sendInput = useCallback((data: string) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(data)
    }
  }, [])

  const clearTerminal = useCallback(() => {
    xtermRef.current?.clear()
  }, [])

  const toggleFullscreen = useCallback(() => {
    setIsFullscreen(prev => !prev)
  }, [])

  const handleSearch = useCallback((term: string) => {
    setSearchTerm(term)
    if (term && searchAddonRef.current) {
      searchAddonRef.current.findNext(term)
    }
  }, [])

  const findNext = useCallback(() => {
    if (searchTerm && searchAddonRef.current) {
      searchAddonRef.current.findNext(searchTerm)
    }
  }, [searchTerm])

  const findPrevious = useCallback(() => {
    if (searchTerm && searchAddonRef.current) {
      searchAddonRef.current.findPrevious(searchTerm)
    }
  }, [searchTerm])

  // Initialize xterm
  useEffect(() => {
    if (!terminalRef.current || xtermRef.current) return

    const xterm = new XTerm({
      convertEol: true,
      cursorBlink: true,
      cursorStyle: 'block',
      fontFamily: '"JetBrains Mono", "Fira Code", "Cascadia Code", monospace',
      fontSize: 14,
      lineHeight: 1.2,
      letterSpacing: 0,
      theme: {
        background: '#0d1117',
        foreground: '#e6edf3',
        cursor: '#58a6ff',
        cursorAccent: '#0d1117',
        selectionBackground: 'rgba(88, 166, 255, 0.3)',
        black: '#484f58',
        red: '#ff7b72',
        green: '#3fb950',
        yellow: '#d29922',
        blue: '#58a6ff',
        magenta: '#bc8cff',
        cyan: '#39c5cf',
        white: '#e6edf3',
        brightBlack: '#6e7681',
        brightRed: '#ff9779',
        brightGreen: '#56d364',
        brightYellow: '#e3b341',
        brightBlue: '#79c0ff',
        brightMagenta: '#d2a8ff',
        brightCyan: '#56d4dd',
        brightWhite: '#f0f6fc',
      },
      allowProposedApi: true,
    })

    // Load addons
    const fitAddon = new FitAddon()
    const webLinksAddon = new WebLinksAddon()
    const searchAddon = new SearchAddon()
    const unicode11Addon = new Unicode11Addon()

    xterm.loadAddon(fitAddon)
    xterm.loadAddon(webLinksAddon)
    xterm.loadAddon(searchAddon)
    xterm.loadAddon(unicode11Addon)

    xterm.open(terminalRef.current)
    fitAddon.fit()

    xtermRef.current = xterm
    fitAddonRef.current = fitAddon
    searchAddonRef.current = searchAddon

    // Handle input
    xterm.onData((data) => {
      sendInput(data)
    })

    // Handle resize
    xterm.onResize(({ cols, rows }) => {
      setCols(cols)
      setRows(rows)
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'resize', cols, rows }))
      }
    })

    // Auto-connect if sessionId provided
    if (initialSessionId) {
      sessionIdRef.current = initialSessionId
      connect()
    }

    return () => {
      xterm.dispose()
      xtermRef.current = null
      fitAddonRef.current = null
      searchAddonRef.current = null
    }
  }, [initialSessionId, connect, sendInput])

  // Handle window resize
  useEffect(() => {
    const handleResize = () => {
      fitAddonRef.current?.fit()
      sendResize()
    }
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [sendResize])

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      disconnect()
    }
  }, [disconnect])

  const handleKeyDown = (e: React.KeyboardEvent) => {
    // Ctrl+F for search
    if ((e.ctrlKey || e.metaKey) && e.key === 'f') {
      e.preventDefault()
      setSearchActive(true)
    }
    // Escape to close search
    if (e.key === 'Escape' && searchActive) {
      setSearchActive(false)
      setSearchTerm('')
      searchAddonRef.current?.clearDecorations()
    }
    // Enter in search
    if (e.key === 'Enter' && searchActive) {
      e.preventDefault()
      if (e.shiftKey) {
        findPrevious()
      } else {
        findNext()
      }
    }
  }

  return (
    <div
      className={clsx(
        'flex flex-col bg-secops-card border border-secops-border rounded-xl overflow-hidden',
        isFullscreen && 'fixed inset-0 z-50 rounded-none',
        className
      )}
      onKeyDown={handleKeyDown}
      style={{ height: isFullscreen ? '100vh' : '500px' }}
    >
      {/* Header */}
      <div className={clsx(
        'flex items-center gap-2 px-4 py-2 bg-secops-dark border-b border-secops-border',
        isFullscreen && 'bg-secops-dark/95 backdrop-blur-sm'
      )}>
        <div className="flex items-center gap-2 flex-1 min-w-0">
          <div className={clsx(
            'w-2.5 h-2.5 rounded-full',
            isConnected ? 'bg-green-500' : isConnecting ? 'bg-yellow-500 animate-pulse' : 'bg-red-500'
          )} />
          <span className="text-sm font-mono text-secops-text truncate">
            {sessionIdRef.current ? `terminal@${sessionIdRef.current}` : t('terminal.connecting') || 'Connecting...'}
          </span>
          {cols && rows && (
            <span className="text-xs text-secops-muted px-2 py-0.5 rounded bg-secops-border/50">
              {cols}×{rows}
            </span>
          )}
        </div>
        <div className="flex items-center gap-1">
          {/* Search */}
          {searchActive && (
            <div className="flex items-center gap-1 bg-secops-border/50 rounded-lg px-2 py-1">
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => handleSearch(e.target.value)}
                placeholder={t('terminal.search') || 'Search...'}
                className="bg-transparent border-none outline-none text-sm text-secops-text w-48"
                autoFocus
              />
              <Button variant="ghost" size="sm" onClick={findPrevious} aria-label="Previous">
                <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" /></svg>
              </Button>
              <Button variant="ghost" size="sm" onClick={findNext} aria-label="Next">
                <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" /></svg>
              </Button>
              <Button variant="ghost" size="sm" onClick={() => { setSearchActive(false); setSearchTerm(''); searchAddonRef.current?.clearDecorations(); }} aria-label="Close">
                <X className="h-4 w-4" />
              </Button>
            </div>
          )}
          <Button variant="ghost" size="sm" onClick={toggleFullscreen} aria-label={isFullscreen ? t('terminal.minimize') : t('terminal.maximize')}>
            {isFullscreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
          </Button>
          <Button variant="ghost" size="sm" onClick={clearTerminal} aria-label={t('terminal.clear')}>
            <Trash2 className="h-4 w-4" />
          </Button>
          {onClose && (
            <Button variant="ghost" size="sm" onClick={onClose} aria-label={t('terminal.close')}>
              <X className="h-4 w-4" />
            </Button>
          )}
        </div>
      </div>

      {/* Terminal */}
      <div
        ref={terminalRef}
        className="flex-1 overflow-hidden relative"
        style={{ backgroundColor: '#0d1117' }}
      >
        {!isConnected && !isConnecting && !initialSessionId && (
          <div className="flex items-center justify-center h-full text-secops-muted">
            <Button onClick={connect} variant="primary">
              <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              {t('terminal.connect') || 'Connect'}
            </Button>
          </div>
        )}
        {error && (
          <div className="absolute inset-0 flex items-center justify-center bg-secops-card/95 p-4">
            <div className="text-center text-red-400">
              <p className="font-medium">{t('terminal.error') || 'Error'}</p>
              <p className="text-sm text-secops-muted mt-1">{error}</p>
              <Button variant="primary" className="mt-4" onClick={() => { setError(null); connect(); }}>
                {t('terminal.retry') || 'Retry'}
              </Button>
            </div>
          </div>
        )}
        {isConnecting && (
          <div className="absolute inset-0 flex items-center justify-center bg-secops-card/95">
            <div className="flex flex-col items-center gap-2 text-secops-muted">
              <Loader2 className="h-8 w-8 animate-spin text-primary-500" />
              <p>{t('terminal.connecting') || 'Connecting...'}</p>
            </div>
          </div>
        )}
      </div>

      {/* Status bar */}
      <div className="flex items-center justify-between px-4 py-2 bg-secops-dark border-t border-secops-border text-xs text-secops-muted">
        <span>{isConnected ? (t('terminal.connected') || 'Connected') : (t('terminal.disconnected') || 'Disconnected')}</span>
        <span>Shell: bash</span>
        <span>Encoding: UTF-8</span>
      </div>
    </div>
  )
}

function getTerminalBaseUrl(): string {
  // Use gateway for REST API (proxies to terminal service)
  if (typeof window !== 'undefined') {
    const protocol = window.location.protocol
    const host = window.location.hostname
    const port = window.location.port
    if (port === '5173' || port === '3000') {
      // Development mode - gateway on port 8000
      return `${protocol}//${host}:8000/v1`
    }
    // Production - use same origin (gateway proxies REST)
    return `${protocol}//${window.location.host}/v1`
  }
  return 'http://localhost:8000/v1'
}

function getWsBaseUrl(): string {
  if (typeof window !== 'undefined') {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.hostname
    const port = window.location.port
    if (port === '5173' || port === '3000') {
      // Development mode - gateway on port 8000
      return `${protocol}//${host}:8000`
    }
    return `${protocol}//${window.location.host}`
  }
  return 'ws://localhost:8000'
}

export default Terminal