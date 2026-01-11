<template>
  <n-layout-header class="top-bar">
    <div class="top-bar__left">
      <h1 class="top-bar__title">SaaS Inventory</h1>
      <p class="top-bar__subtitle">
        欢迎你，{{ profile?.username ?? '访客' }} ·
        {{ profile?.tenant_name ?? '未绑定公司' }}（{{ profile?.tenant_code ?? '无编码' }}）
      </p>
    </div>
    <n-space align="center">
      <n-button secondary @click="openDocs">查看 API 文档</n-button>
      <n-button type="primary" @click="handleLogout">退出登录</n-button>
    </n-space>
  </n-layout-header>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const message = useMessage()

const profile = computed(() => auth.profile)

function openDocs() {
  window.open('docs/API_SPEC.md', '_blank')
}

async function handleLogout() {
  await auth.logout()
  message.success('已退出登录')
  router.replace({ name: 'login' })
}
</script>

<style scoped>
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background-color: #ffffff;
  border-bottom: 1px solid #e5e7eb;
  box-sizing: border-box;
}

.top-bar__left {
  display: flex;
  flex-direction: column;
}

.top-bar__title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.top-bar__subtitle {
  margin: 4px 0 0;
  color: #64748b;
  font-size: 14px;
}
</style>
