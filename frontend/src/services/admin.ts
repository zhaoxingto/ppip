import http from './http'

export interface AdminTenantUser {
  user_id: string
  email: string
  username: string
  role: string
  phone: string | null
  created_at: string
  last_login_at: string | null
}

export interface AdminTenantDetail {
  tenant_id: string
  name: string
  code: string
  status: string
  created_at: string
  updated_at: string
  expires_at: string | null
  users: AdminTenantUser[]
}

export interface AdminTenantCreatePayload {
  name: string
  code?: string | null
  expires_at?: string | null
  admin_email: string
  admin_username: string
  admin_phone?: string | null
  admin_password: string
}

export interface AdminTenantUpdatePayload {
  expires_at?: string | null
  status?: string | null
}

export interface AdminUserDetail {
  user_id: string
  email: string
  username: string
  phone: string | null
  role: string
  tenant_id: string | null
  tenant_name: string | null
  tenant_code: string | null
  last_login_at: string | null
  created_at: string
}

export async function fetchAdminTenants() {
  const { data } = await http.get<AdminTenantDetail[]>('/admin/tenants')
  return data
}

export async function createAdminTenant(payload: AdminTenantCreatePayload) {
  const { data } = await http.post<AdminTenantDetail>('/admin/tenants', payload)
  return data
}

export async function updateAdminTenant(tenantId: string, payload: AdminTenantUpdatePayload) {
  const { data } = await http.patch(`/admin/tenants/${tenantId}`, payload)
  return data
}

export async function fetchAdminUsers() {
  const { data } = await http.get<AdminUserDetail[]>('/admin/users')
  return data
}

export async function updateAdminUserPassword(userId: string, newPassword: string) {
  await http.patch(`/admin/users/${userId}/password`, { new_password: newPassword })
}
