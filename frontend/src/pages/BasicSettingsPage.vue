<template>
  <div class="page">
    <n-card :bordered="false" :content-style="{ padding: '0' }">
      <n-tabs v-model:value="activeTab">
        <n-tab-pane name="suppliers" tab="供应商">
          <section class="supplier-section">
            <div class="supplier-section__header">
              <div>
                <h2>供应商管理</h2>
                <p>集中查看合作伙伴资料、联系方式与备注信息。</p>
              </div>
              <div class="supplier-section__actions">
                <n-button tertiary :loading="supplierLoading" @click="loadSuppliers">刷新</n-button>
                <n-button type="primary" data-variant="add" @click="openSupplierModal()">＋ 新增供应商</n-button>
              </div>
            </div>
            <div class="supplier-table-card">
              <table class="supplier-table">
                <thead>
                  <tr>
                    <th>供应商</th>
                    <th>联系人</th>
                    <th>联系方式</th>
                    <th>地址</th>
                    <th>备注</th>
                    <th class="text-center">操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="supplier in suppliers" :key="supplier.supplier_id">
                    <td>
                      <div class="supplier-name">
                        <strong>{{ supplier.name }}</strong>
                        <span v-if="supplier.code">编码：{{ supplier.code }}</span>
                      </div>
                    </td>
                    <td>{{ supplier.contact_name ?? '—' }}</td>
                    <td>
                      <div class="supplier-contact">
                        <span>{{ supplier.contact_phone ?? '—' }}</span>
                        <span v-if="supplier.email" class="supplier-contact__email">{{ supplier.email }}</span>
                      </div>
                    </td>
                    <td>{{ supplier.address ?? '—' }}</td>
                    <td>{{ supplier.note ?? '—' }}</td>
                    <td class="supplier-actions">
                      <n-button text type="primary" @click="openSupplierModal(supplier)">编辑</n-button>
                      <n-popconfirm
                        negative-text="取消"
                        positive-text="删除"
                        @positive-click="handleDeleteSupplier(supplier.supplier_id)"
                      >
                        <template #trigger>
                          <n-button text type="error">删除</n-button>
                        </template>
                        确认删除该供应商吗？
                      </n-popconfirm>
                    </td>
                  </tr>
                  <tr v-if="!supplierLoading && !suppliers.length">
                    <td colspan="6" class="supplier-empty">暂无供应商，请先创建</td>
                  </tr>
                </tbody>
              </table>
              <div v-if="supplierLoading" class="supplier-table__loading">
                <n-spin size="small" />
              </div>
            </div>
          </section>
        </n-tab-pane>

        <n-tab-pane name="customers" tab="客户">
          <section class="section">
            <div class="section__toolbar">
              <n-space>
                <n-button type="primary" data-variant="add" @click="openCustomerModal()">新增客户</n-button>
                <n-button tertiary :loading="customerLoading" @click="loadCustomers">刷新</n-button>
              </n-space>
            </div>
            <div class="table-card">
              <n-data-table
                :columns="customerColumns"
                :data="customers"
                :loading="customerLoading"
                :row-key="rowKey"
              />
            </div>
          </section>
        </n-tab-pane>

        <n-tab-pane name="terminal-customers" tab="终端客户">
          <section class="section">
            <div class="section__toolbar">
              <n-space>
                <n-button type="primary" data-variant="add" @click="openTerminalCustomerModal()">新增终端客户</n-button>
                <n-select
                  v-model:value="terminalCustomerFilterCustomerId"
                  :options="customerSelectOptions"
                  clearable
                  filterable
                  placeholder="筛选所属客户"
                  style="min-width: 220px"
                  @update:value="handleTerminalCustomerFilterChange"
                />
                <n-button tertiary :loading="terminalCustomerLoading" @click="loadTerminalCustomers">刷新</n-button>
              </n-space>
            </div>
            <div class="table-card">
              <n-data-table
                :columns="terminalCustomerColumns"
                :data="terminalCustomers"
                :loading="terminalCustomerLoading"
                :row-key="rowKey"
              />
            </div>
          </section>
        </n-tab-pane>

        <n-tab-pane name="units" tab="计量单位">
          <section class="section">
            <div class="section__toolbar">
              <n-space>
                <n-button type="primary" data-variant="add" @click="openUnitModal()">新增单位</n-button>
                <n-button tertiary :loading="unitLoading" @click="loadUnits">刷新</n-button>
              </n-space>
            </div>
            <div class="table-card">
              <n-data-table
                :columns="unitColumns"
                :data="units"
                :loading="unitLoading"
                :row-key="rowKey"
              />
            </div>
          </section>
        </n-tab-pane>

        <n-tab-pane name="warehouses" tab="仓库">
          <section class="section">
            <div class="section__toolbar">
              <n-space>
                <n-button type="primary" data-variant="add" @click="openWarehouseModal()">新增仓库</n-button>
                <n-button tertiary :loading="warehouseLoading" @click="loadWarehouses">刷新</n-button>
              </n-space>
            </div>
            <div class="table-card">
              <n-data-table
                :columns="warehouseColumns"
                :data="warehouses"
                :loading="warehouseLoading"
                :row-key="rowKey"
              />
            </div>
          </section>
        </n-tab-pane>

        <n-tab-pane name="accounts" tab="结算账户">
          <section class="section">
            <div class="section__toolbar">
              <n-space>
                <n-button type="primary" data-variant="add" @click="openAccountModal()">新增账户</n-button>
                <n-button tertiary :loading="accountLoading" @click="loadAccounts">刷新</n-button>
              </n-space>
            </div>
            <div class="table-card">
              <n-data-table
                :columns="accountColumns"
                :data="accounts"
                :loading="accountLoading"
                :row-key="rowKey"
              />
            </div>
          </section>
        </n-tab-pane>
      </n-tabs>
    </n-card>

    <!-- Supplier Modal -->
    <n-modal
      v-model:show="showSupplierModal"
      preset="card"
      :title="supplierEditingId ? '编辑供应商' : '新增供应商'"
      style="width: 520px"
    >
      <n-form ref="supplierFormRef" :model="supplierForm" :rules="supplierRules" label-placement="top">
        <n-form-item label="名称" path="name">
          <n-input v-model:value="supplierForm.name" placeholder="请输入供应商名称" />
        </n-form-item>
        <n-form-item label="编码" path="code">
          <n-input v-model:value="supplierForm.code" placeholder="请输入供应商编码" />
        </n-form-item>
        <n-form-item label="联系人" path="contact_name">
          <n-input v-model:value="supplierForm.contact_name" placeholder="联系人姓名" />
        </n-form-item>
        <n-form-item label="联系电话" path="contact_phone">
          <n-input v-model:value="supplierForm.contact_phone" placeholder="联系电话" />
        </n-form-item>
        <n-form-item label="邮箱" path="email">
          <n-input v-model:value="supplierForm.email" placeholder="邮箱地址" />
        </n-form-item>
        <n-form-item label="地址" path="address">
          <n-input v-model:value="supplierForm.address" placeholder="联系地址" />
        </n-form-item>
        <n-form-item label="备注" path="note">
          <n-input v-model:value="supplierForm.note" type="textarea" placeholder="备注信息" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="closeSupplierModal">取消</n-button>
          <n-button type="primary" :loading="supplierSubmitting" @click="submitSupplier">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- Customer Modal -->
    <n-modal
      v-model:show="showCustomerModal"
      preset="card"
      :title="customerEditingId ? '编辑客户' : '新增客户'"
      style="width: 520px"
    >
      <n-form ref="customerFormRef" :model="customerForm" :rules="customerRules" label-placement="top">
        <n-form-item label="名称" path="name">
          <n-input v-model:value="customerForm.name" placeholder="请输入客户名称" />
        </n-form-item>
        <n-form-item label="编码" path="code">
          <n-input v-model:value="customerForm.code" placeholder="请输入客户编码" />
        </n-form-item>
        <n-form-item label="联系人" path="contact_name">
          <n-input v-model:value="customerForm.contact_name" placeholder="联系人姓名" />
        </n-form-item>
        <n-form-item label="联系电话" path="contact_phone">
          <n-input v-model:value="customerForm.contact_phone" placeholder="联系电话" />
        </n-form-item>
        <n-form-item label="邮箱" path="email">
          <n-input v-model:value="customerForm.email" placeholder="邮箱地址" />
        </n-form-item>
        <n-form-item label="地址" path="address">
          <n-input v-model:value="customerForm.address" placeholder="联系地址" />
        </n-form-item>
        <n-form-item label="备注" path="note">
          <n-input v-model:value="customerForm.note" type="textarea" placeholder="备注信息" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="closeCustomerModal">取消</n-button>
          <n-button type="primary" :loading="customerSubmitting" @click="submitCustomer">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- Terminal Customer Modal -->
    <n-modal
      v-model:show="showTerminalCustomerModal"
      preset="card"
      :title="terminalCustomerEditingId ? '编辑终端客户' : '新增终端客户'"
      style="width: 520px"
    >
      <n-form
        ref="terminalCustomerFormRef"
        :model="terminalCustomerForm"
        :rules="terminalCustomerRules"
        label-placement="top"
      >
        <n-form-item label="所属客户" path="customer_id">
          <n-select
            v-model:value="terminalCustomerForm.customer_id"
            :options="customerSelectOptions"
            :loading="customerLoading"
            filterable
            placeholder="请选择所属客户"
          />
        </n-form-item>
        <n-form-item label="终端名称" path="name">
          <n-input v-model:value="terminalCustomerForm.name" placeholder="请输入终端客户名称" />
        </n-form-item>
        <n-form-item label="联系人" path="contact_name">
          <n-input v-model:value="terminalCustomerForm.contact_name" placeholder="联系人" />
        </n-form-item>
        <n-form-item label="联系电话" path="contact_phone">
          <n-input v-model:value="terminalCustomerForm.contact_phone" placeholder="联系电话" />
        </n-form-item>
        <n-form-item label="地址" path="address">
          <n-input v-model:value="terminalCustomerForm.address" placeholder="联系地址" />
        </n-form-item>
        <n-form-item label="备注" path="note">
          <n-input v-model:value="terminalCustomerForm.note" type="textarea" placeholder="备注信息" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="closeTerminalCustomerModal">取消</n-button>
          <n-button type="primary" :loading="terminalCustomerSubmitting" @click="submitTerminalCustomer">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- Unit Modal -->
    <n-modal
      v-model:show="showUnitModal"
      preset="card"
      :title="unitEditingId ? '编辑单位' : '新增单位'"
      style="width: 480px"
    >
      <n-form ref="unitFormRef" :model="unitForm" :rules="unitRules" label-placement="top">
        <n-form-item label="名称" path="name">
          <n-input v-model:value="unitForm.name" placeholder="请输入单位名称" />
        </n-form-item>
        <n-form-item label="符号" path="symbol">
          <n-input v-model:value="unitForm.symbol" placeholder="请输入单位符号" />
        </n-form-item>
        <n-form-item label="描述" path="description">
          <n-input v-model:value="unitForm.description" type="textarea" placeholder="补充说明" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="closeUnitModal">取消</n-button>
          <n-button type="primary" :loading="unitSubmitting" @click="submitUnit">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- Warehouse Modal -->
    <n-modal
      v-model:show="showWarehouseModal"
      preset="card"
      :title="warehouseEditingId ? '编辑仓库' : '新增仓库'"
      style="width: 520px"
    >
      <n-form ref="warehouseFormRef" :model="warehouseForm" :rules="warehouseRules" label-placement="top">
        <n-form-item label="名称" path="name">
          <n-input v-model:value="warehouseForm.name" placeholder="请输入仓库名称" />
        </n-form-item>
        <n-form-item label="编码" path="code">
          <n-input v-model:value="warehouseForm.code" placeholder="请输入仓库编码" />
        </n-form-item>
        <n-form-item label="负责人" path="manager">
          <n-input v-model:value="warehouseForm.manager" placeholder="负责人姓名" />
        </n-form-item>
        <n-form-item label="联系电话" path="phone">
          <n-input v-model:value="warehouseForm.phone" placeholder="联系电话" />
        </n-form-item>
        <n-form-item label="地址" path="address">
          <n-input v-model:value="warehouseForm.address" placeholder="仓库地址" />
        </n-form-item>
        <n-form-item label="备注" path="note">
          <n-input v-model:value="warehouseForm.note" type="textarea" placeholder="备注信息" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="closeWarehouseModal">取消</n-button>
          <n-button type="primary" :loading="warehouseSubmitting" @click="submitWarehouse">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- Account Modal -->
    <n-modal
      v-model:show="showAccountModal"
      preset="card"
      :title="accountEditingId ? '编辑账户' : '新增账户'"
      style="width: 520px"
    >
      <n-form ref="accountFormRef" :model="accountForm" :rules="accountRules" label-placement="top">
        <n-form-item label="名称" path="name">
          <n-input v-model:value="accountForm.name" placeholder="请输入账户名称" />
        </n-form-item>
        <n-form-item label="编码" path="code">
          <n-input v-model:value="accountForm.code" placeholder="请输入账户编码" />
        </n-form-item>
        <n-form-item label="开户行" path="bank_name">
          <n-input v-model:value="accountForm.bank_name" placeholder="请输入开户行" />
        </n-form-item>
        <n-form-item label="账号" path="account_number">
          <n-input v-model:value="accountForm.account_number" placeholder="请输入账号" />
        </n-form-item>
        <n-form-item label="备注" path="note">
          <n-input v-model:value="accountForm.note" type="textarea" placeholder="备注信息" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="closeAccountModal">取消</n-button>
          <n-button type="primary" :loading="accountSubmitting" @click="submitAccount">保存</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { computed, h, nextTick, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { DataTableColumns, FormInst, FormRules } from 'naive-ui'
import { NButton, NPopconfirm, NSpace, useMessage } from 'naive-ui'
import {
  basicSettingsApi,
  type Supplier,
  type Customer,
  type TerminalCustomer,
  type MeasureUnit,
  type Warehouse,
  type FinanceAccount,
  type SupplierPayload,
  type CustomerPayload,
  type TerminalCustomerPayload,
  type TerminalCustomerUpdatePayload,
  type MeasureUnitPayload,
  type WarehousePayload,
  type FinanceAccountPayload,
} from '../services/basicSettings'

type TabKey = 'suppliers' | 'customers' | 'terminal-customers' | 'units' | 'warehouses' | 'accounts'

const route = useRoute()
const router = useRouter()
const tabRouteMap: Record<TabKey, string> = {
  suppliers: 'basic-settings-suppliers',
  customers: 'basic-settings-customers',
  'terminal-customers': 'basic-settings-terminal-customers',
  units: 'basic-settings-units',
  warehouses: 'basic-settings-warehouses',
  accounts: 'basic-settings-accounts',
}
const routeTabMap: Record<string, TabKey> = Object.entries(tabRouteMap).reduce(
  (acc, [tab, name]) => {
    acc[name] = tab as TabKey
    return acc
  },
  {} as Record<string, TabKey>,
)

const activeTab = ref<TabKey>('suppliers')
const message = useMessage()

const initialized = reactive<Record<TabKey, boolean>>({
  suppliers: false,
  customers: false,
  'terminal-customers': false,
  units: false,
  warehouses: false,
  accounts: false,
})

const suppliers = ref<Supplier[]>([])
const supplierLoading = ref(false)
const supplierSubmitting = ref(false)
const showSupplierModal = ref(false)
const supplierEditingId = ref<string | null>(null)
const supplierFormRef = ref<FormInst | null>(null)
const supplierForm = reactive<SupplierPayload>({
  name: '',
  code: '',
  contact_name: '',
  contact_phone: '',
  email: '',
  address: '',
  note: '',
})
const supplierRules: FormRules = {
  name: [{ required: true, message: '请输入供应商名称', trigger: 'blur' }],
}

const customers = ref<Customer[]>([])
const customerLoading = ref(false)
const customerSubmitting = ref(false)
const showCustomerModal = ref(false)
const customerEditingId = ref<string | null>(null)
const customerFormRef = ref<FormInst | null>(null)
const customerForm = reactive<CustomerPayload>({
  name: '',
  code: '',
  contact_name: '',
  contact_phone: '',
  email: '',
  address: '',
  note: '',
})
const customerRules: FormRules = {
  name: [{ required: true, message: '请输入客户名称', trigger: 'blur' }],
}

const customerSelectOptions = computed(() =>
  customers.value.map((customer) => ({
    label: customer.code ? `${customer.name} (${customer.code})` : customer.name,
    value: customer.customer_id,
  })),
)

const customerNameMap = computed(() => {
  const map = new Map<string, string>()
  customers.value.forEach((customer) => {
    map.set(customer.customer_id, customer.name)
  })
  return map
})

type TerminalCustomerFormState = {
  customer_id: string | null
  name: string
  contact_name: string
  contact_phone: string
  address: string
  note: string
}

const terminalCustomers = ref<TerminalCustomer[]>([])
const terminalCustomerLoading = ref(false)
const terminalCustomerSubmitting = ref(false)
const showTerminalCustomerModal = ref(false)
const terminalCustomerEditingId = ref<string | null>(null)
const terminalCustomerFormRef = ref<FormInst | null>(null)
const terminalCustomerForm = reactive<TerminalCustomerFormState>({
  customer_id: null,
  name: '',
  contact_name: '',
  contact_phone: '',
  address: '',
  note: '',
})
const terminalCustomerFilterCustomerId = ref<string | null>(null)
const terminalCustomerRules: FormRules = {
  customer_id: [{ required: true, message: '请选择所属客户', trigger: ['change', 'blur'] }],
  name: [{ required: true, message: '请输入终端客户名称', trigger: 'blur' }],
}

const units = ref<MeasureUnit[]>([])
const unitLoading = ref(false)
const unitSubmitting = ref(false)
const showUnitModal = ref(false)
const unitEditingId = ref<string | null>(null)
const unitFormRef = ref<FormInst | null>(null)
const unitForm = reactive<MeasureUnitPayload>({
  name: '',
  symbol: '',
  description: '',
})
const unitRules: FormRules = {
  name: [{ required: true, message: '请输入单位名称', trigger: 'blur' }],
  symbol: [{ required: true, message: '请输入单位符号', trigger: 'blur' }],
}

const warehouses = ref<Warehouse[]>([])
const warehouseLoading = ref(false)
const warehouseSubmitting = ref(false)
const showWarehouseModal = ref(false)
const warehouseEditingId = ref<string | null>(null)
const warehouseFormRef = ref<FormInst | null>(null)
const warehouseForm = reactive<WarehousePayload>({
  name: '',
  code: '',
  manager: '',
  phone: '',
  address: '',
  note: '',
})
const warehouseRules: FormRules = {
  name: [{ required: true, message: '请输入仓库名称', trigger: 'blur' }],
}

const accounts = ref<FinanceAccount[]>([])
const accountLoading = ref(false)
const accountSubmitting = ref(false)
const showAccountModal = ref(false)
const accountEditingId = ref<string | null>(null)
const accountFormRef = ref<FormInst | null>(null)
const accountForm = reactive<FinanceAccountPayload>({
  name: '',
  code: '',
  bank_name: '',
  account_number: '',
  note: '',
})
const accountRules: FormRules = {
  name: [{ required: true, message: '请输入账户名称', trigger: 'blur' }],
}


const customerColumns = computed<DataTableColumns<Customer>>(() => [
  { title: '名称', key: 'name' },
  { title: '编码', key: 'code', render: (row) => row.code ?? '暂无' },
  { title: '联系人', key: 'contact_name', render: (row) => row.contact_name ?? '暂无' },
  { title: '联系电话', key: 'contact_phone', render: (row) => row.contact_phone ?? '暂无' },
  { title: '邮箱', key: 'email', render: (row) => row.email ?? '暂无' },
  { title: '更新时间', key: 'updated_at', render: (row) => formatDate(row.updated_at) },
  {
    title: '操作',
    key: 'actions',
    render(row) {
      return h(
        NSpace,
        { size: 'small' },
        {
          default: () => [
            h(
              NButton,
              {
                size: 'small',
                tertiary: true,
                onClick: () => openCustomerModal(row),
              },
              { default: () => '编辑' },
            ),
            h(
              NPopconfirm,
              {
                onPositiveClick: () => handleDeleteCustomer(row.customer_id),
              },
              {
                default: () => '确定删除该客户吗？',
                trigger: () =>
                  h(
                    NButton,
                    {
                      size: 'small',
                      type: 'error',
                      tertiary: true,
                    },
                    { default: () => '删除' },
                  ),
              },
            ),
          ],
        },
      )
    },
  },
])

const terminalCustomerColumns = computed<DataTableColumns<TerminalCustomer>>(() => [
  { title: '终端客户', key: 'name' },
  {
    title: '所属客户',
    key: 'customer_id',
    render: (row) => customerNameMap.value.get(row.customer_id) ?? '未匹配',
  },
  { title: '联系人', key: 'contact_name', render: (row) => row.contact_name ?? '暂无' },
  { title: '联系电话', key: 'contact_phone', render: (row) => row.contact_phone ?? '暂无' },
  { title: '地址', key: 'address', render: (row) => row.address ?? '暂无' },
  { title: '更新时间', key: 'updated_at', render: (row) => formatDate(row.updated_at) },
  {
    title: '操作',
    key: 'actions',
    render(row) {
      return h(
        NSpace,
        { size: 'small' },
        {
          default: () => [
            h(
              NButton,
              {
                size: 'small',
                tertiary: true,
                onClick: () => openTerminalCustomerModal(row),
              },
              { default: () => '编辑' },
            ),
            h(
              NPopconfirm,
              {
                onPositiveClick: () => handleDeleteTerminalCustomer(row.terminal_customer_id),
              },
              {
                default: () => '确定删除该终端客户吗？',
                trigger: () =>
                  h(
                    NButton,
                    {
                      size: 'small',
                      type: 'error',
                      tertiary: true,
                    },
                    { default: () => '删除' },
                  ),
              },
            ),
          ],
        },
      )
    },
  },
])

const unitColumns = computed<DataTableColumns<MeasureUnit>>(() => [
  { title: '名称', key: 'name' },
  { title: '符号', key: 'symbol' },
  { title: '描述', key: 'description', render: (row) => row.description ?? '暂无' },
  { title: '更新时间', key: 'updated_at', render: (row) => formatDate(row.updated_at) },
  {
    title: '操作',
    key: 'actions',
    render(row) {
      return h(
        NSpace,
        { size: 'small' },
        {
          default: () => [
            h(
              NButton,
              {
                size: 'small',
                tertiary: true,
                onClick: () => openUnitModal(row),
              },
              { default: () => '编辑' },
            ),
            h(
              NPopconfirm,
              {
                onPositiveClick: () => handleDeleteUnit(row.unit_id),
              },
              {
                default: () => '确定删除该单位吗？',
                trigger: () =>
                  h(
                    NButton,
                    {
                      size: 'small',
                      type: 'error',
                      tertiary: true,
                    },
                    { default: () => '删除' },
                  ),
              },
            ),
          ],
        },
      )
    },
  },
])

const warehouseColumns = computed<DataTableColumns<Warehouse>>(() => [
  { title: '名称', key: 'name' },
  { title: '编码', key: 'code', render: (row) => row.code ?? '暂无' },
  { title: '负责人', key: 'manager', render: (row) => row.manager ?? '暂无' },
  { title: '联系电话', key: 'phone', render: (row) => row.phone ?? '暂无' },
  { title: '地址', key: 'address', render: (row) => row.address ?? '暂无' },
  { title: '更新时间', key: 'updated_at', render: (row) => formatDate(row.updated_at) },
  {
    title: '操作',
    key: 'actions',
    render(row) {
      return h(
        NSpace,
        { size: 'small' },
        {
          default: () => [
            h(
              NButton,
              {
                size: 'small',
                tertiary: true,
                onClick: () => openWarehouseModal(row),
              },
              { default: () => '编辑' },
            ),
            h(
              NPopconfirm,
              {
                onPositiveClick: () => handleDeleteWarehouse(row.warehouse_id),
              },
              {
                default: () => '确定删除该仓库吗？',
                trigger: () =>
                  h(
                    NButton,
                    {
                      size: 'small',
                      type: 'error',
                      tertiary: true,
                    },
                    { default: () => '删除' },
                  ),
              },
            ),
          ],
        },
      )
    },
  },
])

const accountColumns = computed<DataTableColumns<FinanceAccount>>(() => [
  { title: '名称', key: 'name' },
  { title: '编码', key: 'code', render: (row) => row.code ?? '暂无' },
  { title: '开户行', key: 'bank_name', render: (row) => row.bank_name ?? '暂无' },
  { title: '账号', key: 'account_number', render: (row) => row.account_number ?? '暂无' },
  { title: '更新时间', key: 'updated_at', render: (row) => formatDate(row.updated_at) },
  {
    title: '操作',
    key: 'actions',
    render(row) {
      return h(
        NSpace,
        { size: 'small' },
        {
          default: () => [
            h(
              NButton,
              {
                size: 'small',
                tertiary: true,
                onClick: () => openAccountModal(row),
              },
              { default: () => '编辑' },
            ),
            h(
              NPopconfirm,
              {
                onPositiveClick: () => handleDeleteAccount(row.account_id),
              },
              {
                default: () => '确定删除该账户吗？',
                trigger: () =>
                  h(
                    NButton,
                    {
                      size: 'small',
                      type: 'error',
                      tertiary: true,
                    },
                    { default: () => '删除' },
                  ),
              },
            ),
          ],
        },
      )
    },
  },
])

function rowKey(row: Record<string, unknown>) {
  return (
    (row.supplier_id as string | undefined) ||
    (row.customer_id as string | undefined) ||
    (row.unit_id as string | undefined) ||
    (row.warehouse_id as string | undefined) ||
    (row.account_id as string | undefined) ||
    (row.id as string | undefined) ||
    JSON.stringify(row)
  )
}

function formatDate(value?: string | null) {
  if (!value) return '--'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString('zh-CN')
}

function toNullable(value: string | null | undefined) {
  const trimmed = value?.trim()
  return trimmed ? trimmed : null
}

function resetSupplierForm() {
  Object.assign(supplierForm, {
    name: '',
    code: '',
    contact_name: '',
    contact_phone: '',
    email: '',
    address: '',
    note: '',
  })
}

function resetCustomerForm() {
  Object.assign(customerForm, {
    name: '',
    code: '',
    contact_name: '',
    contact_phone: '',
    email: '',
    address: '',
    note: '',
  })
}

function resetTerminalCustomerForm() {
  Object.assign(terminalCustomerForm, {
    customer_id: null,
    name: '',
    contact_name: '',
    contact_phone: '',
    address: '',
    note: '',
  })
}

function resetUnitForm() {
  Object.assign(unitForm, {
    name: '',
    symbol: '',
    description: '',
  })
}

function resetWarehouseForm() {
  Object.assign(warehouseForm, {
    name: '',
    code: '',
    manager: '',
    phone: '',
    address: '',
    note: '',
  })
}

function resetAccountForm() {
  Object.assign(accountForm, {
    name: '',
    code: '',
    bank_name: '',
    account_number: '',
    note: '',
  })
}

async function loadSuppliers() {
  supplierLoading.value = true
  try {
    suppliers.value = await basicSettingsApi.listSuppliers()
    initialized.suppliers = true
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载供应商失败')
  } finally {
    supplierLoading.value = false
  }
}

async function loadCustomers() {
  customerLoading.value = true
  try {
    customers.value = await basicSettingsApi.listCustomers()
    initialized.customers = true
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载客户失败')
  } finally {
    customerLoading.value = false
  }
}

async function loadTerminalCustomers() {
  await ensureCustomersLoaded()
  terminalCustomerLoading.value = true
  try {
    const params = terminalCustomerFilterCustomerId.value
      ? { customerId: terminalCustomerFilterCustomerId.value }
      : undefined
    terminalCustomers.value = await basicSettingsApi.listTerminalCustomers(params)
    initialized['terminal-customers'] = true
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载终端客户失败')
  } finally {
    terminalCustomerLoading.value = false
  }
}

async function loadUnits() {
  unitLoading.value = true
  try {
    units.value = await basicSettingsApi.listUnits()
    initialized.units = true
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载计量单位失败')
  } finally {
    unitLoading.value = false
  }
}

async function loadWarehouses() {
  warehouseLoading.value = true
  try {
    warehouses.value = await basicSettingsApi.listWarehouses()
    initialized.warehouses = true
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载仓库失败')
  } finally {
    warehouseLoading.value = false
  }
}

async function loadAccounts() {
  accountLoading.value = true
  try {
    accounts.value = await basicSettingsApi.listAccounts()
    initialized.accounts = true
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '加载账户失败')
  } finally {
    accountLoading.value = false
  }
}

function openSupplierModal(row?: Supplier) {
  if (row) {
    supplierEditingId.value = row.supplier_id
    Object.assign(supplierForm, {
      name: row.name,
      code: row.code ?? '',
      contact_name: row.contact_name ?? '',
      contact_phone: row.contact_phone ?? '',
      email: row.email ?? '',
      address: row.address ?? '',
      note: row.note ?? '',
    })
  } else {
    supplierEditingId.value = null
    resetSupplierForm()
  }
  showSupplierModal.value = true
  nextTick(() => supplierFormRef.value?.restoreValidation())
}

function closeSupplierModal() {
  showSupplierModal.value = false
  supplierEditingId.value = null
  resetSupplierForm()
  nextTick(() => supplierFormRef.value?.restoreValidation())
}

function openCustomerModal(row?: Customer) {
  if (row) {
    customerEditingId.value = row.customer_id
    Object.assign(customerForm, {
      name: row.name,
      code: row.code ?? '',
      contact_name: row.contact_name ?? '',
      contact_phone: row.contact_phone ?? '',
      email: row.email ?? '',
      address: row.address ?? '',
      note: row.note ?? '',
    })
  } else {
    customerEditingId.value = null
    resetCustomerForm()
  }
  showCustomerModal.value = true
  nextTick(() => customerFormRef.value?.restoreValidation())
}

function closeCustomerModal() {
  showCustomerModal.value = false
  customerEditingId.value = null
  resetCustomerForm()
  nextTick(() => customerFormRef.value?.restoreValidation())
}

async function openTerminalCustomerModal(row?: TerminalCustomer) {
  await ensureCustomersLoaded()
  if (row) {
    terminalCustomerEditingId.value = row.terminal_customer_id
    Object.assign(terminalCustomerForm, {
      customer_id: row.customer_id,
      name: row.name,
      contact_name: row.contact_name ?? '',
      contact_phone: row.contact_phone ?? '',
      address: row.address ?? '',
      note: row.note ?? '',
    })
  } else {
    terminalCustomerEditingId.value = null
    resetTerminalCustomerForm()
    if (terminalCustomerFilterCustomerId.value) {
      terminalCustomerForm.customer_id = terminalCustomerFilterCustomerId.value
    }
  }
  showTerminalCustomerModal.value = true
  nextTick(() => terminalCustomerFormRef.value?.restoreValidation())
}

function closeTerminalCustomerModal() {
  showTerminalCustomerModal.value = false
  terminalCustomerEditingId.value = null
  resetTerminalCustomerForm()
  nextTick(() => terminalCustomerFormRef.value?.restoreValidation())
}

function openUnitModal(row?: MeasureUnit) {
  if (row) {
    unitEditingId.value = row.unit_id
    Object.assign(unitForm, {
      name: row.name,
      symbol: row.symbol,
      description: row.description ?? '',
    })
  } else {
    unitEditingId.value = null
    resetUnitForm()
  }
  showUnitModal.value = true
  nextTick(() => unitFormRef.value?.restoreValidation())
}

function closeUnitModal() {
  showUnitModal.value = false
  unitEditingId.value = null
  resetUnitForm()
  nextTick(() => unitFormRef.value?.restoreValidation())
}

function openWarehouseModal(row?: Warehouse) {
  if (row) {
    warehouseEditingId.value = row.warehouse_id
    Object.assign(warehouseForm, {
      name: row.name,
      code: row.code ?? '',
      manager: row.manager ?? '',
      phone: row.phone ?? '',
      address: row.address ?? '',
      note: row.note ?? '',
    })
  } else {
    warehouseEditingId.value = null
    resetWarehouseForm()
  }
  showWarehouseModal.value = true
  nextTick(() => warehouseFormRef.value?.restoreValidation())
}

function closeWarehouseModal() {
  showWarehouseModal.value = false
  warehouseEditingId.value = null
  resetWarehouseForm()
  nextTick(() => warehouseFormRef.value?.restoreValidation())
}

function openAccountModal(row?: FinanceAccount) {
  if (row) {
    accountEditingId.value = row.account_id
    Object.assign(accountForm, {
      name: row.name,
      code: row.code ?? '',
      bank_name: row.bank_name ?? '',
      account_number: row.account_number ?? '',
      note: row.note ?? '',
    })
  } else {
    accountEditingId.value = null
    resetAccountForm()
  }
  showAccountModal.value = true
  nextTick(() => accountFormRef.value?.restoreValidation())
}

function closeAccountModal() {
  showAccountModal.value = false
  accountEditingId.value = null
  resetAccountForm()
  nextTick(() => accountFormRef.value?.restoreValidation())
}

async function submitSupplier() {
  await supplierFormRef.value?.validate()
  supplierSubmitting.value = true
  const payload: SupplierPayload = {
    name: supplierForm.name.trim(),
    code: toNullable(supplierForm.code),
    contact_name: toNullable(supplierForm.contact_name),
    contact_phone: toNullable(supplierForm.contact_phone),
    email: toNullable(supplierForm.email),
    address: toNullable(supplierForm.address),
    note: toNullable(supplierForm.note),
  }
  try {
    if (supplierEditingId.value) {
      await basicSettingsApi.updateSupplier(supplierEditingId.value, payload)
      message.success('更新供应商成功')
    } else {
      await basicSettingsApi.createSupplier(payload)
      message.success('新增供应商成功')
    }
    closeSupplierModal()
    await loadSuppliers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '保存供应商失败')
  } finally {
    supplierSubmitting.value = false
  }
}

async function submitCustomer() {
  await customerFormRef.value?.validate()
  customerSubmitting.value = true
  const payload: CustomerPayload = {
    name: customerForm.name.trim(),
    code: toNullable(customerForm.code),
    contact_name: toNullable(customerForm.contact_name),
    contact_phone: toNullable(customerForm.contact_phone),
    email: toNullable(customerForm.email),
    address: toNullable(customerForm.address),
    note: toNullable(customerForm.note),
  }
  try {
    if (customerEditingId.value) {
      await basicSettingsApi.updateCustomer(customerEditingId.value, payload)
      message.success('更新客户成功')
    } else {
      await basicSettingsApi.createCustomer(payload)
      message.success('新增客户成功')
    }
    closeCustomerModal()
    await loadCustomers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '保存客户失败')
  } finally {
    customerSubmitting.value = false
  }
}

async function submitTerminalCustomer() {
  await terminalCustomerFormRef.value?.validate()
  if (!terminalCustomerForm.customer_id) {
    message.warning('请选择所属客户')
    return
  }
  terminalCustomerSubmitting.value = true
  const customerId = terminalCustomerForm.customer_id
  const payload: TerminalCustomerPayload = {
    customer_id: customerId,
    name: terminalCustomerForm.name.trim(),
    contact_name: toNullable(terminalCustomerForm.contact_name),
    contact_phone: toNullable(terminalCustomerForm.contact_phone),
    address: toNullable(terminalCustomerForm.address),
    note: toNullable(terminalCustomerForm.note),
  }
  try {
    if (terminalCustomerEditingId.value) {
      const updatePayload: TerminalCustomerUpdatePayload = {
        ...payload,
      }
      await basicSettingsApi.updateTerminalCustomer(terminalCustomerEditingId.value, updatePayload)
      message.success('更新终端客户成功')
    } else {
      await basicSettingsApi.createTerminalCustomer(payload)
      message.success('新增终端客户成功')
    }
    closeTerminalCustomerModal()
    await loadTerminalCustomers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '保存终端客户失败')
  } finally {
    terminalCustomerSubmitting.value = false
  }
}

async function submitUnit() {
  await unitFormRef.value?.validate()
  unitSubmitting.value = true
  const payload: MeasureUnitPayload = {
    name: unitForm.name.trim(),
    symbol: unitForm.symbol.trim(),
    description: toNullable(unitForm.description),
  }
  try {
    if (unitEditingId.value) {
      await basicSettingsApi.updateUnit(unitEditingId.value, payload)
      message.success('更新单位成功')
    } else {
      await basicSettingsApi.createUnit(payload)
      message.success('新增单位成功')
    }
    closeUnitModal()
    await loadUnits()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '保存单位失败')
  } finally {
    unitSubmitting.value = false
  }
}

async function submitWarehouse() {
  await warehouseFormRef.value?.validate()
  warehouseSubmitting.value = true
  const payload: WarehousePayload = {
    name: warehouseForm.name.trim(),
    code: toNullable(warehouseForm.code),
    manager: toNullable(warehouseForm.manager),
    phone: toNullable(warehouseForm.phone),
    address: toNullable(warehouseForm.address),
    note: toNullable(warehouseForm.note),
  }
  try {
    if (warehouseEditingId.value) {
      await basicSettingsApi.updateWarehouse(warehouseEditingId.value, payload)
      message.success('更新仓库成功')
    } else {
      await basicSettingsApi.createWarehouse(payload)
      message.success('新增仓库成功')
    }
    closeWarehouseModal()
    await loadWarehouses()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '保存仓库失败')
  } finally {
    warehouseSubmitting.value = false
  }
}

async function submitAccount() {
  await accountFormRef.value?.validate()
  accountSubmitting.value = true
  const payload: FinanceAccountPayload = {
    name: accountForm.name.trim(),
    code: toNullable(accountForm.code),
    bank_name: toNullable(accountForm.bank_name),
    account_number: toNullable(accountForm.account_number),
    note: toNullable(accountForm.note),
  }
  try {
    if (accountEditingId.value) {
      await basicSettingsApi.updateAccount(accountEditingId.value, payload)
      message.success('更新账户成功')
    } else {
      await basicSettingsApi.createAccount(payload)
      message.success('新增账户成功')
    }
    closeAccountModal()
    await loadAccounts()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '保存账户失败')
  } finally {
    accountSubmitting.value = false
  }
}

async function handleDeleteSupplier(id: string) {
  try {
    await basicSettingsApi.deleteSupplier(id)
    message.success('删除供应商成功')
    await loadSuppliers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '删除供应商失败')
  }
}

async function handleDeleteCustomer(id: string) {
  try {
    await basicSettingsApi.deleteCustomer(id)
    message.success('删除客户成功')
    await loadCustomers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '删除客户失败')
  }
}

async function handleDeleteTerminalCustomer(id: string) {
  try {
    await basicSettingsApi.deleteTerminalCustomer(id)
    message.success('删除终端客户成功')
    await loadTerminalCustomers()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '删除终端客户失败')
  }
}

async function handleDeleteUnit(id: string) {
  try {
    await basicSettingsApi.deleteUnit(id)
    message.success('删除单位成功')
    await loadUnits()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '删除单位失败')
  }
}

async function handleDeleteWarehouse(id: string) {
  try {
    await basicSettingsApi.deleteWarehouse(id)
    message.success('删除仓库成功')
    await loadWarehouses()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '删除仓库失败')
  }
}

async function handleDeleteAccount(id: string) {
  try {
    await basicSettingsApi.deleteAccount(id)
    message.success('删除账户成功')
    await loadAccounts()
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '删除账户失败')
  }
}

function handleTerminalCustomerFilterChange() {
  loadTerminalCustomers().catch(() => null)
}

async function ensureCustomersLoaded() {
  if (!initialized.customers && !customerLoading.value) {
    await loadCustomers()
  } else if (!customers.value.length && !customerLoading.value) {
    await loadCustomers()
  }
}

const tabLoaders: Record<TabKey, () => Promise<void>> = {
  suppliers: loadSuppliers,
  customers: loadCustomers,
  'terminal-customers': async () => {
    await ensureCustomersLoaded()
    await loadTerminalCustomers()
  },
  units: loadUnits,
  warehouses: loadWarehouses,
  accounts: loadAccounts,
}

async function ensureLoaded(tab: TabKey) {
  if (initialized[tab]) return
  const loader = tabLoaders[tab]
  if (loader) {
    await loader()
  }
}

watch(
  () => route.name,
  (name) => {
    if (!name) return
    const tab = routeTabMap[name as string]
    if (tab && tab !== activeTab.value) {
      activeTab.value = tab
    }
  },
  { immediate: true },
)

watch(activeTab, (tab) => {
  const targetRouteName = tabRouteMap[tab]
  if (targetRouteName && route.name !== targetRouteName) {
    router.replace({ name: targetRouteName }).catch(() => undefined)
  }
  void ensureLoaded(tab)
})

onMounted(() => {
  void ensureLoaded(activeTab.value)
})
</script>

<style scoped>
.page {
  padding: 24px;
}

.section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.section__toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.supplier-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.supplier-section__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.supplier-section__header h2 {
  margin: 0;
  font-size: 20px;
  color: #0f172a;
}

.supplier-section__header p {
  margin: 4px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.supplier-section__actions {
  display: flex;
  gap: 12px;
}

.supplier-table-card {
  background: #fff;
  border-radius: 16px;
  border: 1px solid #e5e7eb;
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
  overflow: hidden;
}

.supplier-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.supplier-table th {
  text-align: left;
  padding: 14px 20px;
  background: #f9fafb;
  color: #64748b;
  font-weight: 600;
}

.supplier-table td {
  padding: 16px 20px;
  border-top: 1px solid #f1f5f9;
  vertical-align: middle;
}

.supplier-name {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.supplier-name span {
  font-size: 12px;
  color: #94a3b8;
}

.supplier-contact {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.supplier-contact__email {
  font-size: 12px;
  color: #6366f1;
}

.supplier-actions {
  white-space: nowrap;
  text-align: center;
}

.supplier-empty {
  text-align: center;
  padding: 40px 20px;
  color: #94a3b8;
}

.supplier-table__loading {
  display: flex;
  justify-content: center;
  padding: 16px 0;
}
</style>
