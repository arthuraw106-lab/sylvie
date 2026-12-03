import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { Plus, Search, Edit, Trash2, FileText, Calendar, ChevronLeft, Play, Pause, CheckCircle } from 'lucide-react'
import { useLanguage } from '@/contexts/LanguageContext'
import { useAuth } from '@/contexts/AuthContext'
import { Button } from '@/components/ui/Button'
import { Input, Select } from '@/components/ui/Input'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { Table, Column } from '@/components/ui/Table'
import { StatusBadge } from '@/components/ui/Badge'
import { Modal, ConfirmModal } from '@/components/ui/Modal'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useToast } from '@/components/ui/Toaster'
import { api, Engagement } from '@/services/api'

const engagementSchema = z.object({
  name: z.string().min(1, 'Name is required'),
  description: z.string().optional(),
})

type EngagementForm = z.infer<typeof engagementSchema>

const statusMap: Record<string, string> = {
  'planning': 'planning',
  'active': 'active',
  'paused': 'paused',
  'completed': 'completed',
  'cancelled': 'cancelled',
  'failed': 'failed',
}

const getStatusBadge = (status: string) => {
  const normalized = statusMap[status] || status
  return <StatusBadge status={normalized} />
}

export function EngagementsPage() {
  const { t } = useLanguage()
  const { user } = useAuth()
  const toast = useToast()
  const params = useParams()
  const isDetailView = !!params.id

  const [engagements, setEngagements] = useState<Engagement[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [showDeleteModal, setShowDeleteModal] = useState(false)
  const [deletingId, setDeletingId] = useState<string | null>(null)
  const [editingEngagement, setEditingEngagement] = useState<Engagement | null>(null)
  const [creating, setCreating] = useState(false)
  const [updating, setUpdating] = useState(false)

  // Fetch engagements on mount
  useEffect(() => {
    loadEngagements()
  }, [])

  const loadEngagements = async () => {
    try {
      setLoading(true)
      const data = await api.engagements.list({ status: statusFilter || undefined, search: search || undefined })
      setEngagements(data)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.loadError'))
    } finally {
      setLoading(false)
    }
  }

  const filteredEngagements = engagements.filter(eng => {
    const matchesSearch = eng.name.toLowerCase().includes(search.toLowerCase()) ||
      (eng.description?.toLowerCase().includes(search.toLowerCase()) ?? false)
    const matchesStatus = !statusFilter || eng.status === statusFilter
    return matchesSearch && matchesStatus
  })

  const columns: Column<Engagement>[] = [
    { key: 'name', header: t('engagements.name'), render: (row) => (
      <div>
        <p className="font-medium text-secops-text">{row.name}</p>
        <p className="text-sm text-secops-muted">{row.description || t('engagements.noDescription')}</p>
      </div>
    )},
    { key: 'status', header: t('engagements.status'), render: (row) => getStatusBadge(row.status) },
    { key: 'org_id', header: t('engagements.org'), render: (row) => (
      <span className="font-mono text-xs text-secops-muted">{row.org_id.slice(0, 8)}...</span>
    )},
    { key: 'created_at', header: t('engagements.created'), render: (row) => (
      <div className="flex items-center gap-1">
        <Calendar className="h-3 w-3 text-secops-muted" />
        <span>{new Date(row.created_at).toLocaleDateString()}</span>
      </div>
    )},
    { key: 'actions', header: t('engagements.actions'), render: (row) => (
      <div className="flex items-center gap-2">
        <Button variant="ghost" size="sm" asChild>
          <Link to={`/engagements/${row.id}`}>
            <FileText className="h-4 w-4" />
          </Link>
        </Button>
        <Button variant="ghost" size="sm" onClick={() => setEditingEngagement(row)} disabled={updating}>
          <Edit className="h-4 w-4" />
        </Button>
        <Button variant="ghost" size="sm" onClick={() => { setDeletingId(row.id); setShowDeleteModal(true) }}>
          <Trash2 className="h-4 w-4 text-red-400" />
        </Button>
        {row.status === 'planning' && (
          <Button variant="ghost" size="sm" onClick={() => handleStartEngagement(row.id)}>
            <Play className="h-4 w-4" />
          </Button>
        )}
        {row.status === 'active' && (
          <Button variant="ghost" size="sm" onClick={() => handlePauseEngagement(row.id)}>
            <Pause className="h-4 w-4" />
          </Button>
        )}
        {row.status === 'active' && (
          <Button variant="ghost" size="sm" onClick={() => handleCompleteEngagement(row.id)}>
            <CheckCircle className="h-4 w-4 text-green-400" />
          </Button>
        )}
      </div>
    )},
  ]

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<EngagementForm>({
    resolver: zodResolver(engagementSchema),
    defaultValues: { name: '', description: '' },
  })

  const onCreateSubmit = handleSubmit(async (data: EngagementForm) => {
    try {
      setCreating(true)
      const newEngagement = await api.engagements.create({
        ...data,
        org_id: user?.organization_id,
        created_by: user?.id,
      })
      setEngagements(prev => [newEngagement, ...prev])
      toast.success(t('engagements.create'), t('common.success'))
      setShowCreateModal(false)
      reset()
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.createError'))
    } finally {
      setCreating(false)
    }
  })

  const onUpdateSubmit = handleSubmit(async (data: EngagementForm) => {
    if (!editingEngagement) return
    try {
      setUpdating(true)
      const updated = await api.engagements.update(editingEngagement.id, data)
      setEngagements(prev => prev.map(e => e.id === editingEngagement.id ? updated : e))
      toast.success(t('common.success'), t('common.success'))
      setEditingEngagement(null)
      reset()
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.updateError'))
    } finally {
      setUpdating(false)
    }
  })

  const handleStartEngagement = async (id: string) => {
    try {
      await api.engagements.start(id)
      setEngagements(prev => prev.map(e => e.id === id ? { ...e, status: 'active' } : e))
      toast.success(t('engagements.started'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.startError'))
    }
  }

  const handlePauseEngagement = async (id: string) => {
    try {
      await api.engagements.pause(id)
      setEngagements(prev => prev.map(e => e.id === id ? { ...e, status: 'paused' } : e))
      toast.success(t('engagements.paused'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.pauseError'))
    }
  }

  const handleCompleteEngagement = async (id: string) => {
    try {
      await api.engagements.complete(id)
      setEngagements(prev => prev.map(e => e.id === id ? { ...e, status: 'completed' } : e))
      toast.success(t('engagements.completed'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.completeError'))
    }
  }

  const confirmDelete = async () => {
    if (!deletingId) return
    try {
      await api.engagements.delete(deletingId)
      setEngagements(prev => prev.filter(e => e.id !== deletingId))
      toast.success(t('common.success'), t('common.success'))
      setShowDeleteModal(false)
      setDeletingId(null)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.deleteError'))
    }
  }

  if (isDetailView) {
    return <EngagementDetailPage engagementId={params.id!} />
  }

  return (
    <div className="space-y-6 animate-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secops-text">{t('engagements.title')}</h1>
          <p className="text-secops-muted mt-1">Manage your security engagements</p>
        </div>
        <Button onClick={() => setShowCreateModal(true)} disabled={creating}>
          <Plus className="h-4 w-4 mr-2" />
          {t('engagements.new')}
        </Button>
      </div>

      {/* Search and Filters */}
      <Card padding="sm">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-secops-muted" />
            <Input
              placeholder={t('common.search')}
              value={search}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearch(e.target.value)}
              className="pl-10"
            />
          </div>
          <Select
            value={statusFilter}
            onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setStatusFilter(e.target.value)}
            className="w-full sm:w-48"
            placeholder={t('engagements.status')}
          >
            <option value="">{t('engagements.status')}</option>
            <option value="planning">{t('status.planning')}</option>
            <option value="active">{t('status.active')}</option>
            <option value="paused">{t('status.paused')}</option>
            <option value="completed">{t('status.completed')}</option>
            <option value="cancelled">{t('status.cancelled')}</option>
            <option value="failed">{t('status.failed')}</option>
          </Select>
        </div>
      </Card>

      {/* Engagements Table */}
      <Card>
        <CardContent className="p-0">
          <Table
            columns={columns}
            data={filteredEngagements}
            keyExtractor={(row) => row.id}
            emptyMessage={t('engagements.noEngagements')}
            loading={loading}
          />
        </CardContent>
      </Card>

      {/* Create Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title={t('engagements.createTitle')}
        description={t('engagements.createDesc')}
      >
        <form onSubmit={onCreateSubmit} className="space-y-4">
          <Input label={t('engagements.name')} placeholder={t('engagements.namePlaceholder')} error={errors.name?.message} {...register('name')} />
          <Input label={t('engagements.description')} placeholder={t('engagements.descriptionPlaceholder')} {...register('description')} />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowCreateModal(false)} disabled={creating}>
              {t('common.cancel')}
            </Button>
            <Button type="submit" disabled={creating}>
              {creating ? t('common.creating') : t('engagements.create')}
            </Button>
          </div>
        </form>
      </Modal>

      {/* Edit Modal */}
      {editingEngagement && (
        <Modal
          isOpen={true}
          onClose={() => setEditingEngagement(null)}
          title={t('common.edit')}
        >
          <form onSubmit={onUpdateSubmit} className="space-y-4">
            <Input label={t('engagements.name')} placeholder={t('engagements.namePlaceholder')} defaultValue={editingEngagement.name} {...register('name')} />
            <Input label={t('engagements.description')} placeholder={t('engagements.descriptionPlaceholder')} defaultValue={editingEngagement.description || ''} {...register('description')} />
            <div className="flex justify-end gap-3 pt-4">
              <Button variant="secondary" type="button" onClick={() => setEditingEngagement(null)} disabled={updating}>
                {t('common.cancel')}
              </Button>
              <Button type="submit" disabled={updating}>
                {updating ? t('common.updating') : t('common.save')}
              </Button>
            </div>
          </form>
        </Modal>
      )}

      {/* Delete Confirm Modal */}
      <ConfirmModal
        isOpen={showDeleteModal}
        onClose={() => { setShowDeleteModal(false); setDeletingId(null) }}
        onConfirm={confirmDelete}
        title={t('common.delete')}
        message="Are you sure you want to delete this engagement? This action cannot be undone."
        variant="danger"
      />
    </div>
  )
}

function EngagementDetailPage({ engagementId }: { engagementId: string }) {
  const { t } = useLanguage()
  const [engagement, setEngagement] = useState<Engagement | null>(null)
  const [conversations, setConversations] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const toast = useToast()

  useEffect(() => {
    loadDetail()
  }, [engagementId])

  const loadDetail = async () => {
    try {
      setLoading(true)
      const [eng, convs] = await Promise.all([
        api.engagements.get(engagementId),
        api.conversations.list(engagementId),
      ])
      setEngagement(eng)
      setConversations(convs)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('engagements.loadDetailError'))
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    )
  }

  if (!engagement) {
    return (
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Engagement Not Found</CardTitle>
            <CardDescription>The engagement you're looking for doesn't exist.</CardDescription>
          </CardHeader>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <Button variant="secondary" asChild>
          <Link to="/engagements">
            <ChevronLeft className="h-4 w-4 mr-2" />
            Back
          </Link>
        </Button>
        <h1 className="text-2xl font-bold">{engagement.name}</h1>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Engagement Details</CardTitle>
          <CardDescription>ID: {engagement.id}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm text-secops-muted">{t('engagements.status')}</label>
              <div className="mt-1">{getStatusBadge(engagement.status)}</div>
            </div>
            <div>
              <label className="text-sm text-secops-muted">{t('engagements.org')}</label>
              <div className="mt-1 font-mono text-sm">{engagement.org_id}</div>
            </div>
            <div>
              <label className="text-sm text-secops-muted">{t('engagements.created')}</label>
              <div className="mt-1">{new Date(engagement.created_at).toLocaleString()}</div>
            </div>
            <div>
              <label className="text-sm text-secops-muted">{t('engagements.updated')}</label>
              <div className="mt-1">{new Date(engagement.updated_at).toLocaleString()}</div>
            </div>
          </div>
          {engagement.description && (
            <div>
              <label className="text-sm text-secops-muted">{t('engagements.description')}</label>
              <p className="mt-1 text-secops-text">{engagement.description}</p>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Conversations</CardTitle>
          <CardDescription>{conversations.length} conversations</CardDescription>
        </CardHeader>
        <CardContent>
          {conversations.length === 0 ? (
            <p className="text-secops-muted text-center py-8">No conversations yet</p>
          ) : (
            <Table
              columns={[
                { key: 'title', header: t('conversations.title'), render: (row) => <p className="font-medium">{row.title}</p> },
                { key: 'created_at', header: t('conversations.created'), render: (row) => new Date(row.created_at).toLocaleString() },
              ]}
              data={conversations}
              keyExtractor={(row) => row.id}
              emptyMessage={t('conversations.noConversations')}
            />
          )}
        </CardContent>
      </Card>
    </div>
  )
}

export default EngagementsPage