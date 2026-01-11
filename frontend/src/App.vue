<template>
  <NConfigProvider abstract>
    <NDialogProvider>
      <NMessageProvider>
      <NNotificationProvider>
        <NLoadingBarProvider>
          <div v-if="bootstrapping" class="loading-screen">
            <div class="loading-screen__spinner" />
            <p>正在连接服务器...</p>
          </div>
          <LoginScreen v-else-if="!isAuthenticated" />
          <div v-else class="app-shell">
            <aside class="sidebar">
              <div class="sidebar__brand">
                <div class="sidebar__logo">云</div>
                <div>
                  <span class="sidebar__title">云工厂 ERP</span>
                  <p class="sidebar__tenant">{{ auth.profile?.tenant_name ?? '未命名租户' }}</p>
                </div>
              </div>

              <nav class="sidebar__nav">
                <template v-if="menuItems.length">
                  <NavItem
                    v-for="item in menuItems"
                    :key="item.id"
                    :label="item.label"
                    :active="item.id === activeMenuId"
                    :level="item.level"
                    :has-children="item.hasChildren"
                    :expanded="item.expanded"
                    @select="handleMenuSelect(item)"
                    @toggle="handleToggleExpand(item)"
                  >
                    <template #icon>
                      <component :is="item.icon" class="nav-item__icon" />
                    </template>
                  </NavItem>
                </template>
                <p v-else class="sidebar__empty">暂无菜单，请联系管理员</p>
              </nav>

              <div class="sidebar__footer">
                <button class="settings-btn">
                  <Settings class="settings-btn__icon" />
                  <span>系统设置</span>
                </button>
              </div>
            </aside>

            <main class="content">
              <header class="content__header">
                <div>
                  <p class="content__welcome">当前登录用户</p>
                  <strong class="content__username">{{ auth.profile?.username ?? '未登录' }}</strong>
                </div>
                <div class="content__actions">
                  <button class="ghost-btn ghost-btn--danger" @click="handleLogout">退出登录</button>
                </div>
              </header>

              <RouterView v-slot="{ Component }">
                <component v-if="Component" :is="Component" />
                <section v-else class="panel panel--placeholder">
                  <component :is="activeMenu?.icon ?? iconRegistry.dashboard" class="placeholder__icon" />
                  <h3>{{ activeMenu?.label ?? '工作台' }}</h3>
                  <p>{{ activeDescription }}</p>
                </section>
              </RouterView>
            </main>
          </div>
        </NLoadingBarProvider>
      </NNotificationProvider>
      </NMessageProvider>
    </NDialogProvider>
  </NConfigProvider>
</template>


<script setup lang="ts">
import { computed, onMounted, ref, watch, type Component } from 'vue'
import {
  Banknote,
  BarChart3,
  Building,
  FileText,
  Hammer,
  LayoutDashboard,
  Layers,
  Settings,
  ShieldCheck,
  ShoppingCart,
  Truck,
  UserCog,
  Users,
} from 'lucide-vue-next'
import { NConfigProvider, NDialogProvider, NLoadingBarProvider, NMessageProvider, NNotificationProvider } from 'naive-ui'
import { RouterView, useRoute, useRouter, type RouteLocationNormalizedLoaded } from 'vue-router'
import LoginScreen from './components/LoginScreen.vue'
import NavItem from './components/NavItem.vue'
import { useAuthStore } from './stores/auth'

interface RawMenu {
  name?: string
  title?: string
  path?: string
  icon?: string
  children?: RawMenu[]
}

interface MenuNode {
  id: string
  key: string
  label: string
  icon: Component
  path: string
  level: number
  children: MenuNode[]
}

interface MenuListItem extends MenuNode {
  hasChildren: boolean
  expanded: boolean
}

interface MenuLookup {
  nodeMap: Map<string, MenuNode>
  parentMap: Map<string, string | null>
  pathMap: Map<string, MenuNode>
  keyMap: Map<string, MenuNode>
}

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const bootstrapping = ref(true)
const activeMenuKey = ref('dashboard')
const activeMenuId = ref('')
const expandedKeys = ref<Set<string>>(new Set())

const isAuthenticated = computed(() => Boolean(auth.profile))

const iconRegistry: Record<string, Component> = {
  dashboard: LayoutDashboard,
  orders: ShoppingCart,
  purchase: ShoppingCart,
  inventory: Hammer,
  production: Hammer,
  'production-bom': Layers,
  logistics: Truck,
  finance: Banknote,
  reports: BarChart3,
  settings: Settings,
  'basic-settings': Settings,
  'basic-settings-suppliers': FileText,
  'basic-settings-customers': FileText,
  'basic-settings-terminal-customers': FileText,
  'basic-settings-units': FileText,
  'basic-settings-warehouses': FileText,
  'basic-settings-accounts': FileText,
  'admin-panel': ShieldCheck,
  'admin-accounts': Users,
  'admin-companies': Building,
  'admin-profile': UserCog,
  'admin-reports': BarChart3,
  default: LayoutDashboard,
}

const menuTree = computed<MenuNode[]>(() => buildMenuTree((auth.menus || []) as RawMenu[]))
const menuLookup = computed<MenuLookup>(() => buildLookup(menuTree.value))
const menuItems = computed<MenuListItem[]>(() => flattenVisibleMenus(menuTree.value, expandedKeys.value))

const placeholderDescriptions: Record<string, string> = {
  dashboard: '请选择功能开始工作，或从左侧菜单进入具体模块。',
  orders: '订单中心用于管理销售订单、发货及收款。',
  purchase: '采购模块用于管理供应商订单、入库与对账。',
  inventory: '库存模块用于查看出入库、盘点等库存数据。',
  production: '生产模块即将上线。',
  'production-bom': '多版本 BOM 管理界面，可维护不同成品的材料版本。',
  logistics: '物流仓储模块即将上线。',
  finance: '财务模块正在建设中。',
  reports: '报表分析模块敬请期待。',
  settings: '公司设置模块集中管理企业资料与权限。',
  'basic-settings': '基础设置入口，可维护供应商、客户、仓库等资料。',
  'basic-settings-suppliers': '维护供应商档案，支持新增、编辑、禁用操作。',
  'basic-settings-customers': '维护客户档案，支持标签及联系方式。',
  'basic-settings-terminal-customers': '管理客户下的终端客户信息，方便订单归属与追踪。',
  'basic-settings-units': '管理计量单位，确保单据口径统一。',
  'basic-settings-warehouses': '配置仓库及库位信息，便于库存管理。',
  'basic-settings-accounts': '配置资金账户信息，方便财务对账。',
  'admin-panel': '超级管理员运营面板，可查看公司与账号概况。',
  'admin-accounts': '查看并管理所有租户账号，支持重置密码等操作。',
  'admin-companies': '管理、审批以及维护所有租户公司信息。',
  'admin-profile': '查看并维护超级管理员的个人资料。',
  'admin-reports': '查看后台运营报表与统计信息。',
  default: '请选择左侧菜单开始工作。',
}

const activeMenu = computed(() => menuLookup.value.nodeMap.get(activeMenuId.value) ?? null)
const activeDescription = computed(
  () => placeholderDescriptions[activeMenuKey.value] ?? placeholderDescriptions.default,
)

watch(
  [() => route.fullPath, () => route.name, () => menuTree.value],
  () => syncActiveMenuWithRoute(),
  { immediate: true },
)

function handleMenuSelect(item: MenuListItem) {
  if (item.hasChildren) {
    toggleExpand(item.id, true)
  }
  if (item.path) {
    setActiveNode(item)
    navigateToPath(item.path)
  } else if (item.hasChildren) {
    setActiveNode(item)
  }
}

function handleToggleExpand(item: MenuListItem) {
  if (!item.hasChildren) return
  toggleExpand(item.id)
}

function toggleExpand(id: string, force?: boolean) {
  const next = new Set(expandedKeys.value)
  if (force === true) {
    next.add(id)
  } else if (force === false) {
    next.delete(id)
  } else if (next.has(id)) {
    next.delete(id)
  } else {
    next.add(id)
  }
  expandedKeys.value = next
}

function syncActiveMenuWithRoute() {
  const tree = menuTree.value
  if (!tree.length) {
    activeMenuId.value = ''
    expandedKeys.value = new Set()
    return
  }
  const node = findNodeByRoute(route, menuLookup.value)
  if (node) {
    setActiveNode(node)
    return
  }
  ensureDefaultNavigation(tree)
}

function setActiveNode(node: MenuNode) {
  activeMenuId.value = node.id
  activeMenuKey.value = node.key
  expandParentChain(node.id)
}

function expandParentChain(id: string) {
  const { parentMap } = menuLookup.value
  const next = new Set(expandedKeys.value)
  let current = parentMap.get(id)
  while (current) {
    next.add(current)
    current = parentMap.get(current)
  }
  expandedKeys.value = next
}

function ensureDefaultNavigation(tree: MenuNode[]) {
  const target = findFirstNavigable(tree)
  if (target?.path) {
    navigateToPath(target.path)
  } else if (tree.length) {
    setActiveNode(tree[0])
  }
}

function navigateToPath(path: string) {
  if (!path) return
  if (normalizePath(path) === normalizePath(route.path)) return
  router.push(path).catch(() => null)
}

async function handleLogout() {
  await auth.logout().catch(() => null)
  activeMenuId.value = ''
  activeMenuKey.value = 'dashboard'
  expandedKeys.value = new Set()
}

async function bootstrap() {
  if (auth.accessToken && !auth.profile) {
    try {
      await auth.fetchProfile()
      await auth.fetchMenus().catch(() => null)
    } catch {
      auth.clearTokens()
    }
  }
  bootstrapping.value = false
}

onMounted(bootstrap)

function buildMenuTree(list: RawMenu[], level = 0, parentKey = 'menu'): MenuNode[] {
  return list.map((menu, index) => {
    const key = normalizeMenuKey(menu, index, parentKey)
    const label = menu.title ?? menu.name ?? '未命名菜单'
    const path = menu.path ?? ''
    const children = menu.children?.length ? buildMenuTree(menu.children, level + 1, key) : []
    return {
      id: menu.path ?? `${key}-${level}-${index}`,
      key,
      label,
      icon: resolveMenuIcon(menu, key),
      path,
      level,
      children,
    }
  })
}

function flattenVisibleMenus(nodes: MenuNode[], expanded: Set<string>, result: MenuListItem[] = []): MenuListItem[] {
  nodes.forEach((node) => {
    const hasChildren = node.children.length > 0
    const expandedState = hasChildren && expanded.has(node.id)
    result.push({
      ...node,
      hasChildren,
      expanded: expandedState,
    })
    if (hasChildren && expandedState) {
      flattenVisibleMenus(node.children, expanded, result)
    }
  })
  return result
}

function buildLookup(tree: MenuNode[]): MenuLookup {
  const nodeMap = new Map<string, MenuNode>()
  const parentMap = new Map<string, string | null>()
  const pathMap = new Map<string, MenuNode>()
  const keyMap = new Map<string, MenuNode>()

  function traverse(nodes: MenuNode[], parentId: string | null) {
    nodes.forEach((node) => {
      nodeMap.set(node.id, node)
      parentMap.set(node.id, parentId)
      if (node.path) {
        pathMap.set(normalizePath(node.path), node)
      }
      keyMap.set(node.key, node)
      traverse(node.children, node.id)
    })
  }

  traverse(tree, null)
  return { nodeMap, parentMap, pathMap, keyMap }
}

function findFirstNavigable(nodes: MenuNode[]): MenuNode | null {
  for (const node of nodes) {
    if (node.path) return node
    const child = findFirstNavigable(node.children)
    if (child) return child
  }
  return null
}

function findNodeByRoute(routeInfo: RouteLocationNormalizedLoaded, lookup: MenuLookup): MenuNode | null {
  const normalizedPath = normalizePath(routeInfo.path)
  if (lookup.pathMap.has(normalizedPath)) {
    return lookup.pathMap.get(normalizedPath) ?? null
  }
  const name = typeof routeInfo.name === 'string' ? routeInfo.name : ''
  if (name && lookup.keyMap.has(name)) {
    return lookup.keyMap.get(name) ?? null
  }
  return null
}

function normalizeMenuKey(menu: RawMenu, index: number, parentKey: string) {
  const base = menu.name ?? menu.path?.replace(/^\//, '') ?? ''
  return base || `${parentKey}-${index}`
}

function resolveMenuIcon(menu: RawMenu, fallbackKey: string): Component {
  const key = menu.name ?? menu.icon ?? fallbackKey
  return iconRegistry[key] ?? iconRegistry.default
}

function normalizePath(path: string) {
  if (!path) return ''
  const normalized = path.replace(/\/+/g, '/').replace(/\/+$/, '')
  return normalized || '/'
}
</script>


<style scoped>
.app-shell {
  display: flex;
  min-height: 100vh;
  background: var(--background-gray);
  color: var(--text-primary);
  font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

.sidebar {
  width: 240px;
  background: #0f172a;
  color: var(--text-white);
  display: flex;
  flex-direction: column;
  padding: var(--spacing-xxl) var(--spacing-md);
}

.sidebar__brand {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-xs) var(--spacing-sm) var(--spacing-lg);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar__logo {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  background: var(--primary-color);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--font-weight-semibold);
}

.sidebar__title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
}

.sidebar__tenant {
  margin: var(--spacing-xs) 0 0;
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.sidebar__nav {
  flex: 1;
  margin-top: var(--spacing-md);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.sidebar__empty {
  font-size: var(--font-size-sm);
  color: var(--text-tertiary);
}

.sidebar__footer {
  padding-top: var(--spacing-md);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.settings-btn {
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm);
  border-radius: var(--radius-md);
  background: transparent;
  border: none;
  color: var(--text-tertiary);
  cursor: pointer;
  transition: var(--transition-base);
}

.settings-btn:hover {
  background: rgba(148, 163, 184, 0.2);
}

.settings-btn__icon {
  width: 20px;
  height: 20px;
}

.content {
  flex: 1;
  padding: var(--spacing-xxl);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

.content__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--spacing-md) var(--spacing-xl);
  background: var(--white);
  border-radius: var(--radius-xl);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-medium);
}

.content__welcome {
  margin: 0;
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.content__username {
  font-size: var(--font-size-lg);
  color: var(--text-primary);
}

.content__actions {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.panel {
  background: var(--white);
  border-radius: var(--radius-xxl);
  padding: var(--spacing-xxl);
  border: 1px solid var(--border-color);
  min-height: 260px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  gap: var(--spacing-md);
  box-shadow: var(--shadow-medium);
}

.panel--placeholder {
  border: 1px dashed var(--border-dark-color);
}

.placeholder__icon {
  width: 48px;
  height: 48px;
  color: var(--text-tertiary);
}

.ghost-btn {
  border: 1px solid var(--border-color);
  border-radius: 999px;
  padding: var(--spacing-xs) var(--spacing-lg);
  background: transparent;
  color: var(--primary-color);
  font-weight: var(--font-weight-semibold);
  cursor: pointer;
  transition: var(--transition-base);
}

.ghost-btn:hover {
  background: rgba(59, 130, 246, 0.1);
}

.ghost-btn--danger {
  border-color: #fecdd3;
  color: var(--danger-color);
}

.ghost-btn--danger:hover {
  background: rgba(239, 68, 68, 0.1);
}

.loading-screen {
  min-height: 100vh;
  background: #0f172a;
  color: #cbd5f5;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  font-size: 14px;
}

.loading-screen__spinner {
  width: 48px;
  height: 48px;
  border: 4px solid rgba(148, 163, 184, 0.3);
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
