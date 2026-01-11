<template>
  <n-layout class="page">
    <n-layout-header class="page__header">
      <n-text class="logo">SaaS Inventory</n-text>
    </n-layout-header>
    <n-layout-content class="page__content">
      <n-card title="登录" class="login-card">
        <n-form :model="form" :rules="rules" ref="formRef" label-placement="top">
          <n-form-item label="登录方式" path="login_type">
            <n-radio-group v-model:value="form.login_type" size="small">
              <n-space>
                <n-radio value="username">用户名</n-radio>
                <n-radio value="phone">手机号</n-radio>
              </n-space>
            </n-radio-group>
          </n-form-item>
          <n-form-item :label="form.login_type === 'username' ? '用户名' : '手机号'" path="identifier">
            <n-input
              v-model:value="form.identifier"
              :placeholder="form.login_type === 'username' ? '请输入用户名' : '请输入手机号'"
            />
          </n-form-item>
          <n-form-item label="密码" path="password">
            <n-input v-model:value="form.password" :type="passwordInputType" placeholder="请输入密码">
              <template #suffix>
                <n-button
                  text
                  type="primary"
                  class="password-toggle"
                  @mousedown.prevent
                  @click="togglePasswordVisible"
                >
                  <n-icon :component="passwordVisible ? EyeOffOutline : EyeOutline" size="18" />
                </n-button>
              </template>
            </n-input>
          </n-form-item>
          <n-space justify="space-between" align="center">
            <n-checkbox v-model:checked="rememberMe">记住用户名和密码</n-checkbox>
            <n-button type="primary" :loading="loading" @click="handleLogin">登录</n-button>
          </n-space>
        </n-form>
      </n-card>
    </n-layout-content>
  </n-layout>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useMessage, type FormInst, type FormRules } from 'naive-ui'
import { EyeOutline, EyeOffOutline } from '@vicons/ionicons5'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const message = useMessage()

const formRef = ref<FormInst | null>(null)
const form = ref({
  login_type: 'username' as 'username' | 'phone',
  identifier: '',
  password: '',
})
const loading = ref(false)
const rememberMe = ref(false)
const passwordVisible = ref(false)
const passwordInputType = computed(() => (passwordVisible.value ? 'text' : 'password'))

const rules: FormRules = {
  identifier: [{ required: true, message: '请输入登录账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const redirectTo = (route.query.redirect as string) ?? '/'
const REMEMBER_KEY = 'login_remember'

function togglePasswordVisible() {
  passwordVisible.value = !passwordVisible.value
}

function persistCredentials() {
  if (!rememberMe.value) {
    localStorage.removeItem(REMEMBER_KEY)
    return
  }
  const payload = {
    login_type: form.value.login_type,
    identifier: form.value.identifier,
    password: form.value.password,
  }
  try {
    localStorage.setItem(REMEMBER_KEY, btoa(JSON.stringify(payload)))
  } catch {
    localStorage.removeItem(REMEMBER_KEY)
  }
}

function restoreCredentials() {
  const saved = localStorage.getItem(REMEMBER_KEY)
  if (!saved) return
  try {
    const decoded = JSON.parse(atob(saved))
    if (typeof decoded !== 'object' || decoded === null) return
    form.value.login_type = decoded.login_type === 'phone' ? 'phone' : 'username'
    form.value.identifier = decoded.identifier ?? ''
    form.value.password = decoded.password ?? ''
    rememberMe.value = true
  } catch {
    localStorage.removeItem(REMEMBER_KEY)
  }
}

async function handleLogin() {
  await formRef.value?.validate()
  try {
    loading.value = true
    const result = await auth.login(form.value)
    await auth.fetchProfile()
    persistCredentials()
    message.success('登录成功')
    if (result.user.role === 'super_admin') {
      router.replace({ name: 'admin-panel' })
    } else {
      router.replace(redirectTo)
    }
  } catch (error: any) {
    const detail = error?.response?.data?.detail
    if (detail?.code === 'TENANT_EXPIRED') {
      auth.clearTokens()
      router.replace({
        name: 'tenant-expired',
        query: {
          name: detail.meta?.tenant_name ?? '',
          expires_at: detail.meta?.expires_at ?? '',
        },
      })
      return
    }
    message.error(detail?.message?.zh ?? '登录失败')
  } finally {
    loading.value = false
  }
}

watch(rememberMe, (checked) => {
  if (!checked) {
    localStorage.removeItem(REMEMBER_KEY)
  }
})

onMounted(() => {
  restoreCredentials()
})
</script>

<style scoped>
.page {
  height: 100%;
  background: linear-gradient(135deg, var(--background-gray) 0%, var(--white) 100%);
}

.page__header {
  display: flex;
  align-items: center;
  padding: var(--spacing-xxl);
}

.logo {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
}

.page__content {
  display: flex;
  justify-content: center;
  align-items: center;
  height: calc(100% - 80px);
}

.login-card {
  width: 360px;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-large);
}

.password-toggle {
  padding: 0;
  width: 32px;
  display: flex;
  justify-content: center;
  align-items: center;
}
</style>
