import { Terminal } from '@/components/Terminal/Terminal'
import { useLanguage } from '@/contexts/LanguageContext'

export function TerminalPage() {
  const { t } = useLanguage()

  return (
    <div className="space-y-6 animate-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secops-text">{t('terminal.title') || 'Terminal'}</h1>
          <p className="text-secops-muted mt-1">{t('terminal.description') || 'Web-based terminal access'}</p>
        </div>
      </div>

      {/* Terminal */}
      <div className="animate-in" style={{ animationDelay: '100ms' }}>
        <Terminal />
      </div>
    </div>
  )
}

export default TerminalPage