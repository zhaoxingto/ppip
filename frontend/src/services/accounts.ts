import http from './http'

export interface SubAccount {
  user_id: string
  email: string
  username: string
  phone: string | null
  role: string
  created_at: string
}

export interface CreateSubAccountPayload {
  username: string
  email: string
  phone?: string | null
  password: string
}

export async function fetchMyAccounts() {
  const { data } = await http.get<SubAccount[]>('/users/me/accounts')
  return data
}

export async function createSubAccount(payload: CreateSubAccountPayload) {
  const { data } = await http.post<SubAccount>('/users/me/accounts', {
    ...payload,
    phone: payload.phone || null,
  })
  return data
}

export async function deleteSubAccount(userId: string) {
  await http.delete(`/users/me/accounts/${userId}`)
}
