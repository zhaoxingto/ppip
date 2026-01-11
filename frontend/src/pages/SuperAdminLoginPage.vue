<template>
  <div class="super-login">
    <n-card class="super-login__card" title="系统维护入口">
      <p class="super-login__hint">此页面仅供平台超级管理员使用。</p>
      <n-form ref="formRef" :model="form" :rules="rules" label-placement="top">
        <n-form-item label="管理员账号" path="username">
          <n-input v-model:value="form.username" placeholder="请输入管理员账号" />
        </n-form-item>
        <n-form-item label="密码" path="password">
          <n-input v-model:value="form.password" type="password" placeholder="请输入密码" />
        </n-form-item>
        <n-space justify="space-between" align="center">
          <n-button text @click="goBack">返回普通登录</n-button>
          <n-button type="primary" :loading="loading" @click="handleLogin">登录超级后台</n-button>
        </n-space>
      </n-form>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage, type FormInst, type FormRules } from 'naive-ui'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const message = useMessage()

const formRef = ref<FormInst | null>(null)
const form = ref({
  username: '',
  password: '',
})
const loading = ref(false)

const rules: FormRules = {
  username: [{ required: true, message: '请输入管理员账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

function goBack() {
  router.push({ name: 'login' })
}

async function handleLogin() {
  await formRef.value?.validate()
  loading.value = true
  try {
    const result = await auth.login({
      login_type: 'username',
      identifier: form.value.username,
      password: form.value.password,
    })
    if (result.user.role !== 'super_admin') {
      await auth.logout()
      message.error('该账号不具备超级管理员权限')
      return
    }
    await auth.fetchProfile()
    message.success('欢迎进入超级后台')
    router.replace({ name: 'admin-panel' })
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.super-login {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: radial-gradient(circle at top, #1f2937 0%, #0f172a 60%, #020617 100%);
  padding: 24px;
  box-sizing: border-box;
}

.super-login__card {
  width: 360px;
  background: rgba(15, 23, 42, 0.92);
  color: #e2e8f0;
  border: 1px solid rgba(148, 163, 184, 0.2);
  box-shadow: 0 24px 60px rgba(15, 23, 42, 0.5);
}

.super-login__hint {
  margin-top: 0;
  margin-bottom: 16px;
  font-size: 13px;
  color: #94a3b8;
}
</style>
