<template>
  <div class="page">
    <n-space vertical size="large">
      <n-card title="公司列表">
        <div class="card-toolbar">
          <n-space>
            <n-button type="primary" @click="openCreateModal">创建公司</n-button>
            <n-button tertiary :loading="loading" @click="loadTenants">刷新</n-button>
          </n-space>
        </div>
        <div class="table-card">
          <n-data-table :columns="tenantColumns" :data="tenants" :row-key="rowKey" :loading="loading" />
        </div>
      </n-card>

      <n-card title="账号列表">
        <div class="card-toolbar">
          <n-space>
            <n-button tertiary :loading="accountsLoading" @click="loadAdminAccounts">刷新</n-button>
          </n-space>
        </div>
        <div class="table-card">
          <n-data-table :columns="accountColumns" :data="adminAccounts" :loading="accountsLoading" :row-key="accountRowKey" />
        </div>
      </n-card>
    </n-space>

    <n-modal v-model:show="showCreateModal" preset="card" title="创建公司" style="width: 560px">
      <n-form ref="createFormRef" :model="createForm" :rules="createRules" label-placement="top">
        <n-form-item label="公司名称" path="name">
          <n-input v-model:value="createForm.name" placeholder="请输入公司名称" />
        </n-form-item>
        <n-form-item label="公司编码（可选）" path="code">
          <n-input v-model:value="createForm.code" placeholder="不填则系统自动生成" />
        </n-form-item>
        <n-form-item label="使用截止日期（可选）" path="expiresAt">
          <n-date-picker
            v-model:value="createForm.expiresAt"
            type="datetime"
            clearable
            placeholder="选择截止日期时间"
            format="yyyy-MM-dd HH:mm:ss"
          />
        </n-form-item>
        <n-divider>管理员信息</n-divider>
        <n-form-item label="管理员邮箱" path="adminEmail">
          <n-input v-model:value="createForm.adminEmail" placeholder="请输入管理员邮箱" />
        </n-form-item>
        <n-form-item label="管理员账号" path="adminUsername">
          <n-input v-model:value="createForm.adminUsername" placeholder="用于登录的账号" />
        </n-form-item>
        <n-form-item label="管理员联系电话（可选）" path="adminPhone">
          <n-input v-model:value="createForm.adminPhone" placeholder="请输入联系电话" />
        </n-form-item>
        <n-form-item label="初始密码" path="adminPassword">
          <n-input v-model:value="createForm.adminPassword" type="password" placeholder="至少 8 位" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showCreateModal = false">取消</n-button>
          <n-button type="primary" :loading="creating" @click="handleCreate">提交</n-button>
        </n-space>
      </template>
    </n-modal>

    <n-modal v-model:show="showExpireModal" preset="card" title="设置使用时限" style="width: 420px">
      <p class="modal-hint">当前公司：{{ expireForm.tenantName }}</p>
      <n-form>
        <n-form-item label="使用截止日期">
          <n-date-picker
            v-model:value="expireForm.expiresAt"
            type="datetime"
            clearable
            placeholder="选择截止日期时间"
            format="yyyy-MM-dd HH:mm:ss"
          />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="space-between" style="width: 100%">
          <n-button text type="error" :disabled="updateLoading" @click="clearExpiration">清除时限</n-button>
          <n-space>
            <n-button @click="showExpireModal = false">取消</n-button>
            <n-button type="primary" :loading="updateLoading" @click="submitExpiration">保存</n-button>
          </n-space>
        </n-space>
      </template>
    </n-modal>

    <n-modal v-model:show="showResetModal" preset="card" title="修改密码" style="width: 420px">
      <p class="modal-hint">当前账号：{{ resetForm.username }}</p>
      <n-form ref="resetFormRef" :model="resetForm" :rules="resetRules" label-placement="top">
        <n-form-item label="新密码" path="newPassword">
          <n-input v-model:value="resetForm.newPassword" type="password" placeholder="至少 8 位" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showResetModal = false">取消</n-button>
          <n-button type="primary" :loading="resetting" @click="handleResetPassword">保存</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { computed, h, onMounted, reactive, ref } from 'vue'
import type { DataTableColumns, FormInst, FormRules } from 'naive-ui'
import { NButton, NSpace, NTag, useMessage } from 'naive-ui'
import type { AdminTenantDetail, AdminUserDetail } from '../services/admin'
import {
  createAdminTenant,
  fetchAdminTenants,
  fetchAdminUsers,
  updateAdminTenant,
  updateAdminUserPassword,
} from '../services/admin'

const message = useMessage()

const tenants = ref<AdminTenantDetail[]>([])
const loading = ref(false)
const creating = ref(false)
const updateLoading = ref(false)

const adminAccounts = ref<AdminUserDetail[]>([])
const accountsLoading = ref(false)

const showCreateModal = ref(false)
const showExpireModal = ref(false)
const showResetModal = ref(false)

const createFormRef = ref<FormInst | null>(null)
const resetFormRef = ref<FormInst | null>(null)

const createForm = reactive({
  name: '',
  code: '',
  expiresAt: null as number | null,
  adminEmail: '',
  adminUsername: '',
  adminPhone: '',
  adminPassword: '',
})

const expireForm = reactive({
  tenantId: '',
  tenantName: '',
  expiresAt: null as number | null,
})

const resetForm = reactive({
  userId: '',
  username: '',
  newPassword: '',
})

const createRules: FormRules = {
  name: [{ required: true, message: '请输入公司名称', trigger: 'blur' }],
  adminEmail: [{ required: true, message: '请输入管理员邮箱', trigger: 'blur' }],
  adminUsername: [{ required: true, message: '请输入管理员账号', trigger: 'blur' }],
  adminPassword: [
    { required: true, message: '请输入管理员密码', trigger: 'blur' },
    { min: 8, message: '密码至少 8 位', trigger: 'blur' },
  ],
}

const resetRules: FormRules = {
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 8, message: '密码至少 8 位', trigger: 'blur' },
  ],
}

function rowKey(row: AdminTenantDetail) {
  return row.tenant_id
}

function accountRowKey(row: AdminUserDetail) {
  return row.user_id
}

function formatDate(value: string | null) {
  if (!value) return '未设置'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString('zh-CN')
}

const tenantColumns = computed<DataTableColumns<AdminTenantDetail>>(() => [
  { title: '公司名称', key: 'name' },
  { title: '公司编码', key: 'code' },
  {
    title: '状态',
    key: 'status',
    render(row) {
      const type = row.status === 'ACTIVE' ? 'success' : row.status === 'INACTIVE' ? 'warning' : 'default'
      return h(NTag, { type, bordered: false }, { default: () => row.status })
    },
  },
  {
    title: '使用截止',
    key: 'expires_at',
    render(row) {
      const expired = row.expires_at ? Date.parse(row.expires_at) <= Date.now() : false
      const type = expired ? 'error' : row.expires_at ? 'primary' : 'default'
      return h(NTag, { type, bordered: false }, { default: () => formatDate(row.expires_at) })
    },
  },
  {
    title: '关联账号',
    key: 'users',
    render(row) {
      if (!row.users.length) return '—'
        return h(
          NSpace,
          { size: 'small' },
          {
            default: () =>
              row.users.map((user) =>
                h(NTag, { bordered: false }, { default: () => `${user.username}（${user.role}）` }),
              ),
          },
        )
    },
  },
  {
    title: '操作',
    key: 'actions',
    render(row) {
      return h(
        NButton,
        {
          size: 'small',
          onClick: () => openExpireModal(row),
        },
        { default: () => '设置时限' },
      )
    },
  },
])

const accountColumns = computed<DataTableColumns<AdminUserDetail>>(() => [
  { title: '用户名', key: 'username' },
  { title: '邮箱', key: 'email' },
  { title: '手机号', key: 'phone', render: (row) => row.phone ?? '—' },
  {
    title: '所属公司',
    key: 'tenant_name',
    render(row) {
      if (!row.tenant_name) return '—'
      return `${row.tenant_name}（${row.tenant_code ?? '无编码'}）`
    },
  },
  {
    title: '角色',
    key: 'role',
    render(row) {
      const type = row.role === 'super_admin' ? 'warning' : row.role === 'company_admin' ? 'success' : 'default'
      return h(NTag, { type, bordered: false }, { default: () => row.role })
    },
  },
  {
    title: '最后登录时间',
    key: 'last_login_at',
    render: (row) => formatDate(row.last_login_at),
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
      return h(
        NButton,
        {
          size: 'small',
          type: 'primary',
          tertiary: true,
          onClick: () => openResetModal(row),
        },
        { default: () => '修改密码' },
      )
    },
  },
])

async function loadTenants() {
  loading.value = true
  try {
    tenants.value = await fetchAdminTenants()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载失败')
  } finally {
    loading.value = false
  }
}

async function loadAdminAccounts() {
  accountsLoading.value = true
  try {
    adminAccounts.value = await fetchAdminUsers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载失败')
  } finally {
    accountsLoading.value = false
  }
}

function openCreateModal() {
  Object.assign(createForm, {
    name: '',
    code: '',
    expiresAt: null,
    adminEmail: '',
    adminUsername: '',
    adminPhone: '',
    adminPassword: '',
  })
  showCreateModal.value = true
}

async function handleCreate() {
  await createFormRef.value?.validate()
  creating.value = true
  try {
    await createAdminTenant({
      name: createForm.name,
      code: createForm.code || undefined,
      expires_at: createForm.expiresAt ? new Date(createForm.expiresAt).toISOString() : null,
      admin_email: createForm.adminEmail,
      admin_username: createForm.adminUsername,
      admin_phone: createForm.adminPhone || undefined,
      admin_password: createForm.adminPassword,
    })
    message.success('公司创建成功')
    showCreateModal.value = false
    await loadTenants()
    await loadAdminAccounts()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '创建失败')
  } finally {
    creating.value = false
  }
}

function openExpireModal(row: AdminTenantDetail) {
  expireForm.tenantId = row.tenant_id
  expireForm.tenantName = row.name
  expireForm.expiresAt = row.expires_at ? Date.parse(row.expires_at) : null
  showExpireModal.value = true
}

async function submitExpiration() {
  updateLoading.value = true
  try {
    await updateAdminTenant(expireForm.tenantId, {
      expires_at: expireForm.expiresAt ? new Date(expireForm.expiresAt).toISOString() : null,
    })
    message.success('已更新使用时限')
    showExpireModal.value = false
    await loadTenants()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '更新失败')
  } finally {
    updateLoading.value = false
  }
}

async function clearExpiration() {
  expireForm.expiresAt = null
  await submitExpiration()
}

function openResetModal(row: AdminUserDetail) {
  resetForm.userId = row.user_id
  resetForm.username = row.username
  resetForm.newPassword = ''
  showResetModal.value = true
}

const resetting = ref(false)

async function handleResetPassword() {
  await resetFormRef.value?.validate()
  resetting.value = true
  try {
    await updateAdminUserPassword(resetForm.userId, resetForm.newPassword)
    message.success('密码修改成功')
    showResetModal.value = false
    await loadAdminAccounts()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '修改失败')
  } finally {
    resetting.value = false
  }
}

onMounted(() => {
  loadTenants()
  loadAdminAccounts()
})
</script>
