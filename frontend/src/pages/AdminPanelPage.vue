<template>
  <div class="page">
    <n-space vertical size="large">
      <n-card title="运营总览">
        <div class="stat-grid">
          <div class="stat-card">
            <p class="stat-label">公司总数</p>
            <p class="stat-value">{{ tenants.length }}</p>
          </div>
          <div class="stat-card">
            <p class="stat-label">活跃公司</p>
            <p class="stat-value">{{ activeTenants }}</p>
          </div>
          <div class="stat-card">
            <p class="stat-label">账号总数</p>
            <p class="stat-value">{{ users.length }}</p>
          </div>
          <div class="stat-card">
            <p class="stat-label">管理员账号</p>
            <p class="stat-value">{{ privilegedAccounts }}</p>
          </div>
        </div>
      </n-card>

      <n-card title="公司列表">
        <div class="card-toolbar">
          <n-button tertiary :loading="tenantsLoading" @click="loadTenants">刷新</n-button>
        </div>
        <div class="table-card">
          <n-data-table :columns="tenantColumns" :data="tenants" :loading="tenantsLoading" :row-key="rowKey" />
        </div>
      </n-card>

      <n-card title="账号列表">
        <div class="card-toolbar">
          <n-button tertiary :loading="usersLoading" @click="loadUsers">刷新</n-button>
        </div>
        <div class="table-card">
          <n-data-table :columns="userColumns" :data="users" :loading="usersLoading" :row-key="userRowKey" />
        </div>
      </n-card>
    </n-space>
  </div>
</template>

<script setup lang="ts">
import { computed, h, onMounted, ref } from 'vue'
import type { DataTableColumns } from 'naive-ui'
import { NTag, useMessage } from 'naive-ui'
import type { AdminTenantDetail, AdminUserDetail } from '../services/admin'
import { fetchAdminTenants, fetchAdminUsers } from '../services/admin'

const message = useMessage()

const tenants = ref<AdminTenantDetail[]>([])
const users = ref<AdminUserDetail[]>([])

const tenantsLoading = ref(false)
const usersLoading = ref(false)

const activeTenants = computed(() => tenants.value.filter((tenant) => tenant.status === 'ACTIVE').length)
const privilegedAccounts = computed(() => users.value.filter((user) => user.role !== 'user').length)

const tenantColumns = computed<DataTableColumns<AdminTenantDetail>>(() => [
  { title: '公司名称', key: 'name' },
  { title: '公司编码', key: 'code' },
  {
    title: '状态',
    key: 'status',
    render(row) {
      const type = row.status === 'ACTIVE' ? 'success' : row.status === 'INACTIVE' ? 'warning' : 'default'
      return h(NTag, { bordered: false, type }, { default: () => row.status })
    },
  },
  {
    title: '使用截止',
    key: 'expires_at',
    render(row) {
      const expired = row.expires_at ? Date.parse(row.expires_at) < Date.now() : false
      const type = expired ? 'error' : row.expires_at ? 'primary' : 'default'
      return h(NTag, { bordered: false, type }, { default: () => formatDate(row.expires_at) })
    },
  },
  {
    title: '关联账号数',
    key: 'users',
    render(row) {
      return row.users.length
    },
  },
])

const userColumns = computed<DataTableColumns<AdminUserDetail>>(() => [
  { title: '用户名', key: 'username' },
  { title: '邮箱', key: 'email' },
  {
    title: '角色',
    key: 'role',
    render(row) {
      const type = row.role === 'super_admin' ? 'warning' : row.role === 'company_admin' ? 'success' : 'default'
      return h(NTag, { bordered: false, type }, { default: () => row.role })
    },
  },
  {
    title: '所属公司',
    key: 'tenant_name',
    render(row) {
      if (!row.tenant_name) return '—'
      return `${row.tenant_name}（${row.tenant_code ?? '无编码'}）`
    },
  },
  {
    title: '最后登录',
    key: 'last_login_at',
    render(row) {
      return formatDate(row.last_login_at)
    },
  },
  {
    title: '创建时间',
    key: 'created_at',
    render(row) {
      return formatDate(row.created_at)
    },
  },
])

function formatDate(value: string | null) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return value
  }
  return date.toLocaleString('zh-CN')
}

function rowKey(row: AdminTenantDetail) {
  return row.tenant_id
}

function userRowKey(row: AdminUserDetail) {
  return row.user_id
}

async function loadTenants() {
  tenantsLoading.value = true
  try {
    tenants.value = await fetchAdminTenants()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '公司数据加载失败')
  } finally {
    tenantsLoading.value = false
  }
}

async function loadUsers() {
  usersLoading.value = true
  try {
    users.value = await fetchAdminUsers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '账号数据加载失败')
  } finally {
    usersLoading.value = false
  }
}

onMounted(async () => {
  await Promise.all([loadTenants(), loadUsers()])
})
</script>

<style scoped>
.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 16px;
}

.stat-card {
  background: #f8fafc;
  border-radius: 12px;
  padding: 16px;
}

.stat-label {
  margin: 0;
  color: #94a3b8;
  font-size: 13px;
}

.stat-value {
  margin: 6px 0 0;
  font-size: 24px;
  font-weight: 600;
  color: #0f172a;
}
</style>
