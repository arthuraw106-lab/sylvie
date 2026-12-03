import { useState } from 'react'
import { User, Shield, Bell, Palette, Globe, Key, Database, WifiOff, Save, Upload, Copy, Trash2, Wifi, Download, Plus, Eye, EyeOff } from 'lucide-react'
import { clsx } from 'clsx'
import { useLanguage } from '@/contexts/LanguageContext'
import { useAuth } from '@/contexts/AuthContext'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Card, CardContent } from '@/components/ui/Card'
import { useToast } from '@/components/ui/Toaster'

const tabs = [
  { id: 'profile', label: 'settings.tabs.profile', icon: User },
  { id: 'security', label: 'settings.tabs.security', icon: Shield },
  { id: 'notifications', label: 'settings.tabs.notifications', icon: Bell },
  { id: 'appearance', label: 'settings.tabs.appearance', icon: Palette },
  { id: 'integrations', label: 'settings.tabs.integrations', icon: WifiOff },
  { id: 'advanced', label: 'settings.tabs.advanced', icon: Database },
]

export function SettingsPage() {
  const { t, language, toggleLanguage } = useLanguage()
  const { user } = useAuth()
  const toast = useToast()
  const [activeTab, setActiveTab] = useState('profile')
  const [isSaving, setIsSaving] = useState(false)
  const [showCurrentPassword, setShowCurrentPassword] = useState(false)
  const [showNewPassword, setShowNewPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)

  // Form states
  const [profile, setProfile] = useState({
    fullName: user?.name || '',
    email: user?.email || '',
    company: '',
    role: user?.role || '',
  })
  const [passwords, setPasswords] = useState({
    current: '',
    new: '',
    confirm: '',
  })

  const handleProfileChange = (field: string, value: string) => {
    setProfile(prev => ({ ...prev, [field]: value }))
  }

  const handlePasswordChange = (field: string, value: string) => {
    setPasswords(prev => ({ ...prev, [field]: value }))
  }

  const handleSaveProfile = async () => {
    setIsSaving(true)
    try {
      // In real implementation, call API to update profile
      // await api.user.updateProfile(profile)
      toast.success(t('settings.saved'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('settings.saveError'))
    } finally {
      setIsSaving(false)
    }
  }

  const handleChangePassword = async () => {
    if (passwords.new !== passwords.confirm) {
      toast.error(t('common.error'), t('settings.passwordsMismatch'))
      return
    }
    if (passwords.new.length < 8) {
      toast.error(t('common.error'), t('settings.passwordTooShort'))
      return
    }
    setIsSaving(true)
    try {
      // In real implementation, call API to change password
      // await api.auth.changePassword(passwords.current, passwords.new)
      setPasswords({ current: '', new: '', confirm: '' })
      toast.success(t('settings.passwordChanged'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('settings.passwordChangeError'))
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="space-y-6 animate-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-secops-text">{t('settings.title')}</h1>
        <p className="text-secops-muted mt-1">Manage your account and application preferences</p>
      </div>

      {/* Tabs */}
      <Card>
        <CardContent className="p-0">
          <div className="flex flex-col lg:flex-row">
            {/* Tab Navigation */}
            <nav className="lg:w-52 border-r border-secops-border/50 p-4" aria-label="Settings tabs">
              <ul className="space-y-1" role="tablist">
                {tabs.map((tab) => {
                  const Icon = tab.icon
                  const isActive = activeTab === tab.id
                  return (
                    <li key={tab.id} role="presentation">
                      <button
                        role="tab"
                        aria-selected={isActive}
                        aria-controls={`${tab.id}-panel`}
                        id={`${tab.id}-tab`}
                        onClick={() => setActiveTab(tab.id)}
                        className={clsx(
                          'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200',
                          isActive
                            ? 'bg-primary-500/10 text-primary-400 border border-primary-500/20'
                            : 'text-secops-muted hover:text-secops-text hover:bg-secops-border'
                        )}
                      >
                        <Icon className="h-5 w-5 flex-shrink-0" aria-hidden="true" />
                        <span>{t(tab.label)}</span>
                      </button>
                    </li>
                  )
                })}
              </ul>
            </nav>

            {/* Tab Panels */}
            <div className="flex-1 p-6 space-y-6">
              {/* Profile Tab */}
              {activeTab === 'profile' && (
                <div id="profile-panel" role="tabpanel" aria-labelledby="profile-tab" className="space-y-6">
                  <div className="flex items-center gap-6">
                    <div className="w-20 h-20 rounded-full bg-primary-500/20 flex items-center justify-center">
                      <User className="h-10 w-10 text-primary-400" />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-secops-text">Profile Picture</h3>
                      <p className="text-sm text-secops-muted">Upload a new avatar</p>
                    </div>
                    <Button variant="secondary">
                      <Upload className="h-4 w-4 mr-2" />
                      Change Avatar
                    </Button>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-4 border-t border-secops-border/50">
                    <Input
                      label="Full Name"
                      placeholder="John Doe"
                      value={profile.fullName}
                      onChange={e => handleProfileChange('fullName', e.target.value)}
                    />
                    <Input
                      label="Email"
                      type="email"
                      placeholder="admin@example.com"
                      value={profile.email}
                      onChange={e => handleProfileChange('email', e.target.value)}
                      disabled
                    />
                    <Input
                      label="Company"
                      placeholder="Company Name"
                      value={profile.company}
                      onChange={e => handleProfileChange('company', e.target.value)}
                    />
                    <Input
                      label="Role"
                      placeholder="Security Analyst"
                      value={profile.role}
                      onChange={e => handleProfileChange('role', e.target.value)}
                      disabled
                    />
                  </div>

                  <div className="pt-4 border-t border-secops-border/50">
                    <p className="text-sm text-secops-muted mb-3">User ID: {user?.id || 'Unknown'}</p>
                    <p className="text-sm text-secops-muted mb-3">Organization ID: {user?.organization_id || 'Unknown'}</p>
                    <Button onClick={handleSaveProfile} loading={isSaving}>
                      <Save className="h-4 w-4 mr-2" />
                      {t('settings.saveChanges')}
                    </Button>
                  </div>
                </div>
              )}

              {/* Security Tab */}
              {activeTab === 'security' && (
                <div id="security-panel" role="tabpanel" aria-labelledby="security-tab" className="space-y-6">
                  <div>
                    <h3 className="text-lg font-semibold text-secops-text mb-4">{t('settings.changePassword')}</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="relative">
                        <Input
                          label={t('settings.currentPassword')}
                          type={showCurrentPassword ? 'text' : 'password'}
                          placeholder="••••••••"
                          value={passwords.current}
                          onChange={e => handlePasswordChange('current', e.target.value)}
                        />
                        <button
                          type="button"
                          className="absolute right-3 top-[38px] text-secops-muted hover:text-secops-text"
                          onClick={() => setShowCurrentPassword(!showCurrentPassword)}
                        >
                          {showCurrentPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                        </button>
                      </div>
                      <div className="relative">
                        <Input
                          label={t('settings.newPassword')}
                          type={showNewPassword ? 'text' : 'password'}
                          placeholder="••••••••"
                          value={passwords.new}
                          onChange={e => handlePasswordChange('new', e.target.value)}
                        />
                        <button
                          type="button"
                          className="absolute right-3 top-[38px] text-secops-muted hover:text-secops-text"
                          onClick={() => setShowNewPassword(!showNewPassword)}
                        >
                          {showNewPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                        </button>
                      </div>
                      <div className="relative md:col-span-2">
                        <Input
                          label={t('settings.confirmPassword')}
                          type={showConfirmPassword ? 'text' : 'password'}
                          placeholder="••••••••"
                          value={passwords.confirm}
                          onChange={e => handlePasswordChange('confirm', e.target.value)}
                        />
                        <button
                          type="button"
                          className="absolute right-3 top-[38px] text-secops-muted hover:text-secops-text"
                          onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                        >
                          {showConfirmPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                        </button>
                      </div>
                    </div>
                    <Button variant="secondary" className="mt-4" onClick={handleChangePassword} loading={isSaving}>
                      <Key className="h-4 w-4 mr-2" />
                      {t('settings.updatePassword')}
                    </Button>
                  </div>

                  <div className="pt-4 border-t border-secops-border/50">
                    <h3 className="text-lg font-semibold text-secops-text mb-4">{t('settings.twoFactor')}</h3>
                    <div className="flex items-center justify-between p-4 bg-secops-card rounded-lg">
                      <div>
                        <p className="font-medium text-secops-text">{t('settings.twoFactor')}</p>
                        <p className="text-sm text-secops-muted">{t('settings.twoFactorDesc')}</p>
                      </div>
                      <Button variant="secondary">
                        <Shield className="h-4 w-4 mr-2" />
                        {t('settings.enable')}
                      </Button>
                    </div>
                  </div>

                  <div className="pt-4 border-t border-secops-border/50">
                    <h3 className="text-lg font-semibold text-secops-text mb-4">{t('settings.apiKeys')}</h3>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between p-4 bg-secops-card rounded-lg">
                        <div>
                          <p className="font-medium text-secops-text">API Key - Production</p>
                          <p className="text-sm text-secops-muted font-mono">sk_live_••••••••••••••••</p>
                        </div>
                        <div className="flex items-center gap-2">
                          <Button variant="ghost" size="sm"><Copy className="h-4 w-4" /></Button>
                          <Button variant="ghost" size="sm"><Trash2 className="h-4 w-4 text-red-400" /></Button>
                        </div>
                      </div>
                      <Button variant="outline" size="sm" className="w-full">
                        <Plus className="h-4 w-4 mr-2" />
                        {t('settings.createApiKey')}
                      </Button>
                    </div>
                  </div>
                </div>
              )}

              {/* Notifications Tab */}
              {activeTab === 'notifications' && (
                <div id="notifications-panel" role="tabpanel" aria-labelledby="notifications-tab" className="space-y-4">
                  <div className="space-y-4">
                    {[
                      { id: 'email', label: 'settings.notifications.email', desc: 'settings.notifications.emailDesc', enabled: true },
                      { id: 'push', label: 'settings.notifications.push', desc: 'settings.notifications.pushDesc', enabled: true },
                      { id: 'sms', label: 'settings.notifications.sms', desc: 'settings.notifications.smsDesc', enabled: false },
                      { id: 'webhook', label: 'settings.notifications.webhook', desc: 'settings.notifications.webhookDesc', enabled: false },
                    ].map((item) => (
                      <div key={item.id} className="flex items-center justify-between p-4 bg-secops-card rounded-lg">
                        <div className="flex-1">
                          <p className="font-medium text-secops-text">{t(item.label)}</p>
                          <p className="text-sm text-secops-muted">{t(item.desc)}</p>
                        </div>
                        <label className="relative inline-flex items-center cursor-pointer">
                          <input type="checkbox" defaultChecked={item.enabled} className="sr-only peer" />
                          <div className="w-11 h-6 bg-secops-border peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-500/30 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
                        </label>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Appearance Tab */}
              {activeTab === 'appearance' && (
                <div id="appearance-panel" role="tabpanel" aria-labelledby="appearance-tab" className="space-y-6">
                  <div>
                    <h3 className="text-lg font-semibold text-secops-text mb-4">{t('settings.theme')}</h3>
                    <div className="grid grid-cols-3 gap-4">
                      {['dark', 'light', 'system'].map((theme) => (
                        <button
                          key={theme}
                          className={clsx(
                            'p-4 rounded-xl border-2 transition-all',
                            'bg-secops-card border-secops-border/50 hover:border-primary-500/50'
                          )}
                        >
                          <div className="w-full h-16 rounded-lg bg-secops-dark border border-secops-border/50 mb-3" />
                          <span className="capitalize text-sm font-medium text-secops-text">{theme}</span>
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="pt-4 border-t border-secops-border/50">
                    <h3 className="text-lg font-semibold text-secops-text mb-4">{t('settings.language')}</h3>
                    <div className="flex items-center gap-4">
                      <Button
                        variant={language === 'en' ? 'primary' : 'secondary'}
                        onClick={() => language !== 'en' && toggleLanguage()}
                      >
                        <Globe className="h-4 w-4 mr-2" />
                        English
                      </Button>
                      <Button
                        variant={language === 'fa' ? 'primary' : 'secondary'}
                        onClick={() => language !== 'fa' && toggleLanguage()}
                      >
                        <Globe className="h-4 w-4 mr-2" />
                        فارسی
                      </Button>
                    </div>
                  </div>
                </div>
              )}

              {/* Integrations Tab */}
              {activeTab === 'integrations' && (
                <div id="integrations-panel" role="tabpanel" aria-labelledby="integrations-tab" className="space-y-4">
                  <div className="space-y-3">
                    {[
                      { name: 'Slack', desc: 'Send notifications to Slack channels', connected: true },
                      { name: 'Jira', desc: 'Create tickets from findings', connected: false },
                      { name: 'GitHub', desc: 'Link findings to repositories', connected: false },
                      { name: 'PagerDuty', desc: 'Escalate critical findings', connected: false },
                      { name: 'Microsoft Teams', desc: 'Team notifications', connected: false },
                    ].map((integration) => (
                      <div key={integration.name} className="flex items-center justify-between p-4 bg-secops-card rounded-lg">
                        <div className="flex items-center gap-4">
                          <div className="w-10 h-10 rounded-lg bg-primary-500/20 flex items-center justify-center">
                            <Wifi className="h-5 w-5 text-primary-400" />
                          </div>
                          <div>
                            <p className="font-medium text-secops-text">{integration.name}</p>
                            <p className="text-sm text-secops-muted">{integration.desc}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-3">
                          <span className="text-sm text-secops-muted">
                            {integration.connected ? t('settings.connected') : t('settings.notConnected')}
                          </span>
                          <Button variant={integration.connected ? 'ghost' : 'primary'} size="sm">
                            {integration.connected ? t('settings.disconnect') : t('settings.connect')}
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Advanced Tab */}
              {activeTab === 'advanced' && (
                <div id="advanced-panel" role="tabpanel" aria-labelledby="advanced-tab" className="space-y-6">
                  <div>
                    <h3 className="text-lg font-semibold text-secops-text mb-4">{t('settings.dataManagement')}</h3>
                    <div className="space-y-3">
                      <Button variant="outline" className="w-full justify-start gap-3">
                        <Download className="h-4 w-4" />
                        <span>{t('settings.exportData')}</span>
                      </Button>
                      <Button variant="outline" className="w-full justify-start gap-3">
                        <Upload className="h-4 w-4" />
                        <span>{t('settings.importData')}</span>
                      </Button>
                    </div>
                  </div>

                  <div className="pt-4 border-t border-secops-border/50">
                    <h3 className="text-lg font-semibold text-secops-text mb-4">{t('settings.dangerZone')}</h3>
                    <div className="space-y-3">
                      <Button variant="outline" className="w-full justify-start gap-3 text-red-400 border-red-500/30 hover:bg-red-500/10">
                        <Trash2 className="h-4 w-4" />
                        <span>{t('settings.deleteAccount')}</span>
                      </Button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default SettingsPage