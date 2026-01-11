<template>
  <div class="page">
    <n-card>
      <n-tabs v-model:value="activeTab">
        <n-tab-pane name="general" tab="基础设置">
          <div class="empty-block">
            <p>基础设置内容待完善。</p>
          </div>
        </n-tab-pane>
        <n-tab-pane name="accounts" tab="账号管理">
          <div class="accounts">
            <div class="accounts__toolbar">
              <n-space>
                <n-button type="primary" data-variant="add" @click="openCreateModal">新增子账号</n-button>
                <n-button tertiary :loading="accountsLoading" @click="loadAccounts">刷新</n-button>
              </n-space>
            </div>
            <div class="table-card">
              <n-data-table :columns="accountColumns" :data="accounts" :loading="accountsLoading" :row-key="rowKey" />
            </div>
          </div>
        </n-tab-pane>
        <n-tab-pane name="logs" tab="操作日志">
          <div class="logs">
            <div class="logs__toolbar">
              <n-space>
                <n-button tertiary :loading="logsLoading" @click="loadLogs">刷新</n-button>
              </n-space>
            </div>
            <div class="table-card">
              <n-data-table :columns="logColumns" :data="logs" :loading="logsLoading" :row-key="logRowKey" />
            </div>
          </div>
        </n-tab-pane>
      </n-tabs>
    </n-card>

    <n-modal v-model:show="showCreateModal" preset="card" title="新增子账号" style="width: 480px">
      <n-form ref="createFormRef" :model="createForm" :rules="createRules" label-placement="top">
        <n-form-item label="用户名" path="username">
          <n-input v-model:value="createForm.username" placeholder="请输入用户名" />
        </n-form-item>
        <n-form-item label="邮箱" path="email">
          <n-input v-model:value="createForm.email" placeholder="请输入邮箱" />
        </n-form-item>
        <n-form-item label="手机号（可选）" path="phone">
          <n-input v-model:value="createForm.phone" placeholder="请输入手机号" />
        </n-form-item>
        <n-form-item label="初始密码" path="password">
          <n-input v-model:value="createForm.password" type="password" placeholder="不少于 8 位" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showCreateModal = false">取消</n-button>
          <n-button type="primary" :loading="creating" @click="handleCreate">提交</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { computed, h, onMounted, reactive, ref, watch } from 'vue'
import type { DataTableColumns, FormInst, FormRules } from 'naive-ui'
import { NButton, NPopconfirm, NSpace, NTag, useMessage } from 'naive-ui'
import type { SubAccount } from '../services/accounts'
import { createSubAccount, deleteSubAccount, fetchMyAccounts } from '../services/accounts'
import type { AuditLog } from '../services/logs'
import { fetchMyLogs } from '../services/logs'

const activeTab = ref<'general' | 'accounts' | 'logs'>('accounts')
const message = useMessage()

const accounts = ref<SubAccount[]>([])
const accountsLoading = ref(false)
const creating = ref(false)

const logs = ref<AuditLog[]>([])
const logsLoading = ref(false)

const showCreateModal = ref(false)
const createFormRef = ref<FormInst | null>(null)
const createForm = reactive({
  username: '',
  email: '',
  phone: '',
  password: '',
})

const createRules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入初始密码', trigger: 'blur' },
    { min: 8, message: '密码至少 8 位', trigger: 'blur' },
  ],
}

function rowKey(row: SubAccount) {
  return row.user_id
}

function formatDate(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString('zh-CN')
}

const accountColumns = computed<DataTableColumns<SubAccount>>(() => [
  { title: '用户名', key: 'username' },
  { title: '邮箱', key: 'email' },
  { title: '手机号', key: 'phone', render: (row) => row.phone ?? '—' },
  {
    title: '角色',
    key: 'role',
    render(row) {
      const type = row.role === 'company_admin' ? 'success' : row.role === 'super_admin' ? 'warning' : 'default'
      return h(NTag, { bordered: false, type }, { default: () => row.role })
    },
  },
  {
    title: '创建时间',
    key: 'created_at',
    render: (row) => formatDate(row.created_at),
  },
  {
    title: '操作',
    key: 'actions',
    render(row) {
      if (row.role !== 'user') {
        return h('span', '—')
      }
      return h(
        NPopconfirm,
        {
          onPositiveClick: () => handleDelete(row.user_id),
        },
        {
          default: () => '确定删除该子账号吗？',
          trigger: () =>
            h(
              NButton,
              {
                type: 'error',
                size: 'small',
                tertiary: true,
              },
              { default: () => '删除' },
            ),
        },
      )
    },
  },
])

function logRowKey(row: AuditLog) {
  return String(row.id)
}

const logColumns = computed<DataTableColumns<AuditLog>>(() => [
  {
    title: '时间',
    key: 'occurred_at',
    render: (row) => formatDate(row.occurred_at),
  },
  {
    title: '操作人',
    key: 'actor_name',
    render: (row) => row.actor_name ?? '系统',
  },
  { title: '动作', key: 'action' },
  {
    title: '详情',
    key: 'detail',
    render: (row) => JSON.stringify(row.detail) ?? '{}',
  },
])

async function loadAccounts() {
  accountsLoading.value = true
  try {
    accounts.value = await fetchMyAccounts()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载失败')
  } finally {
    accountsLoading.value = false
  }
}

async function loadLogs() {
  logsLoading.value = true
  try {
    logs.value = await fetchMyLogs()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载失败')
  } finally {
    logsLoading.value = false
  }
}

function openCreateModal() {
  Object.assign(createForm, {
    username: '',
    email: '',
    phone: '',
    password: '',
  })
  showCreateModal.value = true
}

async function handleCreate() {
  await createFormRef.value?.validate()
  creating.value = true
  try {
    await createSubAccount({
      username: createForm.username,
      email: createForm.email,
      phone: createForm.phone || undefined,
      password: createForm.password,
    })
    message.success('子账号创建成功')
    showCreateModal.value = false
    await loadAccounts()
    await loadLogs()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '创建失败')
  } finally {
    creating.value = false
  }
}

async function handleDelete(userId: string) {
  try {
    await deleteSubAccount(userId)
    message.success('删除成功')
    await loadAccounts()
    await loadLogs()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '删除失败')
  }
}

watch(
  activeTab,
  (val) => {
    if (val === 'accounts') {
      loadAccounts()
    }
    if (val === 'logs') {
      loadLogs()
    }
  },
  { immediate: true },
)

onMounted(() => {
  if (activeTab.value === 'accounts') {
    loadAccounts()
  }
  if (activeTab.value === 'logs') {
    loadLogs()
  }
})
</script>

<style scoped>
.page {
  padding: 24px;
}

.accounts,
.logs {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.accounts__toolbar,
.logs__toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.empty-block {
  min-height: 120px;
  display: flex;
  align-items: center;
  color: #64748b;
}
</style>
