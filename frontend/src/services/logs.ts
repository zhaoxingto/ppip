import http from './http'

export interface AuditLog {
  id: number
  occurred_at: string
  actor_id: string | null
  actor_name: string | null
  action: string
  detail: Record<string, unknown>
}

export async function fetchMyLogs() {
  const { data } = await http.get<AuditLog[]>('/users/me/logs')
  return data
}
