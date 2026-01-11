<template>
  <div class="dashboard">
    <n-card title="快速操作" class="dashboard__card">
      <n-space>
        <n-button @click="checkHealth" :loading="checking">检查服务健康</n-button>
        <n-button @click="refreshProfile" :loading="loadingProfile">刷新资料</n-button>
      </n-space>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useMessage } from 'naive-ui'
import { useAuthStore } from '../stores/auth'
import http from '../services/http'

const auth = useAuthStore()
const message = useMessage()
const checking = ref(false)
const loadingProfile = ref(false)

async function refreshProfile() {
  loadingProfile.value = true
  try {
    await auth.fetchProfile()
    message.success('资料已刷新')
  } finally {
    loadingProfile.value = false
  }
}

async function checkHealth() {
  checking.value = true
  try {
    const { data } = await http.get('/health')
    message.success(`服务状态：${data.status}`)
  } finally {
    checking.value = false
  }
}

onMounted(async () => {
  if (!auth.profile) {
    await refreshProfile()
  }
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.dashboard__card {
  max-width: 520px;
}
</style>
