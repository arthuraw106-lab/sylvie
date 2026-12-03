import { Outlet, NavLink, useLocation } from 'react-router-dom'
import { Menu, X, LogOut, User, Settings, Shield, FlaskConical, FileText, LayoutDashboard, Terminal } from 'lucide-react'
import { useState } from 'react'
import { clsx } from 'clsx'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import { Button } from '@/components/ui/Button'

const navigation = [
  { name: 'nav.dashboard', href: '/', icon: LayoutDashboard },
  { name: 'nav.engagements', href: '/engagements', icon: Shield },
  { name: 'nav.labs', href: '/labs', icon: FlaskConical },
  { name: 'nav.reports', href: '/reports', icon: FileText },
  { name: 'nav.terminal', href: '/terminal', icon: Terminal },
  { name: 'nav.settings', href: '/settings', icon: Settings },
]

export function Layout() {
  const { user, logout } = useAuth()
  const { t, language, toggleLanguage, direction } = useLanguage()
  const location = useLocation()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  return (
    <div className="min-h-screen bg-secops-dark" dir={direction}>
      {/* Mobile sidebar overlay */}
      {mobileMenuOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setMobileMenuOpen(false)}
          aria-hidden="true"
        />
      )}

      {/* Sidebar */}
      <aside
        className={clsx(
          'fixed inset-y-0 left-0 z-50 w-64 bg-secops-card border-r border-secops-border transform transition-transform duration-300 ease-in-out lg:translate-x-0',
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'
        )}
        aria-label="Main navigation"
      >
        <div className="flex flex-col h-full">
          {/* Header */}
          <div className="flex items-center justify-between h-16 px-6 border-b border-secops-border/50">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-primary-600 flex items-center justify-center">
                <Shield className="h-5 w-5 text-white" />
              </div>
              <span className="font-bold text-lg text-secops-text">Sylvie</span>
            </div>
            <button
              className="lg:hidden p-1 rounded-lg text-secops-muted hover:text-secops-text hover:bg-secops-border transition-colors"
              onClick={() => setMobileMenuOpen(false)}
              aria-label="Close menu"
            >
              <X className="h-5 w-5" />
            </button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-4 py-6 space-y-1 overflow-y-auto" role="navigation" aria-label="Main">
            {navigation.map((item) => {
              const isActive = location.pathname === item.href || 
                (item.href !== '/' && location.pathname.startsWith(item.href))
              const Icon = item.icon
              
              return (
                <NavLink
                  key={item.name}
                  to={item.href}
                  className={clsx(
                    'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200',
                    isActive
                      ? 'bg-primary-500/10 text-primary-400 border border-primary-500/20'
                      : 'text-secops-muted hover:text-secops-text hover:bg-secops-border'
                  )}
                  aria-current={isActive ? 'page' : undefined}
                >
                  <Icon className="h-5 w-5 flex-shrink-0" aria-hidden="true" />
                  <span>{t(item.name)}</span>
                </NavLink>
              )
            })}
          </nav>

          {/* Footer */}
          <div className="p-4 border-t border-secops-border/50">
            <div className="flex items-center gap-3 px-3 py-2">
              <div className="w-8 h-8 rounded-full bg-primary-500/20 flex items-center justify-center">
                <User className="h-4 w-4 text-primary-400" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-secops-text truncate">{user?.name || 'User'}</p>
                <p className="text-xs text-secops-muted truncate">{user?.email || 'user@example.com'}</p>
              </div>
            </div>
            <div className="mt-3 flex items-center gap-2">
              <Button
                variant="ghost"
                size="sm"
                className="flex-1 justify-start"
                onClick={toggleLanguage}
              >
                <span className="text-xs">{language === 'fa' ? 'EN' : 'FA'}</span>
              </Button>
              <Button
                variant="ghost"
                size="sm"
                className="flex-1 justify-start"
                onClick={logout}
              >
                <LogOut className="h-4 w-4" />
                <span className="text-xs">{t('nav.logout')}</span>
              </Button>
            </div>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="lg:pl-64 flex flex-col min-h-screen">
        {/* Top bar */}
        <header className="sticky top-0 z-30 h-16 bg-secops-card/80 backdrop-blur-sm border-b border-secops-border/50 lg:hidden">
          <div className="flex items-center justify-between h-full px-4">
            <button
              className="p-2 rounded-lg text-secops-muted hover:text-secops-text hover:bg-secops-border transition-colors"
              onClick={() => setMobileMenuOpen(true)}
              aria-label="Open menu"
            >
              <Menu className="h-6 w-6" />
            </button>
            <h1 className="font-semibold text-secops-text">{t('nav.dashboard')}</h1>
            <div className="w-10" />
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 lg:pt-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}