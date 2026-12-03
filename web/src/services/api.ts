const V1_BASE = '/v1'

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
    this.name = 'ApiError'
  }
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = localStorage.getItem('secops_token')
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...(token && { Authorization: `Bearer ${token}` }),
    ...options.headers,
  }

  const response = await fetch(`${V1_BASE}${endpoint}`, {
    ...options,
    headers,
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Request failed' }))
    throw new ApiError(response.status, error.detail || error.error || 'Request failed')
  }

  if (response.status === 204) {
    return undefined as T
  }

  return response.json()
}

// Type definitions matching actual API responses
export interface Engagement {
  id: string
  org_id: string
  name: string
  description: string | null
  status: string
  window_start: string | null
  window_end: string | null
  max_rate_pps: number | null
  created_by: string
  created_at: string
  updated_at: string
}

export interface Conversation {
  id: string
  engagement_id: string
  title: string
  created_at: string
}

export interface TerminalSession {
  session_id: string
  ws_url: string
}

export interface LabRange {
  id: string
  name: string
  description: string | null
  network_cidr: string
  gateway_ip: string | null
  dns_servers: string[]
  status: string
  metadata: Record<string, any>
  created_at: string
  updated_at: string
}

export interface LabScenario {
  id: string
  name: string
  description: string | null
  category: string
  difficulty: string
  objectives: string[]
  prerequisites: string[]
  scope_json: Record<string, any>
  steps: Record<string, any>[]
  expected_findings: Record<string, any>[]
  estimated_duration_minutes: number
  metadata: Record<string, any>
  created_at: string
  updated_at: string
}

export interface LabInstance {
  id: string
  lab_range_id: string
  scenario_id: string
  engagement_id: string | null
  created_by: string
  status: string
  allocated_cidr: string | null
  container_id: string | null
  started_at: string | null
  completed_at: string | null
  created_at: string
  updated_at: string
}

export interface Report {
  report_id: string
  engagement_id: string | null
  type: string
  format: string
  status: string
  title: string
  created_at: string
}

export interface ReportDetail extends Report {
  content: Record<string, any> | null
}

export const api = {
  // Engagements
  engagements: {
    list: (params?: { status?: string; search?: string }) => {
      const searchParams = new URLSearchParams()
      if (params?.status) searchParams.set('status', params.status)
      if (params?.search) searchParams.set('search', params.search)
      const query = searchParams.toString() ? `?${searchParams}` : ''
      return request<Engagement[]>(`/engagements${query}`)
    },
    get: (id: string) => request<Engagement>(`/engagements/${id}`),
    create: (data: any) =>
      request<Engagement>('/engagements', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: string, data: any) =>
      request<Engagement>(`/engagements/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
    delete: (id: string) => request<void>(`/engagements/${id}`, { method: 'DELETE' }),
    start: (id: string) => request<any>(`/engagements/${id}/start`, { method: 'POST' }),
    pause: (id: string) => request<any>(`/engagements/${id}/pause`, { method: 'POST' }),
    complete: (id: string) => request<any>(`/engagements/${id}/complete`, { method: 'POST' }),
  },

  // Conversations
  conversations: {
    list: (engagementId?: string) => {
      const params = engagementId ? `?engagement_id=${engagementId}` : ''
      return request<Conversation[]>(`/conversations${params}`)
    },
    create: (data: any) =>
      request<Conversation>('/conversations', { method: 'POST', body: JSON.stringify(data) }),
  },

  // Terminal
  terminal: {
    create: (cols: number, rows: number) =>
      request<TerminalSession>('/terminal/create', {
        method: 'POST',
        body: JSON.stringify({ cols, rows }),
      }),
    list: () => request<{ sessions: any[] }>('/terminal/sessions'),
    delete: (sessionId: string) =>
      request<void>(`/terminal/${sessionId}`, { method: 'DELETE' }),
  },

  // Lab Orchestrator (via proxy with /v1/ prefix)
  lab: {
    ranges: {
      list: () => request<LabRange[]>('/lab-orchestrator/v1/lab-ranges'),
      create: (data: any) =>
        request<LabRange>('/lab-orchestrator/v1/lab-ranges', { method: 'POST', body: JSON.stringify(data) }),
      get: (id: string) => request<LabRange>(`/lab-orchestrator/v1/lab-ranges/${id}`),
      update: (id: string, data: any) =>
        request<LabRange>(`/lab-orchestrator/v1/lab-ranges/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
      delete: (id: string) => request<void>(`/lab-orchestrator/v1/lab-ranges/${id}`, { method: 'DELETE' }),
    },
    scenarios: {
      list: (params?: { category?: string; difficulty?: string }) => {
        const searchParams = new URLSearchParams()
        if (params?.category) searchParams.set('category', params.category)
        if (params?.difficulty) searchParams.set('difficulty', params.difficulty)
        const query = searchParams.toString() ? `?${searchParams}` : ''
        return request<LabScenario[]>(`/lab-orchestrator/v1/scenarios${query}`)
      },
      create: (data: any) =>
        request<LabScenario>('/lab-orchestrator/v1/scenarios', { method: 'POST', body: JSON.stringify(data) }),
      get: (id: string) => request<LabScenario>(`/lab-orchestrator/v1/scenarios/${id}`),
    },
    instances: {
      list: (params?: { status?: string; engagement_id?: string }) => {
        const searchParams = new URLSearchParams()
        if (params?.status) searchParams.set('status', params.status)
        if (params?.engagement_id) searchParams.set('engagement_id', params.engagement_id)
        const query = searchParams.toString() ? `?${searchParams}` : ''
        return request<LabInstance[]>(`/lab-orchestrator/v1/instances${query}`)
      },
      create: (data: any) =>
        request<LabInstance>('/lab-orchestrator/v1/instances', { method: 'POST', body: JSON.stringify(data) }),
      get: (id: string) => request<LabInstance>(`/lab-orchestrator/v1/instances/${id}`),
      start: (id: string) =>
        request<any>(`/lab-orchestrator/v1/instances/${id}/start`, { method: 'POST' }),
      stop: (id: string) =>
        request<any>(`/lab-orchestrator/v1/instances/${id}/stop`, { method: 'POST' }),
      delete: (id: string) =>
        request<void>(`/lab-orchestrator/v1/instances/${id}`, { method: 'DELETE' }),
    },
  },

  // Reports (via proxy with /v1/ prefix)
  reports: {
    list: (params?: { engagement_id?: string; status?: string; limit?: number; offset?: number }) => {
      const searchParams = new URLSearchParams()
      if (params?.engagement_id) searchParams.set('engagement_id', params.engagement_id)
      if (params?.status) searchParams.set('status', params.status)
      if (params?.limit) searchParams.set('limit', String(params.limit))
      if (params?.offset) searchParams.set('offset', String(params.offset))
      const query = searchParams.toString() ? `?${searchParams}` : ''
      return request<{ reports: Report[] }>(`/report/v1/reports${query}`)
    },
    get: (id: string) => request<ReportDetail>(`/report/v1/reports/${id}`),
    create: (data: any) =>
      request<any>('/report/v1/reports', { method: 'POST', body: JSON.stringify(data) }),
  },

  // Approval
  approvals: {
    list: () => request<any[]>('/approval/v1/requests'),
    get: (id: string) => request<any>(`/approval/v1/requests/${id}`),
    approve: (id: string, comment?: string) =>
      request<any>(`/approval/v1/requests/${id}/approve`, {
        method: 'POST',
        body: JSON.stringify({ comment }),
      }),
    reject: (id: string, comment?: string) =>
      request<any>(`/approval/v1/requests/${id}/reject`, {
        method: 'POST',
        body: JSON.stringify({ comment }),
      }),
  },

  // Audit
  audit: {
    logs: () => request<any[]>('/audit/v1/logs'),
  },

  // NLU
  nlu: {
    parse: (text: string) =>
      request<any>('/nlu/v1/parse', { method: 'POST', body: JSON.stringify({ text }) }),
  },

  // Orchestrator
  orchestrator: {
    tasks: {
      list: () => request<any[]>('/orchestrator/v1/tasks'),
      create: (data: any) =>
        request<any>('/orchestrator/v1/tasks', { method: 'POST', body: JSON.stringify(data) }),
    },
  },

  // Cell Supervisor
  cells: {
    list: () => request<any[]>('/cell-supervisor/v1/cells'),
    create: (data: any) =>
      request<any>('/cell-supervisor/v1/cells', { method: 'POST', body: JSON.stringify(data) }),
  },

  // Scope Guard
  scope: {
    snapshots: {
      list: () => request<any[]>('/scope-guard/v1/snapshots'),
      create: (data: any) =>
        request<any>('/scope-guard/v1/snapshots', { method: 'POST', body: JSON.stringify(data) }),
      get: (id: string) => request<any>(`/scope-guard/v1/snapshots/${id}`),
    },
  },

  // Health checks for all services
  health: {
    all: () => request<any>('/health'),
    nlu: () => request<any>('/nlu/v1/health'),
    orchestrator: () => request<any>('/orchestrator/v1/health'),
    scopeGuard: () => request<any>('/scope-guard/v1/health'),
    approval: () => request<any>('/approval/v1/health'),
    audit: () => request<any>('/audit/v1/health'),
    cellSupervisor: () => request<any>('/cell-supervisor/v1/health'),
    labOrchestrator: () => request<any>('/lab-orchestrator/v1/health'),
    report: () => request<any>('/report/v1/health'),
    mcp: () => request<any>('/mcp/v1/health'),
    terminal: () => request<any>('/terminal/health'),
  },
}

export { ApiError }