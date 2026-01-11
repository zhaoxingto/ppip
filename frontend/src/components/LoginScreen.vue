<template>
  <div class="login">
    <div class="login__bg" />
    <div class="login__card">
      <div class="login__brand">
        <div class="login__logo">云</div>
        <h1>简易云工厂 ERP</h1>
        <p>新一代轻量级生产制造管理系统</p>
      </div>

      <form class="login__form" @submit="handleLogin">
        <label class="form-field">
          <span>账号</span>
          <div class="form-field__input">
            <User class="form-field__icon" />
            <input v-model="identifier" type="text" placeholder="手机号 / 用户名" />
          </div>
          <span class="form-field__hint">系统将以 {{ loginType === 'phone' ? '手机号' : '用户名' }} 模式验证</span>
        </label>

        <label class="form-field">
          <span>密码</span>
          <div class="form-field__input">
            <Lock class="form-field__icon" />
            <input v-model="password" type="password" placeholder="••••••••" />
          </div>
          <a class="form-field__link" href="#">忘记密码？</a>
        </label>


        <label class="form-remember">
          <input v-model="rememberMe" type="checkbox" />
          <span>记住用户名和密码</span>
        </label>

        <button class="login__submit" type="submit" :disabled="isLoading">
          <span v-if="isLoading" class="login__loading">登录中...</span>
          <template v-else>
            立即登录
            <ArrowRight class="login__submit-icon" />
          </template>
        </button>
        <p v-if="errorMessage" class="login__error">{{ errorMessage }}</p>
      </form>

      <p class="login__footer">
        还没有账号？
        <a href="#">申请试用</a>
      </p>
    </div>

    <p class="login__copyright">© 2023 Simple Cloud Factory. All rights reserved.</p>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, Lock, User } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'

const emit = defineEmits<{
  'login-success': []
}>()

const auth = useAuthStore()

const identifier = ref('')
const password = ref('')
const isLoading = ref(false)
const errorMessage = ref<string | null>(null)
const rememberMe = ref(false)

const loginType = computed<'username' | 'phone'>(() => {
  const value = identifier.value.trim()
  return /^\d{5,}$/.test(value) ? 'phone' : 'username'
})

async function handleLogin(event: Event) {
  event.preventDefault()
  if (isLoading.value) return
  if (!identifier.value || !password.value) {
    errorMessage.value = '请输入账号与密码'
    return
  }
  errorMessage.value = null
  isLoading.value = true
  try {
    await auth.login({
      login_type: loginType.value,
      identifier: identifier.value.trim(),
      password: password.value,
    })
    persistIfNeeded()
    emit('login-success')
  } catch (error: any) {
    const detail = error?.response?.data?.detail
    errorMessage.value =
      detail?.message?.zh ??
      detail?.message ??
      (typeof detail === 'string' ? detail : '登录失败，请检查账号或密码')
  } finally {
    isLoading.value = false
  }
}

const REMEMBER_KEY = 'login_form_credentials'

function persistIfNeeded() {
  if (!rememberMe.value) {
    localStorage.removeItem(REMEMBER_KEY)
    return
  }
  const payload = {
    identifier: identifier.value,
    password: password.value,
  }
  try {
    localStorage.setItem(REMEMBER_KEY, btoa(JSON.stringify(payload)))
  } catch {
    localStorage.removeItem(REMEMBER_KEY)
  }
}

function restoreIfExist() {
  const saved = localStorage.getItem(REMEMBER_KEY)
  if (!saved) return
  try {
    const decoded = JSON.parse(atob(saved))
    if (typeof decoded !== 'object' || decoded === null) return
    identifier.value = decoded.identifier ?? ''
    password.value = decoded.password ?? ''
    rememberMe.value = Boolean(decoded.identifier && decoded.password)
  } catch {
    localStorage.removeItem(REMEMBER_KEY)
  }
}

onMounted(() => {
  restoreIfExist()
})
</script>

<style scoped>
.login {
  min-height: 100vh;
  background: radial-gradient(circle at 20% 20%, rgba(59, 130, 246, 0.25), transparent 45%),
    radial-gradient(circle at 80% 30%, rgba(139, 92, 246, 0.2), transparent 50%), #0f172a;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-xxl) var(--spacing-md);
  position: relative;
  color: var(--text-primary);
}

.login__bg {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle, rgba(59, 130, 246, 0.3), transparent 60%);
  filter: blur(120px);
  pointer-events: none;
}

.login__card {
  width: 100%;
  max-width: 420px;
  background: var(--white);
  border-radius: var(--radius-xxl);
  padding: var(--spacing-xxxl);
  box-shadow: 0 30px 80px rgba(15, 23, 42, 0.55);
  position: relative;
  z-index: 1;
}

.login__brand {
  text-align: center;
  margin-bottom: var(--spacing-xxl);
}

.login__logo {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-lg);
  margin: 0 auto var(--spacing-md);
  background: linear-gradient(120deg, var(--primary-color), #6366f1);
  color: var(--text-white);
  font-weight: var(--font-weight-bold);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--font-size-xl);
  box-shadow: 0 12px 24px rgba(79, 70, 229, 0.35);
}

.login__brand h1 {
  margin: 0;
  font-size: var(--font-size-xxl);
  color: var(--text-primary);
}

.login__brand p {
  margin: var(--spacing-xs) 0 0;
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
}

.login__form {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
  color: var(--text-primary);
  font-size: var(--font-size-sm);
}

.form-field__input {
  position: relative;
  display: flex;
  align-items: center;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: var(--spacing-sm) var(--spacing-md);
  background: var(--background-gray);
}

.form-field__input input {
  border: none;
  background: transparent;
  width: 100%;
  font-size: var(--font-size-sm);
  padding-left: 32px;
  outline: none;
  color: var(--text-primary);
}

.form-field__icon {
  position: absolute;
  width: 18px;
  height: 18px;
  color: var(--text-tertiary);
}

.form-field__input:focus-within {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
  background: var(--white);
}

.form-field__link {
  align-self: flex-end;
  font-size: var(--font-size-xs);
  color: var(--primary-color);
  text-decoration: none;
}

.form-field__hint {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.form-remember {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
}

.form-remember input {
  width: 16px;
  height: 16px;
}

.login__submit {
  margin-top: var(--spacing-xs);
  width: 100%;
  border: none;
  border-radius: var(--radius-xl);
  padding: var(--spacing-md);
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
  color: var(--text-white);
  background: linear-gradient(120deg, var(--primary-color), #4f46e5);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-sm);
  cursor: pointer;
  box-shadow: 0 14px 30px rgba(59, 130, 246, 0.35);
  transition: var(--transition-base);
}

.login__submit:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  box-shadow: none;
}

.login__submit-icon {
  width: 18px;
  height: 18px;
}

.login__loading {
  animation: pulse 1s infinite;
}

.login__error {
  margin-top: var(--spacing-sm);
  text-align: center;
  color: var(--danger-color);
  font-size: var(--font-size-sm);
}

.login__footer {
  border-top: 1px solid var(--border-color);
  padding-top: var(--spacing-md);
  text-align: center;
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.login__footer a {
  color: var(--primary-color);
  text-decoration: none;
}

.login__copyright {
  position: absolute;
  bottom: var(--spacing-xl);
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
  text-align: center;
}

@keyframes pulse {
  0% {
    opacity: 0.4;
  }
  50% {
    opacity: 1;
  }
  100% {
    opacity: 0.4;
  }
}
</style>
