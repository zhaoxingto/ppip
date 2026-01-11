import http from './http'

export interface TokenConfig {
  access_token_expire_minutes: number
  refresh_token_expire_minutes: number
}

export const systemSettingsApi = {
  getTokenConfig: () => http.get<TokenConfig>('/settings/token-config').then((res) => res.data),
  updateTokenConfig: (payload: TokenConfig) =>
    http.put<TokenConfig>('/settings/token-config', payload).then((res) => res.data),
}
