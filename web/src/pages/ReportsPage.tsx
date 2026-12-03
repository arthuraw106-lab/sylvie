import { useState, useEffect } from 'react'
import { Plus, Search, Download, Eye, Share2, Trash2, FileText, RefreshCw } from 'lucide-react'
import { useLanguage } from '@/contexts/LanguageContext'
import { Button } from '@/components/ui/Button'
import { Input, Select } from '@/components/ui/Input'
import { Card, CardContent } from '@/components/ui/Card'
import { Table, Column } from '@/components/ui/Table'
import { StatusBadge, Badge } from '@/components/ui/Badge'
import { Modal } from '@/components/ui/Modal'
import { useToast } from '@/components/ui/Toaster'
import { api, Report, ReportDetail } from '@/services/api'

const typeLabels: Record<string, string> = {
  executive: 'Executive Summary',
  technical: 'Technical Detail',
  compliance: 'Compliance Report',
  penetration_test: 'Penetration Test',
  vulnerability_assessment: 'Vulnerability Assessment',
  web_app_test: 'Web Application Test',
  cloud_audit: 'Cloud Audit',
  red_team: 'Red Team',
}

const formatLabels: Record<string, string> = {
  pdf: 'PDF',
  html: 'HTML',
  json: 'JSON',
  docx: 'Word',
  markdown: 'Markdown',
}

const statusLabels: Record<string, string> = {
  draft: 'Draft',
  review: 'Review',
  final: 'Final',
  archived: 'Archived',
  completed: 'Completed',
  pending: 'Pending',
  failed: 'Failed',
}

export function ReportsPage() {
  const { t } = useLanguage()
  const toast = useToast()

  const [reports, setReports] = useState<Report[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedReport, setSelectedReport] = useState<ReportDetail | null>(null)
  const [showReportDetail, setShowReportDetail] = useState(false)

  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [generating, setGenerating] = useState(false)

  // Form states for generation
  const [genEngagementId, setGenEngagementId] = useState('')
  const [genType, setGenType] = useState('technical')
  const [genFormat, setGenFormat] = useState('json')
  const [genTimeFrom, setGenTimeFrom] = useState('')
  const [genTimeTo, setGenTimeTo] = useState('')
  const [genIncludeExecutive, setGenIncludeExecutive] = useState(true)
  const [genIncludeTechnical, setGenIncludeTechnical] = useState(true)
  const [genIncludeRemediation, setGenIncludeRemediation] = useState(false)
  const [genIncludeEvidence, setGenIncludeEvidence] = useState(false)

  // Load reports on mount
  useEffect(() => {
    loadReports()
  }, [])

  const loadReports = async () => {
    try {
      setLoading(true)
      const response = await api.reports.list()
      setReports(response.reports || [])
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('reports.loadError'))
    } finally {
      setLoading(false)
    }
  }

  const filteredReports = reports.filter(report => {
    const matchesSearch = report.title.toLowerCase().includes(search.toLowerCase()) ||
      (report.engagement_id && report.engagement_id.toLowerCase().includes(search.toLowerCase()))
    const matchesType = !typeFilter || report.type === typeFilter
    const matchesStatus = !statusFilter || report.status === statusFilter
    return matchesSearch && matchesType && matchesStatus
  })

  const handleGenerate = async () => {
    if (!genEngagementId) {
      toast.error(t('common.error'), t('reports.engagementRequired'))
      return
    }
    try {
      setGenerating(true)
      await api.reports.create({
        engagement_id: genEngagementId,
        type: genType,
        format: genFormat,
        time_range: {
          from: genTimeFrom || undefined,
          to: genTimeTo || undefined,
        },
        options: {
          include_executive: genIncludeExecutive,
          include_technical: genIncludeTechnical,
          include_remediation: genIncludeRemediation,
          include_evidence: genIncludeEvidence,
        },
      })
      toast.success(t('reports.generated'), t('common.success'))
      setShowCreateModal(false)
      loadReports()
      // Reset form
      setGenEngagementId('')
      setGenType('technical')
      setGenFormat('json')
      setGenTimeFrom('')
      setGenTimeTo('')
      setGenIncludeExecutive(true)
      setGenIncludeTechnical(true)
      setGenIncludeRemediation(false)
      setGenIncludeEvidence(false)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('reports.generateError'))
    } finally {
      setGenerating(false)
    }
  }

  const handleViewReport = async (reportId: string) => {
    try {
      const detail = await api.reports.get(reportId)
      setSelectedReport(detail)
      setShowReportDetail(true)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('reports.viewError'))
    }
  }

  const handleDownload = async (report: Report) => {
    try {
      // In real implementation, this would fetch the actual file from MinIO
      // For now, we'll show the content in the detail view
      await handleViewReport(report.report_id)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('reports.downloadError'))
    }
  }

  const handleDelete = async (reportId: string) => {
    if (!confirm(t('reports.confirmDelete'))) return
    try {
      // API doesn't have delete endpoint yet, just remove from local state
      setReports(prev => prev.filter(r => r.report_id !== reportId))
      toast.success(t('common.success'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('reports.deleteError'))
    }
  }

  const columns: Column<Report>[] = [
    { key: 'title', header: t('reports.name'), render: (row) => (
      <div>
        <p className="font-medium text-secops-text">{row.title}</p>
        <p className="text-sm text-secops-muted">{row.engagement_id?.slice(0, 8)}...</p>
      </div>
    )},
    { key: 'type', header: t('reports.type'), render: (row) => (
      <Badge variant="primary">{typeLabels[row.type] || row.type}</Badge>
    )},
    { key: 'status', header: t('reports.status'), render: (row) => (
      <StatusBadge status={row.status === 'final' || row.status === 'completed' ? 'completed' : row.status === 'draft' ? 'planning' : row.status === 'review' ? 'pending' : row.status === 'failed' ? 'failed' : 'planning'} />
    )},
    { key: 'format', header: t('reports.format'), render: (row) => (
      <Badge variant="outline">{formatLabels[row.format] || row.format.toUpperCase()}</Badge>
    )},
    { key: 'created_at', header: t('reports.created'), render: (row) => (
      <span className="text-sm text-secops-muted">{new Date(row.created_at).toLocaleDateString()}</span>
    )},
    { key: 'actions', header: t('reports.actions'), render: (row) => (
      <div className="flex items-center gap-1">
        <Button variant="ghost" size="sm" onClick={() => handleViewReport(row.report_id)}>
          <Eye className="h-4 w-4" />
        </Button>
        <Button variant="ghost" size="sm" onClick={() => handleDownload(row)}>
          <Download className="h-4 w-4" />
        </Button>
        <Button variant="ghost" size="sm" onClick={() => handleShare(row)}>
          <Share2 className="h-4 w-4" />
        </Button>
        <Button variant="ghost" size="sm" onClick={() => handleDelete(row.report_id)}>
          <Trash2 className="h-4 w-4 text-red-400" />
        </Button>
      </div>
    )},
  ]

  const handleShare = (report: Report) => {
    toast.info(t('reports.sharing'), report.title)
  }

  return (
    <div className="space-y-6 animate-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secops-text">{t('reports.title')}</h1>
          <p className="text-secops-muted mt-1">View and manage security reports</p>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={loadReports} disabled={loading}>
            <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
            {t('common.refresh')}
          </Button>
          <Button onClick={() => setShowCreateModal(true)} disabled={generating}>
            <Plus className="h-4 w-4 mr-2" />
            {t('reports.generate')}
          </Button>
        </div>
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
            value={typeFilter}
            onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setTypeFilter(e.target.value)}
            className="w-full sm:w-48"
            placeholder={t('reports.type')}
          >
            <option value="">{t('reports.type')}</option>
            <option value="executive">{typeLabels.executive}</option>
            <option value="technical">{typeLabels.technical}</option>
            <option value="compliance">{typeLabels.compliance}</option>
            <option value="penetration_test">{typeLabels.penetration_test}</option>
            <option value="vulnerability_assessment">{typeLabels.vulnerability_assessment}</option>
            <option value="web_app_test">{typeLabels.web_app_test}</option>
            <option value="cloud_audit">{typeLabels.cloud_audit}</option>
            <option value="red_team">{typeLabels.red_team}</option>
          </Select>
          <Select
            value={statusFilter}
            onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setStatusFilter(e.target.value)}
            className="w-full sm:w-40"
            placeholder={t('reports.status')}
          >
            <option value="">{t('reports.status')}</option>
            <option value="draft">{statusLabels.draft}</option>
            <option value="review">{statusLabels.review}</option>
            <option value="final">{statusLabels.final}</option>
            <option value="archived">{statusLabels.archived}</option>
            <option value="completed">{statusLabels.completed}</option>
            <option value="pending">{statusLabels.pending}</option>
            <option value="failed">{statusLabels.failed}</option>
          </Select>
        </div>
      </Card>

      {/* Reports Table */}
      <Card>
        <CardContent className="p-0">
          <Table
            columns={columns}
            data={filteredReports}
            keyExtractor={(row) => row.report_id}
            emptyMessage={t('reports.noReports')}
            loading={loading}
          />
        </CardContent>
      </Card>

      {/* Generate Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title={t('reports.generate')}
        description={t('reports.generateDesc')}
        size="lg"
      >
        <div className="space-y-4">
          <Input
            label={t('reports.engagementId')}
            placeholder={t('reports.engagementIdPlaceholder')}
            value={genEngagementId}
            onChange={e => setGenEngagementId(e.target.value)}
            required
          />
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Select label={t('reports.template')} value={genType} onChange={e => setGenType(e.target.value)}>
              <option value="executive">{typeLabels.executive}</option>
              <option value="technical">{typeLabels.technical}</option>
              <option value="compliance">{typeLabels.compliance}</option>
            </Select>
            <Select label={t('reports.format')} value={genFormat} onChange={e => setGenFormat(e.target.value)}>
              <option value="json">{formatLabels.json}</option>
              <option value="pdf">{formatLabels.pdf}</option>
              <option value="html">{formatLabels.html}</option>
              <option value="docx">{formatLabels.docx}</option>
              <option value="markdown">{formatLabels.markdown}</option>
            </Select>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label={t('reports.timeFrom')}
              type="datetime-local"
              value={genTimeFrom}
              onChange={e => setGenTimeFrom(e.target.value)}
            />
            <Input
              label={t('reports.timeTo')}
              type="datetime-local"
              value={genTimeTo}
              onChange={e => setGenTimeTo(e.target.value)}
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                className="rounded border-secops-border bg-secops-card text-primary-600 focus:ring-primary-500"
                checked={genIncludeExecutive}
                onChange={e => setGenIncludeExecutive(e.target.checked)}
              />
              <span>{t('reports.includeExecutiveSummary')}</span>
            </label>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                className="rounded border-secops-border bg-secops-card text-primary-600 focus:ring-primary-500"
                checked={genIncludeTechnical}
                onChange={e => setGenIncludeTechnical(e.target.checked)}
              />
              <span>{t('reports.includeTechnicalDetails')}</span>
            </label>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                className="rounded border-secops-border bg-secops-card text-primary-600 focus:ring-primary-500"
                checked={genIncludeRemediation}
                onChange={e => setGenIncludeRemediation(e.target.checked)}
              />
              <span>{t('reports.includeRemediation')}</span>
            </label>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                className="rounded border-secops-border bg-secops-card text-primary-600 focus:ring-primary-500"
                checked={genIncludeEvidence}
                onChange={e => setGenIncludeEvidence(e.target.checked)}
              />
              <span>{t('reports.includeEvidence')}</span>
            </label>
          </div>
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowCreateModal(false)} disabled={generating}>
              {t('common.cancel')}
            </Button>
            <Button type="button" onClick={handleGenerate} disabled={generating || !genEngagementId}>
              <FileText className="h-4 w-4 mr-2" />
              {generating ? t('common.generating') : t('reports.generate')}
            </Button>
          </div>
        </div>
      </Modal>

      {/* Report Detail Modal */}
      {showReportDetail && selectedReport && (
        <Modal
          isOpen={showReportDetail}
          onClose={() => setShowReportDetail(false)}
          title={selectedReport.title}
          description={`Report ID: ${selectedReport.report_id}`}
          size="xl"
        >
          <div className="space-y-4 max-h-[60vh] overflow-y-auto">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <label className="text-secops-muted">{t('reports.type')}</label>
                <p>{typeLabels[selectedReport.type] || selectedReport.type}</p>
              </div>
              <div>
                <label className="text-secops-muted">{t('reports.format')}</label>
                <p>{formatLabels[selectedReport.format] || selectedReport.format.toUpperCase()}</p>
              </div>
              <div>
                <label className="text-secops-muted">{t('reports.status')}</label>
                <p>{statusLabels[selectedReport.status] || selectedReport.status}</p>
              </div>
              <div>
                <label className="text-secops-muted">{t('reports.engagementId')}</label>
                <p className="font-mono">{selectedReport.engagement_id}</p>
              </div>
              <div>
                <label className="text-secops-muted">{t('reports.created')}</label>
                <p>{new Date(selectedReport.created_at).toLocaleString()}</p>
              </div>
              <div>
                <label className="text-secops-muted">{t('common.id')}</label>
                <p className="font-mono text-xs">{selectedReport.report_id}</p>
              </div>
            </div>
            <div className="border-t border-secops-border pt-4">
              <label className="text-sm text-secops-muted">{t('reports.content')}</label>
              <pre className="mt-2 p-4 bg-secops-bg rounded-lg text-xs overflow-x-auto max-h-96 text-secops-text">
                {JSON.stringify(selectedReport.content, null, 2)}
              </pre>
            </div>
          </div>
        </Modal>
      )}
    </div>
  )
}

export default ReportsPage