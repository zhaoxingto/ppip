<template>
  <div class="expired">
    <n-card class="expired__card" title="公司使用期限已到">
      <p>抱歉，所属公司 <strong>{{ tenantName }}</strong> 的服务已过期。</p>
      <p>请联系公司管理员或平台客服，完成续费后再尝试登录。</p>
      <p v-if="expiresAt">到期时间：{{ formattedExpiresAt }}</p>
      <n-space justify="end" class="expired__actions">
        <n-button type="primary" @click="goLogin">返回登录</n-button>
      </n-space>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const tenantName = computed(() => (route.query.name as string) || '所属公司')
const expiresAt = computed(() => route.query.expires_at as string | undefined)

const formattedExpiresAt = computed(() => {
  if (!expiresAt.value) return '—'
  const date = new Date(expiresAt.value)
  if (Number.isNaN(date.getTime())) return '—'
  return date.toLocaleString()
})

function goLogin() {
  router.replace({ name: 'login' })
}
</script>

<style scoped>
.expired {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #f2f4f8 0%, #ffffff 100%);
  padding: 24px;
  box-sizing: border-box;
}

.expired__card {
  width: 420px;
}

.expired__actions {
  margin-top: 16px;
}
</style>
