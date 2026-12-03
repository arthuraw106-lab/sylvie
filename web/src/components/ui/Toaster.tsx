import { createContext, useState, ReactNode, useCallback } from 'react'
import { X, CheckCircle, AlertCircle, AlertTriangle, Info } from 'lucide-react'
import { clsx } from 'clsx'

type ToastType = 'success' | 'error' | 'warning' | 'info'

interface Toast {
  id: string
  type: ToastType
  title: string
  message?: string
  duration?: number
}

export type ToasterContextType = {
  toast: (toast: Omit<Toast, 'id'>) => string
  dismiss: (id: string) => void
  success: (title: string, message?: string, duration?: number) => string
  error: (title: string, message?: string, duration?: number) => string
  warning: (title: string, message?: string, duration?: number) => string
  info: (title: string, message?: string, duration?: number) => string
}

const ToasterContext = createContext<ToasterContextType | null>(null)

// Module-level variable to store the toast functions
let toastFunctions: ToasterContextType | null = null

function createToastFunctions(): ToasterContextType {
  return {
    toast: (_newToast: Omit<Toast, 'id'>) => {
      const id = Math.random().toString(36).slice(2, 9)
      // This is a placeholder - actual implementation is in ToasterProvider
      return id
    },
    dismiss: (_id: string) => {
      // Placeholder
    },
    success: (_title: string, _message?: string, _duration?: number) => '',
    error: (_title: string, _message?: string, _duration?: number) => '',
    warning: (_title: string, _message?: string, _duration?: number) => '',
    info: (_title: string, _message?: string, _duration?: number) => '',
  }
}

// Initialize with placeholder functions
toastFunctions = createToastFunctions()

export function ToasterProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([])

  const toast = useCallback((newToast: Omit<Toast, 'id'>) => {
    const id = Math.random().toString(36).slice(2, 9)
    const toastWithId = { ...newToast, id }
    setToasts(prev => [...prev, toastWithId])
    
    if (newToast.duration !== 0) {
      setTimeout(() => {
        setToasts(prev => prev.filter(t => t.id !== id))
      }, newToast.duration || 5000)
    }
    
    return id
  }, [])

  const dismiss = useCallback((id: string) => {
    setToasts(prev => prev.filter(t => t.id !== id))
  }, [])

  const success = useCallback((title: string, message?: string, duration?: number) => 
    toast({ type: 'success', title, message, duration }), [toast])
  const error = useCallback((title: string, message?: string, duration?: number) => 
    toast({ type: 'error', title, message, duration }), [toast])
  const warning = useCallback((title: string, message?: string, duration?: number) => 
    toast({ type: 'warning', title, message, duration }), [toast])
  const info = useCallback((title: string, message?: string, duration?: number) => 
    toast({ type: 'info', title, message, duration }), [toast])

  const value: ToasterContextType = { toast, dismiss, success, error, warning, info }
  
  // Store the functions in module-level variable for useToast to access
  toastFunctions = value
  
  return (
    <ToasterContext.Provider value={value}>
      {children}
      <ToasterComponent toasts={toasts} onDismiss={dismiss} />
    </ToasterContext.Provider>
  )
}

export function useToast() {
  if (!toastFunctions) throw new Error('useToast must be used within ToasterProvider')
  return toastFunctions as ToasterContextType
}



export { ToasterProvider as Toaster }

interface ToasterProps {
  toasts: Toast[]
  onDismiss: (id: string) => void
}

function ToasterComponent({ toasts, onDismiss }: ToasterProps) {
  const icons = {
    success: CheckCircle,
    error: AlertCircle,
    warning: AlertTriangle,
    info: Info,
  }

  const colors = {
    success: 'bg-green-500/20 text-green-400 border-green-500/30',
    error: 'bg-red-500/20 text-red-400 border-red-500/30',
    warning: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
    info: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  }

  return (
    <div className="fixed bottom-4 left-4 z-50 flex flex-col gap-2 pointer-events-none" aria-live="polite">
      {toasts.map((toast) => {
        const Icon = icons[toast.type]
        return (
          <div
            key={toast.id}
            className={clsx(
              'pointer-events-auto flex items-start gap-3 p-4 rounded-xl border shadow-xl min-w-[300px] max-w-md animate-in',
              colors[toast.type]
            )}
            role="alert"
          >
            <Icon className="h-5 w-5 flex-shrink-0 mt-0.5" />
            <div className="flex-1 min-w-0">
              <p className="font-medium text-secops-text">{toast.title}</p>
              {toast.message && (
                <p className="mt-1 text-sm text-secops-muted">{toast.message}</p>
              )}
            </div>
            <button
              onClick={() => onDismiss(toast.id)}
              className="p-1 rounded-lg text-secops-muted hover:text-secops-text hover:bg-white/10 transition-colors flex-shrink-0"
              aria-label="Dismiss"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )
      })}
    </div>
  )
}