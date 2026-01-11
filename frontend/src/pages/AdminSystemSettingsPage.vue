<template>
  <div class="page system-settings">
    <header class="card-toolbar">
      <div>
        <h1>系统设置（超级管理员）</h1>
        <p>配置访问令牌与刷新令牌的有效期，单位：分钟。</p>
      </div>
      <n-space>
        <n-button tertiary :loading="loading" @click="loadConfig">刷新</n-button>
        <n-button type="primary" :loading="saving" @click="saveConfig">保存</n-button>
      </n-space>
    </header>

    <n-card class="table-card">
      <n-form :model="form" :rules="rules" label-placement="top" :disabled="loading">
        <div class="form-grid">
          <n-form-item label="访问令牌有效期（分钟）" path="access">
            <n-input-number v-model:value="form.access" :min="5" :max="1440" placeholder="5 - 1440" />
            <small class="hint">默认 30 分钟，建议根据安全要求调整。</small>
          </n-form-item>
          <n-form-item label="刷新令牌有效期（分钟）" path="refresh">
            <n-input-number v-model:value="form.refresh" :min="60" :max="86400" placeholder="60 - 86400" />
            <small class="hint">默认 7 天（10080 分钟），需大于访问令牌时长。</small>
          </n-form-item>
        </div>
      </n-form>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import type { FormRules } from 'naive-ui'
import { useMessage, NButton, NSpace, NCard, NForm, NFormItem, NInputNumber } from 'naive-ui'
import { systemSettingsApi } from '../services/systemSettings'

const message = useMessage()
const loading = ref(false)
const saving = ref(false)
const form = reactive({
  access: 30,
  refresh: 60 * 24 * 7,
})

const rules: FormRules = {
  access: [
    { required: true, message: '请输入访问令牌时长' },
    {
      validator: (_rule, value: number) => value >= 5 && value <= 1440,
      message: '范围 5~1440',
    },
  ],
  refresh: [
    { required: true, message: '请输入刷新令牌时长' },
    {
      validator: (_rule, value: number) => value >= 60 && value <= 86400,
      message: '范围 60~86400',
    },
    {
      validator: () => form.refresh > form.access,
      message: '刷新令牌需大于访问令牌时长',
    },
  ],
}

async function loadConfig() {
  loading.value = true
  try {
    const data = await systemSettingsApi.getTokenConfig()
    form.access = data.access_token_expire_minutes
    form.refresh = data.refresh_token_expire_minutes
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载失败')
  } finally {
    loading.value = false
  }
}

async function saveConfig() {
  saving.value = true
  try {
    await systemSettingsApi.updateTokenConfig({
      access_token_expire_minutes: form.access,
      refresh_token_expire_minutes: form.refresh,
    })
    message.success('已保存令牌时长设置')
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(loadConfig)
</script>

<style scoped>
.system-settings {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-toolbar h1 {
  margin: 0 0 6px;
}

.card-toolbar p {
  margin: 0;
  color: #64748b;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
}

.hint {
  display: block;
  color: #94a3b8;
  margin-top: 6px;
}
</style>
