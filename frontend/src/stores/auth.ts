import { defineStore } from 'pinia'
import { ref } from 'vue'
import http from '../services/http'

interface MenuItem {
  name: string
  title: string
  path: string
  icon?: string
  children: MenuItem[]
}

interface LoginPayload {
  login_type: 'username' | 'phone'
  identifier: string
  password: string
}

interface RegisterPayload {
  register_type: 'company' | 'user'
  username: string
  password: string
  phone: string
  email: string
  company_name?: string
  company_code?: string
}

const ACCESS_TOKEN_KEY = 'access_token'
const REFRESH_TOKEN_KEY = 'refresh_token'
const TOKEN_SAVED_AT_KEY = 'token_saved_at'
const TOKEN_TTL = 60 * 60 * 1000 // 1 hour

function loadPersistedTokens() {
  const savedAtRaw = localStorage.getItem(TOKEN_SAVED_AT_KEY)
  const savedAt = savedAtRaw ? Number(savedAtRaw) : 0
  if (!savedAt || Number.isNaN(savedAt) || Date.now() - savedAt > TOKEN_TTL) {
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
    localStorage.removeItem(TOKEN_SAVED_AT_KEY)
    return { access: null, refresh: null }
  }
  return {
    access: localStorage.getItem(ACCESS_TOKEN_KEY),
    refresh: localStorage.getItem(REFRESH_TOKEN_KEY),
  }
}

export const useAuthStore = defineStore('auth', () => {
  const persisted = loadPersistedTokens()
  const accessToken = ref<string | null>(persisted.access)
  const refreshToken = ref<string | null>(persisted.refresh)
  const profile = ref<any>(null)
  const menus = ref<MenuItem[]>([])

  function setTokens(access: string, refresh: string | null) {
    accessToken.value = access
    refreshToken.value = refresh
    localStorage.setItem(ACCESS_TOKEN_KEY, access)
    if (refresh) {
      localStorage.setItem(REFRESH_TOKEN_KEY, refresh)
    } else {
      localStorage.removeItem(REFRESH_TOKEN_KEY)
    }
    localStorage.setItem(TOKEN_SAVED_AT_KEY, Date.now().toString())
  }

  function clearTokens() {
    accessToken.value = null
    refreshToken.value = null
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
    localStorage.removeItem(TOKEN_SAVED_AT_KEY)
  }

  async function login(payload: LoginPayload) {
    const { data } = await http.post('/auth/login', payload)
    setTokens(data.access_token, data.refresh_token)
    profile.value = data.user
    await fetchMenus()
    return data
  }

  async function register(payload: RegisterPayload) {
    const { data } = await http.post('/auth/register', payload)
    setTokens(data.access_token, data.refresh_token)
    profile.value = data.user
    await fetchMenus()
    return data
  }

  async function fetchProfile() {
    const { data } = await http.get('/auth/me')
    profile.value = data
    return data
  }

  async function fetchMenus() {
    const { data } = await http.get('/users/me/menus')
    menus.value = data
    return data
  }

  async function refresh() {
    if (!refreshToken.value) return
    const { data } = await http.post('/auth/refresh', {
      refresh_token: refreshToken.value,
    })
    setTokens(data.access_token, data.refresh_token)
    profile.value = data.user
    await fetchMenus()
  }

  async function logout() {
    if (refreshToken.value) {
      await http
        .post('/auth/logout', {
          refresh_token: refreshToken.value,
        })
        .catch(() => null)
    }
    clearTokens()
    profile.value = null
    menus.value = []
  }

  return {
    accessToken,
    refreshToken,
    profile,
    menus,
    login,
    register,
    fetchProfile,
    fetchMenus,
    refresh,
    logout,
    clearTokens,
  }
})
