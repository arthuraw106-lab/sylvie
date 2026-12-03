import { useState, useEffect } from 'react'
import { Plus, Search, Play, Square, RotateCcw, ExternalLink, Trash2, Edit } from 'lucide-react'
import { useLanguage } from '@/contexts/LanguageContext'
import { useAuth } from '@/contexts/AuthContext'
import { Button } from '@/components/ui/Button'
import { Input, Select } from '@/components/ui/Input'
import { Card, CardContent } from '@/components/ui/Card'
import { Table, Column } from '@/components/ui/Table'
import { Badge, StatusBadge } from '@/components/ui/Badge'
import { Modal } from '@/components/ui/Modal'
import { useToast } from '@/components/ui/Toaster'
import { api, LabRange, LabScenario, LabInstance } from '@/services/api'

const categoryLabels: Record<string, string> = {
  recon: 'Reconnaissance',
  vuln_scan: 'Vulnerability Scan',
  exploitation: 'Exploitation',
  post_exploit: 'Post Exploitation',
  reporting: 'Reporting',
  web: 'Web Application',
  ad: 'Active Directory',
  cloud: 'Cloud',
  wireless: 'Wireless',
  mobile: 'Mobile',
}

const difficultyLabels: Record<string, string> = {
  beginner: 'Beginner',
  intermediate: 'Intermediate',
  advanced: 'Advanced',
}

export function LabsPage() {
  const { t } = useLanguage()
  const { user } = useAuth()
  const toast = useToast()

  const [ranges, setRanges] = useState<LabRange[]>([])
  const [scenarios, setScenarios] = useState<LabScenario[]>([])
  const [instances, setInstances] = useState<LabInstance[]>([])
  const [loadingRanges, setLoadingRanges] = useState(true)
  const [loadingScenarios, setLoadingScenarios] = useState(true)
  const [loadingInstances, setLoadingInstances] = useState(true)

  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [activeTab, setActiveTab] = useState<'instances' | 'ranges' | 'scenarios'>('instances')

  // Form states
  const [newRange, setNewRange] = useState({ name: '', description: '', network_cidr: '', gateway_ip: '', dns_servers: '' })
  const [newScenario, setNewScenario] = useState({ name: '', description: '', category: 'recon', difficulty: 'beginner' })
  const [newInstance, setNewInstance] = useState({ lab_range_id: '', scenario_id: '', engagement_id: '' })
  const [creating, setCreating] = useState(false)

  // Load all data on mount
  useEffect(() => {
    loadRanges()
    loadScenarios()
    loadInstances()
  }, [])

  const loadRanges = async () => {
    try {
      setLoadingRanges(true)
      const data = await api.lab.ranges.list()
      setRanges(data)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.loadRangesError'))
    } finally {
      setLoadingRanges(false)
    }
  }

  const loadScenarios = async () => {
    try {
      setLoadingScenarios(true)
      const data = await api.lab.scenarios.list()
      setScenarios(data)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.loadScenariosError'))
    } finally {
      setLoadingScenarios(false)
    }
  }

  const loadInstances = async () => {
    try {
      setLoadingInstances(true)
      const data = await api.lab.instances.list()
      setInstances(data)
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.loadInstancesError'))
    } finally {
      setLoadingInstances(false)
    }
  }

  const filteredRanges = ranges.filter(range => {
    const matchesSearch = range.name.toLowerCase().includes(search.toLowerCase()) ||
      range.network_cidr.toLowerCase().includes(search.toLowerCase())
    return matchesSearch
  })

  const filteredScenarios = scenarios.filter(scenario => {
    const matchesSearch = scenario.name.toLowerCase().includes(search.toLowerCase()) ||
      scenario.category.toLowerCase().includes(search.toLowerCase())
    const matchesCategory = !categoryFilter || scenario.category === categoryFilter
    return matchesSearch && matchesCategory
  })

  const filteredInstances = instances.filter(instance => {
    const matchesSearch = instance.id.toLowerCase().includes(search.toLowerCase()) ||
      instance.lab_range_id.toLowerCase().includes(search.toLowerCase())
    const matchesStatus = !statusFilter || instance.status === statusFilter
    return matchesSearch && matchesStatus
  })

  const handleCreateRange = async () => {
    try {
      setCreating(true)
      const range = await api.lab.ranges.create({
        name: newRange.name,
        description: newRange.description,
        network_cidr: newRange.network_cidr,
        gateway_ip: newRange.gateway_ip || undefined,
        dns_servers: newRange.dns_servers ? newRange.dns_servers.split(',').map(s => s.trim()) : [],
      })
      setRanges(prev => [range, ...prev])
      toast.success(t('labs.rangeCreated'), t('common.success'))
      setShowCreateModal(false)
      setNewRange({ name: '', description: '', network_cidr: '', gateway_ip: '', dns_servers: '' })
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.createRangeError'))
    } finally {
      setCreating(false)
    }
  }

  const handleCreateScenario = async () => {
    try {
      setCreating(true)
      const scenario = await api.lab.scenarios.create({
        name: newScenario.name,
        description: newScenario.description,
        category: newScenario.category,
        difficulty: newScenario.difficulty,
      })
      setScenarios(prev => [scenario, ...prev])
      toast.success(t('labs.scenarioCreated'), t('common.success'))
      setShowCreateModal(false)
      setNewScenario({ name: '', description: '', category: 'recon', difficulty: 'beginner' })
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.createScenarioError'))
    } finally {
      setCreating(false)
    }
  }

  const handleCreateInstance = async () => {
    if (!user) return
    try {
      setCreating(true)
      const instance = await api.lab.instances.create({
        lab_range_id: newInstance.lab_range_id,
        scenario_id: newInstance.scenario_id,
        engagement_id: newInstance.engagement_id || undefined,
        created_by: user.id,
      })
      setInstances(prev => [instance, ...prev])
      toast.success(t('labs.instanceCreated'), t('common.success'))
      setShowCreateModal(false)
      setNewInstance({ lab_range_id: '', scenario_id: '', engagement_id: '' })
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.createInstanceError'))
    } finally {
      setCreating(false)
    }
  }

  const handleStartInstance = async (id: string) => {
    try {
      await api.lab.instances.start(id)
      setInstances(prev => prev.map(i => i.id === id ? { ...i, status: 'running' } : i))
      toast.success(t('labs.starting'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.startError'))
    }
  }

  const handleStopInstance = async (id: string) => {
    try {
      await api.lab.instances.stop(id)
      setInstances(prev => prev.map(i => i.id === id ? { ...i, status: 'stopped' } : i))
      toast.success(t('labs.stopping'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.stopError'))
    }
  }

  const handleRestartInstance = async (id: string) => {
    try {
      await api.lab.instances.stop(id)
      await api.lab.instances.start(id)
      setInstances(prev => prev.map(i => i.id === id ? { ...i, status: 'running' } : i))
      toast.success(t('labs.restarting'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.restartError'))
    }
  }

  const handleDeleteInstance = async (id: string) => {
    if (!confirm(t('labs.confirmDelete'))) return
    try {
      await api.lab.instances.delete(id)
      setInstances(prev => prev.filter(i => i.id !== id))
      toast.success(t('common.success'), t('common.success'))
    } catch (error: any) {
      toast.error(t('common.error'), error.message || t('labs.deleteError'))
    }
  }

  const getStatusBadge = (status: string) => {
    return <StatusBadge status={status === 'running' ? 'active' : status === 'error' ? 'failed' : status === 'stopped' ? 'completed' : status === 'provisioning' ? 'pending' : 'planning'} />
  }

  const rangeColumns: Column<LabRange>[] = [
    { key: 'name', header: t('labs.name'), render: (row) => (
      <div>
        <p className="font-medium text-secops-text">{row.name}</p>
        <p className="text-sm text-secops-muted">{row.network_cidr}</p>
      </div>
    )},
    { key: 'status', header: t('labs.status'), render: (row) => getStatusBadge(row.status) },
    { key: 'gateway_ip', header: t('labs.gateway'), render: (row) => (
      <span className="font-mono text-sm text-secops-muted">{row.gateway_ip || '-'}</span>
    )},
    { key: 'created_at', header: t('labs.created'), render: (row) => (
      <span className="text-sm text-secops-muted">{new Date(row.created_at).toLocaleDateString()}</span>
    )},
    { key: 'actions', header: t('labs.actions'), render: (row) => (
      <div className="flex items-center gap-1">
        <Button variant="ghost" size="sm">
          <Edit className="h-4 w-4" />
        </Button>
        <Button variant="ghost" size="sm" onClick={() => handleDeleteRange(row.id)}>
          <Trash2 className="h-4 w-4 text-red-400" />
        </Button>
      </div>
    )},
  ]

  const scenarioColumns: Column<LabScenario>[] = [
    { key: 'name', header: t('labs.name'), render: (row) => (
      <div>
        <p className="font-medium text-secops-text">{row.name}</p>
        <p className="text-sm text-secops-muted">{row.description || '-'}</p>
      </div>
    )},
    { key: 'category', header: t('labs.category'), render: (row) => (
      <Badge variant="primary">{categoryLabels[row.category] || row.category}</Badge>
    )},
    { key: 'difficulty', header: t('labs.difficulty'), render: (row) => (
      <Badge variant="outline">{difficultyLabels[row.difficulty] || row.difficulty}</Badge>
    )},
    { key: 'estimated_duration_minutes', header: t('labs.duration'), render: (row) => (
      <span className="text-sm text-secops-muted">{row.estimated_duration_minutes} min</span>
    )},
    { key: 'actions', header: t('labs.actions'), render: (row) => (
      <div className="flex items-center gap-1">
        <Button variant="ghost" size="sm">
          <Edit className="h-4 w-4" />
        </Button>
        <Button variant="ghost" size="sm" onClick={() => handleDeleteScenario(row.id)}>
          <Trash2 className="h-4 w-4 text-red-400" />
        </Button>
      </div>
    )},
  ]

  const instanceColumns: Column<LabInstance>[] = [
    { key: 'id', header: t('labs.instance'), render: (row) => (
      <span className="font-mono text-sm">{row.id.slice(0, 8)}...</span>
    )},
    { key: 'lab_range_id', header: t('labs.range'), render: (row) => {
      const range = ranges.find(r => r.id === row.lab_range_id)
      return <span className="font-mono text-sm text-secops-muted">{range?.name || row.lab_range_id.slice(0, 8)}...</span>
    }},
    { key: 'scenario_id', header: t('labs.scenario'), render: (row) => {
      const scenario = scenarios.find(s => s.id === row.scenario_id)
      return <span className="text-sm text-secops-muted">{scenario?.name || row.scenario_id.slice(0, 8)}...</span>
    }},
    { key: 'status', header: t('labs.status'), render: (row) => getStatusBadge(row.status) },
    { key: 'allocated_cidr', header: t('labs.ip'), render: (row) => (
      <span className="font-mono text-sm text-secops-muted">{row.allocated_cidr || '-'}</span>
    )},
    { key: 'created_at', header: t('labs.started'), render: (row) => (
      <span className="text-sm text-secops-muted">{new Date(row.created_at).toLocaleString()}</span>
    )},
    { key: 'actions', header: t('labs.actions'), render: (row) => (
      <div className="flex items-center gap-1">
        {row.status === 'running' ? (
          <>
            <Button variant="ghost" size="sm" onClick={() => handleStopInstance(row.id)}>
              <Square className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="sm" onClick={() => handleRestartInstance(row.id)}>
              <RotateCcw className="h-4 w-4" />
            </Button>
          </>
        ) : row.status === 'ready' || row.status === 'stopped' || row.status === 'provisioning' ? (
          <Button variant="primary" size="sm" onClick={() => handleStartInstance(row.id)}>
            <Play className="h-4 w-4 mr-1" />
            {t('labs.start')}
          </Button>
        ) : (
          <Button variant="ghost" size="sm" onClick={() => handleRestartInstance(row.id)}>
            <RotateCcw className="h-4 w-4" />
          </Button>
        )}
        <Button variant="ghost" size="sm" asChild>
          <a href={`http://${row.allocated_cidr?.split('/')[0] || 'localhost'}`} target="_blank" rel="noopener noreferrer">
            <ExternalLink className="h-4 w-4" />
          </a>
        </Button>
        <Button variant="ghost" size="sm" onClick={() => handleDeleteInstance(row.id)}>
          <Trash2 className="h-4 w-4 text-red-400" />
        </Button>
      </div>
    )},
  ]

  const renderTabContent = () => {
    switch (activeTab) {
      case 'ranges':
        return (
          <>
            <Card>
              <CardContent className="p-0">
                <Table
                  columns={rangeColumns}
                  data={filteredRanges}
                  keyExtractor={(row) => row.id}
                  emptyMessage={t('labs.noRanges')}
                  loading={loadingRanges}
                />
              </CardContent>
            </Card>
            <Modal
              isOpen={showCreateModal}
              onClose={() => setShowCreateModal(false)}
              title={t('labs.newRange')}
              description={t('labs.newRangeDesc')}
            >
              <div className="space-y-4">
                <Input label={t('labs.name')} placeholder={t('labs.namePlaceholder')} value={newRange.name} onChange={e => setNewRange({...newRange, name: e.target.value})} />
                <Input label={t('labs.description')} placeholder={t('labs.descriptionPlaceholder')} value={newRange.description} onChange={e => setNewRange({...newRange, description: e.target.value})} />
                <Input label={t('labs.networkCidr')} placeholder="10.0.0.0/16" value={newRange.network_cidr} onChange={e => setNewRange({...newRange, network_cidr: e.target.value})} />
                <Input label={t('labs.gatewayIp')} placeholder="10.0.0.1" value={newRange.gateway_ip} onChange={e => setNewRange({...newRange, gateway_ip: e.target.value})} />
                <Input label={t('labs.dnsServers')} placeholder="8.8.8.8, 8.8.4.4" value={newRange.dns_servers} onChange={e => setNewRange({...newRange, dns_servers: e.target.value})} />
                <div className="flex justify-end gap-3 pt-4">
                  <Button variant="secondary" type="button" onClick={() => setShowCreateModal(false)} disabled={creating}>
                    {t('common.cancel')}
                  </Button>
                  <Button type="button" onClick={handleCreateRange} disabled={creating}>
                    {creating ? t('common.creating') : t('labs.create')}
                  </Button>
                </div>
              </div>
            </Modal>
          </>
        )
      case 'scenarios':
        return (
          <>
            <Card>
              <CardContent className="p-0">
                <Table
                  columns={scenarioColumns}
                  data={filteredScenarios}
                  keyExtractor={(row) => row.id}
                  emptyMessage={t('labs.noScenarios')}
                  loading={loadingScenarios}
                />
              </CardContent>
            </Card>
            <Modal
              isOpen={showCreateModal}
              onClose={() => setShowCreateModal(false)}
              title={t('labs.newScenario')}
              description={t('labs.newScenarioDesc')}
              size="lg"
            >
              <div className="space-y-4">
                <Input label={t('labs.name')} placeholder={t('labs.namePlaceholder')} value={newScenario.name} onChange={e => setNewScenario({...newScenario, name: e.target.value})} />
                <Input label={t('labs.description')} placeholder={t('labs.descriptionPlaceholder')} value={newScenario.description} onChange={e => setNewScenario({...newScenario, description: e.target.value})} />
                <Select label={t('labs.category')} value={newScenario.category} onChange={e => setNewScenario({...newScenario, category: e.target.value})}>
                  <option value="recon">{t('lab.categories.recon') || 'Reconnaissance'}</option>
                  <option value="vuln_scan">{t('lab.categories.vuln_scan') || 'Vulnerability Scan'}</option>
                  <option value="exploitation">{t('lab.categories.exploitation') || 'Exploitation'}</option>
                  <option value="post_exploit">{t('lab.categories.post_exploit') || 'Post Exploitation'}</option>
                  <option value="reporting">{t('lab.categories.reporting') || 'Reporting'}</option>
                  <option value="web">{t('lab.categories.web') || 'Web Application'}</option>
                  <option value="ad">{t('lab.categories.ad') || 'Active Directory'}</option>
                  <option value="cloud">{t('lab.categories.cloud') || 'Cloud'}</option>
                  <option value="wireless">{t('lab.categories.wireless') || 'Wireless'}</option>
                  <option value="mobile">{t('lab.categories.mobile') || 'Mobile'}</option>
                </Select>
                <Select label={t('labs.difficulty')} value={newScenario.difficulty} onChange={e => setNewScenario({...newScenario, difficulty: e.target.value})}>
                  <option value="beginner">{t('difficulty.beginner') || 'Beginner'}</option>
                  <option value="intermediate">{t('difficulty.intermediate') || 'Intermediate'}</option>
                  <option value="advanced">{t('difficulty.advanced') || 'Advanced'}</option>
                </Select>
                <div className="flex justify-end gap-3 pt-4">
                  <Button variant="secondary" type="button" onClick={() => setShowCreateModal(false)} disabled={creating}>
                    {t('common.cancel')}
                  </Button>
                  <Button type="button" onClick={handleCreateScenario} disabled={creating}>
                    {creating ? t('common.creating') : t('labs.create')}
                  </Button>
                </div>
              </div>
            </Modal>
          </>
        )
      default:
        return (
          <>
            <Card>
              <CardContent className="p-0">
                <Table
                  columns={instanceColumns}
                  data={filteredInstances}
                  keyExtractor={(row) => row.id}
                  emptyMessage={t('labs.noInstances')}
                  loading={loadingInstances}
                />
              </CardContent>
            </Card>
            <Modal
              isOpen={showCreateModal}
              onClose={() => setShowCreateModal(false)}
              title={t('labs.newInstance')}
              description={t('labs.newInstanceDesc')}
              size="lg"
            >
              <div className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Select label={t('labs.labRange')} placeholder={t('labs.selectRange')} value={newInstance.lab_range_id} onChange={e => setNewInstance({...newInstance, lab_range_id: e.target.value})}>
                    <option value="">{t('labs.selectRange')}</option>
                    {ranges.filter(r => r.status === 'available').map(range => (
                      <option key={range.id} value={range.id}>{range.name} ({range.network_cidr})</option>
                    ))}
                  </Select>
                  <Select label={t('labs.scenario')} placeholder={t('labs.selectScenario')} value={newInstance.scenario_id} onChange={e => setNewInstance({...newInstance, scenario_id: e.target.value})}>
                    <option value="">{t('labs.selectScenario')}</option>
                    {scenarios.map(scenario => (
                      <option key={scenario.id} value={scenario.id}>{scenario.name} ({categoryLabels[scenario.category] || scenario.category})</option>
                    ))}
                  </Select>
                </div>
                <Input label={t('labs.engagementId')} placeholder={t('labs.engagementIdPlaceholder')} value={newInstance.engagement_id} onChange={e => setNewInstance({...newInstance, engagement_id: e.target.value})} />
                <div className="flex justify-end gap-3 pt-4">
                  <Button variant="secondary" type="button" onClick={() => setShowCreateModal(false)} disabled={creating}>
                    {t('common.cancel')}
                  </Button>
                  <Button type="button" onClick={handleCreateInstance} disabled={creating || !newInstance.lab_range_id || !newInstance.scenario_id}>
                    {creating ? t('common.creating') : t('labs.create')}
                  </Button>
                </div>
              </div>
            </Modal>
          </>
        )
    }
  }

  return (
    <div className="space-y-6 animate-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secops-text">{t('labs.title')}</h1>
          <p className="text-secops-muted mt-1">Manage your lab instances and scenarios</p>
        </div>
        <Button onClick={() => setShowCreateModal(true)} disabled={creating}>
          <Plus className="h-4 w-4 mr-2" />
          {activeTab === 'instances' ? t('labs.newInstance') : activeTab === 'ranges' ? t('labs.newRange') : t('labs.newScenario')}
        </Button>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-secops-card rounded-lg p-1">
        <button
          className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors ${
            activeTab === 'instances'
              ? 'bg-primary-600 text-white'
              : 'text-secops-muted hover:text-secops-text'
          }`}
          onClick={() => { setActiveTab('instances'); setShowCreateModal(false); }}
        >
          {t('labs.instancesTab') || 'Instances'}
        </button>
        <button
          className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors ${
            activeTab === 'ranges'
              ? 'bg-primary-600 text-white'
              : 'text-secops-muted hover:text-secops-text'
          }`}
          onClick={() => { setActiveTab('ranges'); setShowCreateModal(false); }}
        >
          {t('labs.rangesTab') || 'Ranges'}
        </button>
        <button
          className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors ${
            activeTab === 'scenarios'
              ? 'bg-primary-600 text-white'
              : 'text-secops-muted hover:text-secops-text'
          }`}
          onClick={() => { setActiveTab('scenarios'); setShowCreateModal(false); }}
        >
          {t('labs.scenariosTab') || 'Scenarios'}
        </button>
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
          {activeTab === 'scenarios' && (
            <Select
              value={categoryFilter}
              onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setCategoryFilter(e.target.value)}
              className="w-full sm:w-40"
              placeholder={t('labs.category')}
            >
              <option value="">{t('labs.category')}</option>
              <option value="recon">{t('lab.categories.recon') || 'Reconnaissance'}</option>
              <option value="vuln_scan">{t('lab.categories.vuln_scan') || 'Vulnerability Scan'}</option>
              <option value="exploitation">{t('lab.categories.exploitation') || 'Exploitation'}</option>
              <option value="post_exploit">{t('lab.categories.post_exploit') || 'Post Exploitation'}</option>
              <option value="reporting">{t('lab.categories.reporting') || 'Reporting'}</option>
              <option value="web">{t('lab.categories.web') || 'Web Application'}</option>
              <option value="ad">{t('lab.categories.ad') || 'Active Directory'}</option>
              <option value="cloud">{t('lab.categories.cloud') || 'Cloud'}</option>
              <option value="wireless">{t('lab.categories.wireless') || 'Wireless'}</option>
              <option value="mobile">{t('lab.categories.mobile') || 'Mobile'}</option>
            </Select>
          )}
          {activeTab === 'instances' && (
            <Select
              value={statusFilter}
              onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setStatusFilter(e.target.value)}
              className="w-full sm:w-40"
              placeholder={t('labs.status')}
            >
              <option value="">{t('labs.status')}</option>
              <option value="provisioning">{t('status.provisioning')}</option>
              <option value="running">{t('status.running')}</option>
              <option value="stopped">{t('status.stopped')}</option>
              <option value="ready">{t('status.ready')}</option>
              <option value="error">{t('status.error')}</option>
            </Select>
          )}
        </div>
      </Card>

      {/* Tab Content */}
      {renderTabContent()}
    </div>
  )
}

// Helper functions for delete
async function handleDeleteRange(_id: string) { /* placeholder */ }
async function handleDeleteScenario(_id: string) { /* placeholder */ }

export default LabsPage