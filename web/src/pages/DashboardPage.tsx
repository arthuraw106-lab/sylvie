import { Link } from 'react-router-dom'
import { Shield, CheckCircle, AlertTriangle, Plus, Activity, Clock, FlaskConical, FileText, Settings, Loader2 } from 'lucide-react'
import { useLanguage } from '@/contexts/LanguageContext'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { clsx } from 'clsx'
import { useState, useEffect } from 'react'
import { api, Engagement, LabInstance, Report } from '@/services/api'
import { useToast } from '@/components/ui/Toaster'

interface DashboardStats {
  totalEngagements: number
  activeEngagements: number
  completedEngagements: number
  totalFindings: number
  totalLabInstances: number
  runningLabInstances: number
  totalReports: number
}

interface RecentActivityItem {
  id: string
  action: string
  target: string
  time: string
  type: 'create' | 'scan' | 'report' | 'lab' | 'approval' | 'engagement'
}

export function DashboardPage() {
  const { t } = useLanguage()
  const toast = useToast()
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState<DashboardStats>({
    totalEngagements: 0,
    activeEngagements: 0,
    completedEngagements: 0,
    totalFindings: 0,
    totalLabInstances: 0,
    runningLabInstances: 0,
    totalReports: 0,
  })
  const [recentActivity, setRecentActivity] = useState<RecentActivityItem[]>([])

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      const [engagements, instances, reports] = await Promise.all([
        api.engagements.list().catch(() => []),
        api.lab.instances.list().catch(() => []),
        api.reports.list().catch(() => ({ reports: [] })),
      ])

      const engagementList = engagements as Engagement[]
      const instanceList = instances as LabInstance[]
      const reportList = (reports as any).reports || []

      // Calculate stats
      const activeEngagements = engagementList.filter(e => e.status === 'active').length
      const completedEngagements = engagementList.filter(e => e.status === 'completed').length
      const runningInstances = instanceList.filter(i => i.status === 'running').length

      // Mock findings count (would come from audit/findings service)
      const totalFindings = engagementList.length * 5 // placeholder

      setStats({
        totalEngagements: engagementList.length,
        activeEngagements,
        completedEngagements,
        totalFindings,
        totalLabInstances: instanceList.length,
        runningLabInstances: runningInstances,
        totalReports: reportList.length,
      })

      // Recent activity from real data
      const activity: RecentActivityItem[] = [
        ...engagementList.slice(0, 3).map(e => ({
          id: e.id,
          action: t('activity.engagementCreated') || 'Engagement created',
          target: e.name,
          time: formatRelativeTime(e.created_at),
          type: 'engagement' as const,
        })),
        ...instanceList.slice(0, 2).map(i => ({
          id: i.id,
          action: t('activity.labInstanceCreated') || 'Lab instance created',
          target: i.id.slice(0, 8),
          time: formatRelativeTime(i.created_at),
          type: 'lab' as const,
        })),
        ...reportList.slice(0, 2).map((r: Report) => ({
          id: r.report_id,
          action: t('activity.reportGenerated') || 'Report generated',
          target: r.title,
          time: formatRelativeTime(r.created_at),
          type: 'report' as const,
        })),
      ].sort((a, b) => new Date(b.time).getTime() - new Date(a.time).getTime()).slice(0, 5)

      setRecentActivity(activity)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('dashboard.loadError'))
    } finally {
      setLoading(false)
    }
  }

  const formatRelativeTime = (isoString: string) => {
    const date = new Date(isoString)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffMins = Math.floor(diffMs / 60000)
    const diffHours = Math.floor(diffMs / 3600000)
    const diffDays = Math.floor(diffMs / 86400000)

    if (diffMins < 1) return 'just now'
    if (diffMins < 60) return `${diffMins}m ago`
    if (diffHours < 24) return `${diffHours}h ago`
    if (diffDays < 7) return `${diffDays}d ago`
    return date.toLocaleDateString()
  }

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'engagement': return <Shield className="h-4 w-4 text-blue-400" />
      case 'scan': return <Activity className="h-4 w-4 text-green-400" />
      case 'report': return <FileText className="h-4 w-4 text-purple-400" />
      case 'lab': return <FlaskConical className="h-4 w-4 text-orange-400" />
      case 'approval': return <AlertTriangle className="h-4 w-4 text-yellow-400" />
      default: return <Clock className="h-4 w-4 text-secops-muted" />
    }
  }

  const statCards = [
    { key: 'dashboard.totalEngagements', icon: Shield, color: 'text-blue-400', bg: 'bg-blue-500/10', value: stats.totalEngagements, change: '+0', trend: 'up' as const },
    { key: 'dashboard.activeEngagements', icon: Activity, color: 'text-green-400', bg: 'bg-green-500/10', value: stats.activeEngagements, change: '+0', trend: 'up' as const },
    { key: 'dashboard.completedEngagements', icon: CheckCircle, color: 'text-purple-400', bg: 'bg-purple-500/10', value: stats.completedEngagements, change: '+0', trend: 'up' as const },
    { key: 'dashboard.totalFindings', icon: AlertTriangle, color: 'text-orange-400', bg: 'bg-orange-500/10', value: stats.totalFindings, change: '+0', trend: 'up' as const },
  ]

  if (loading) {
    return (
      <div className="space-y-6 animate-in">
        <div className="flex items-center justify-center h-64">
          <Loader2 className="animate-spin h-8 w-8 text-primary-600" />
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6 animate-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secops-text">{t('dashboard.title')}</h1>
          <p className="text-secops-muted mt-1">{t('dashboard.welcome')}</p>
        </div>
        <div className="flex gap-3">
          <Button variant="secondary" size="sm" asChild>
            <Link to="/labs">
              <Plus className="h-4 w-4 mr-2" />
              {t('dashboard.newLab')}
            </Link>
          </Button>
          <Button size="sm" asChild>
            <Link to="/engagements/new">
              <Plus className="h-4 w-4 mr-2" />
              {t('dashboard.newEngagement')}
            </Link>
          </Button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((stat, index) => {
          const Icon = stat.icon
          return (
            <Card key={stat.key} hover className="animate-in" style={{ animationDelay: `${index * 100}ms` }}>
              <CardContent className="p-6">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm text-secops-muted">{t(stat.key)}</p>
                    <p className="text-3xl font-bold text-secops-text mt-1">{stat.value}</p>
                    <div className="flex items-center gap-1 mt-2">
                      <Activity className={'h-3 w-3 ' + (stat.trend === 'up' ? 'text-green-400' : 'text-red-400')} />
                      <span className={'text-sm font-medium ' + (stat.trend === 'up' ? 'text-green-400' : 'text-red-400')}>
                        {stat.change} from last period
                      </span>
                    </div>
                  </div>
                  <div className={clsx('p-3 rounded-xl', stat.bg, stat.color)}>
                    <Icon className="h-6 w-6" />
                  </div>
                </div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Recent Activity & Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Activity */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>{t('dashboard.recentActivity')}</CardTitle>
            <CardDescription>Latest events across your engagements</CardDescription>
          </CardHeader>
          <CardContent className="p-0">
            <div className="divide-y divide-secops-border/50">
              {recentActivity.length === 0 ? (
                <div className="p-8 text-center text-secops-muted">
                  {t('dashboard.noActivity')}
                </div>
              ) : (
                recentActivity.map((activity) => (
                  <div key={activity.id} className="p-4 hover:bg-secops-card/30 transition-colors flex items-start gap-4">
                    <div className="p-2 rounded-lg bg-secops-dark">{getActivityIcon(activity.type)}</div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-secops-text">{activity.action}</p>
                      <p className="text-sm text-secops-muted truncate">{activity.target}</p>
                    </div>
                    <span className="text-xs text-secops-muted whitespace-nowrap">{activity.time}</span>
                  </div>
                ))
              )}
            </div>
            <div className="p-4 border-t border-secops-border/50">
              <Button variant="ghost" size="sm" className="w-full" asChild>
                <Link to="/engagements">{t('dashboard.viewAll')}</Link>
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>{t('dashboard.quickActions')}</CardTitle>
            <CardDescription>Common tasks and shortcuts</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button variant="secondary" className="w-full justify-start gap-3" asChild>
              <Link to="/engagements/new">
                <Shield className="h-4 w-4" />
                <span>{t('dashboard.newEngagement')}</span>
              </Link>
            </Button>
            <Button variant="secondary" className="w-full justify-start gap-3" asChild>
              <Link to="/labs">
                <FlaskConical className="h-4 w-4" />
                <span>{t('dashboard.newLab')}</span>
              </Link>
            </Button>
            <Button variant="secondary" className="w-full justify-start gap-3" asChild>
              <Link to="/reports">
                <FileText className="h-4 w-4" />
                <span>{t('nav.reports')}</span>
              </Link>
            </Button>
            <Button variant="secondary" className="w-full justify-start gap-3" asChild>
              <Link to="/settings">
                <Settings className="h-4 w-4" />
                <span>{t('nav.settings')}</span>
              </Link>
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* Additional Stats Row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card hover>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-secops-muted">{t('dashboard.labInstances')}</p>
                <p className="text-3xl font-bold text-secops-text mt-1">{stats.totalLabInstances}</p>
                <p className="text-sm text-green-400 mt-1">{stats.runningLabInstances} running</p>
              </div>
              <div className="p-3 rounded-xl bg-purple-500/10 text-purple-400">
                <FlaskConical className="h-6 w-6" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card hover>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-secops-muted">{t('dashboard.totalReports')}</p>
                <p className="text-3xl font-bold text-secops-text mt-1">{stats.totalReports}</p>
              </div>
              <div className="p-3 rounded-xl bg-pink-500/10 text-pink-400">
                <FileText className="h-6 w-6" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card hover>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-secops-muted">{t('dashboard.engagementSuccessRate')}</p>
                <p className="text-3xl font-bold text-secops-text mt-1">
                  {stats.totalEngagements > 0
                    ? Math.round((stats.completedEngagements / stats.totalEngagements) * 100) + '%'
                    : '0%'}
                </p>
              </div>
              <div className="p-3 rounded-xl bg-emerald-500/10 text-emerald-400">
                <CheckCircle className="h-6 w-6" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default DashboardPage