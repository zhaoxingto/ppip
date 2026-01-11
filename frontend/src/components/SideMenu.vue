<template>
  <div class="side-menu">
    <div class="side-menu__brand">
      <img src="/logo.svg" alt="SaaS Inventory" class="side-menu__logo" />
      <div class="side-menu__brand-text">
        <span class="side-menu__title">SaaS 进销存</span>
        <span class="side-menu__company">{{ companyName }}</span>
      </div>
    </div>
    <div class="side-menu__divider"></div>
    <n-menu
      :options="menuOptions"
      :value="activeKey"
      @update:value="handleUpdateValue"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, h } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { MenuOption } from 'naive-ui'
import { NIcon } from 'naive-ui'
import {
  HomeOutline,
  ClipboardOutline,
  CartOutline,
  CubeOutline,
  CashOutline,
  StatsChartOutline,
  SettingsOutline,
  ShieldCheckmarkOutline,
} from '@vicons/ionicons5'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const iconMap: Record<string, any> = {
  'home-outline': HomeOutline,
  'clipboard-outline': ClipboardOutline,
  'cart-outline': CartOutline,
  'cube-outline': CubeOutline,
  'cash-outline': CashOutline,
  'stats-chart-outline': StatsChartOutline,
  'settings-outline': SettingsOutline,
  'shield-checkmark-outline': ShieldCheckmarkOutline,
}

function renderIcon(icon?: string) {
  const component = icon ? iconMap[icon] : undefined
  if (!component) return undefined
  return () => h(NIcon, null, { default: () => h(component) })
}

function toMenuOption(item: any): MenuOption {
  const option: MenuOption = {
    label: item.title,
    key: item.name,
  }
  const iconRenderer = renderIcon(item.icon)
  if (iconRenderer) {
    option.icon = iconRenderer
  }
  if (item.children && item.children.length) {
    option.children = item.children.map(toMenuOption)
  }
  return option
}

const menuOptions = computed<MenuOption[]>(() => auth.menus.map(toMenuOption))
const activeKey = computed(() => (route.name as string) ?? 'dashboard')
const companyName = computed(() => auth.profile?.tenant_name ?? '未绑定公司')

function handleUpdateValue(key: string) {
  router.push({ name: key })
}
</script>

<style scoped>
.side-menu {
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 16px 12px;
  box-sizing: border-box;
}

.side-menu__brand {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.side-menu__logo {
  width: 36px;
  height: 36px;
  border-radius: 8px;
}

.side-menu__brand-text {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.side-menu__title {
  font-size: 16px;
  font-weight: 600;
}

.side-menu__company {
  font-size: 13px;
  color: #475569;
}

.side-menu__divider {
  height: 1px;
  background: #e2e8f0;
  margin: 12px 0;
}
</style>
