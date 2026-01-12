import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '../stores/auth'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    roles?: string[]
  }
}

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'dashboard',
    component: () => import('../pages/DashboardPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/orders',
    name: 'orders',
    component: () => import('../pages/OrdersPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/purchase',
    name: 'purchase',
    component: () => import('../pages/ProductionPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/inventory',
    name: 'inventory',
    component: () => import('../pages/InventoryPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/production',
    name: 'production',
    component: () => import('../pages/ProductionPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/production/bom',
    name: 'production-bom',
    component: () => import('../pages/ProductionBOMPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/production/receipts',
    name: 'production-receipts',
    component: () => import('../pages/ProductionReceiptConfirmPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/finance',
    name: 'finance',
    component: () => import('../pages/FinancePage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/reports',
    name: 'reports',
    component: () => import('../pages/ReportsPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/settings',
    name: 'settings',
    component: () => import('../pages/SettingsPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/settings/basic',
    name: 'basic-settings',
    redirect: { name: 'basic-settings-suppliers' },
    meta: { requiresAuth: true, roles: ['company_admin', 'super_admin', 'admin'] },
  },
  {
    path: '/settings/basic/suppliers',
    name: 'basic-settings-suppliers',
    component: () => import('../pages/BasicSettingsPage.vue'),
    meta: { requiresAuth: true, roles: ['company_admin', 'super_admin', 'admin'], tab: 'suppliers' },
  },
  {
    path: '/settings/basic/customers',
    name: 'basic-settings-customers',
    component: () => import('../pages/BasicSettingsPage.vue'),
    meta: { requiresAuth: true, roles: ['company_admin', 'super_admin', 'admin'], tab: 'customers' },
  },
  {
    path: '/settings/basic/terminal-customers',
    name: 'basic-settings-terminal-customers',
    component: () => import('../pages/BasicSettingsPage.vue'),
    meta: { requiresAuth: true, roles: ['company_admin', 'super_admin', 'admin'], tab: 'terminal-customers' },
  },
  {
    path: '/settings/basic/units',
    name: 'basic-settings-units',
    component: () => import('../pages/BasicSettingsPage.vue'),
    meta: { requiresAuth: true, roles: ['company_admin', 'super_admin', 'admin'], tab: 'units' },
  },
  {
    path: '/settings/basic/warehouses',
    name: 'basic-settings-warehouses',
    component: () => import('../pages/BasicSettingsPage.vue'),
    meta: { requiresAuth: true, roles: ['company_admin', 'super_admin', 'admin'], tab: 'warehouses' },
  },
  {
    path: '/settings/basic/accounts',
    name: 'basic-settings-accounts',
    component: () => import('../pages/BasicSettingsPage.vue'),
    meta: { requiresAuth: true, roles: ['company_admin', 'super_admin', 'admin'], tab: 'accounts' },
  },
  {
    path: '/admin',
    name: 'admin-panel',
    component: () => import('../pages/AdminPanelPage.vue'),
    meta: { requiresAuth: true, roles: ['super_admin'] },
  },
  {
    path: '/admin/accounts',
    name: 'admin-accounts',
    component: () => import('../pages/AdminAccountsPage.vue'),
    meta: { requiresAuth: true, roles: ['super_admin'] },
  },
  {
    path: '/admin/companies',
    name: 'admin-companies',
    component: () => import('../pages/AdminCompaniesPage.vue'),
    meta: { requiresAuth: true, roles: ['super_admin'] },
  },
  {
    path: '/admin/profile',
    name: 'admin-profile',
    component: () => import('../pages/AdminProfilePage.vue'),
    meta: { requiresAuth: true, roles: ['super_admin'] },
  },
  {
    path: '/admin/reports',
    name: 'admin-reports',
    component: () => import('../pages/AdminReportsPage.vue'),
    meta: { requiresAuth: true, roles: ['super_admin'] },
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('../pages/LoginPage.vue'),
  },
  {
    path: '/admin/secure-login',
    name: 'super-admin-login',
    component: () => import('../pages/SuperAdminLoginPage.vue'),
  },
  {
    path: '/admin/system-settings',
    name: 'admin-system-settings',
    component: () => import('../pages/AdminSystemSettingsPage.vue'),
    meta: { requiresAuth: true, roles: ['super_admin'] },
  },
  {
    path: '/tenant/expired',
    name: 'tenant-expired',
    component: () => import('../pages/TenantExpiredPage.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, _from, next) => {
  const auth = useAuthStore()
  const token = auth.accessToken

  if (to.meta.requiresAuth && !token) {
    next({ name: 'login', query: { redirect: to.fullPath } })
    return
  }

  if ((to.name === 'login' || to.name === 'super-admin-login') && token) {
    const role = auth.profile?.role
    if (role === 'super_admin') {
      next({ name: 'admin-panel' })
    } else {
      next({ name: 'dashboard' })
    }
    return
  }

  if (to.meta.requiresAuth && token) {
    if (!auth.profile) {
      try {
        await auth.fetchProfile()
      } catch (error: any) {
        const code = error?.response?.data?.detail?.code
        const meta = error?.response?.data?.detail?.meta ?? {}
        auth.clearTokens()
        if (code === 'TENANT_EXPIRED') {
          next({
            name: 'tenant-expired',
            query: {
              name: meta.tenant_name ?? '',
              expires_at: meta.expires_at ?? '',
            },
          })
        } else {
          next({ name: 'login', query: { redirect: to.fullPath } })
        }
        return
      }
    }
    if (to.meta.roles?.length) {
      const role = auth.profile?.role
      if (!role || !to.meta.roles.includes(role)) {
        next({ name: 'dashboard' })
        return
      }
    }
    if (!auth.menus.length) {
      await auth.fetchMenus().catch(() => null)
    }
  }

  next()
})

export default router
