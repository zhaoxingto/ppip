<template>
  <div class="page orders-page">
    <header class="card-toolbar orders-header">
      <div class="orders-header__title">
        <h1>销售订单中心</h1>
        <div class="subtitle">
          <span class="dot"></span>
          统一查看各渠道订单、付款状态与工单进度
        </div>
      </div>
      <div class="orders-header__actions">
        <n-button quaternary circle @click="fetchOrders" :loading="ordersLoading">
          <template #icon>
            <div class="i-carbon-renew"></div>
          </template>
        </n-button>
        <n-button type="primary" data-variant="add" @click="openCreateModal">
          <template #icon>
            <div class="i-carbon-add"></div>
          </template>
          新建订单（接单）
        </n-button>
      </div>
    </header>

    <section class="table-card">
      <div class="orders-filter-card">
        <div class="orders-filter-bar">
          <n-input v-model:value="filters.keyword" placeholder="订单号 / 客户" clearable>
            <template #prefix>
              <div class="i-carbon-search"></div>
            </template>
          </n-input>
          <n-select
            v-model:value="filters.status"
            :options="statusOptions"
            clearable
            placeholder="订单状态"
          />
          <n-select
            v-model:value="filters.paymentStatus"
            :options="paymentStatusOptions"
            clearable
            placeholder="付款状态"
          />
          <n-date-picker
            v-model:value="filters.dateRange"
            type="daterange"
            value-format="timestamp"
            clearable
            placeholder="下单日期"
            class="filter-date-picker"
          />
          <div class="orders-filter-bar__actions">
            <n-button quaternary @click="resetFilters">重置</n-button>
          </div>
        </div>
      </div>

      <n-data-table
        :columns="orderColumns"
        :data="filteredOrders"
        :loading="ordersLoading"
        :row-key="orderRowKey"
        :bordered="false"
        class="orders-table"
        size="large"
      />
    </section>

      <CreateOrderModal
        :show="showCreateOrderModal"
        :products="modalProducts"
        :customers="customers"
        @close="showCreateOrderModal = false"
        @create="handleCreateFromModal"
      />
    </div>
</template>

<script setup lang="ts">
import { computed, h, onMounted, reactive, ref } from 'vue'
import type { DataTableColumns } from 'naive-ui'
import { NButton, NTag, useDialog, useMessage } from 'naive-ui'
import CreateOrderModal from '../components/CreateOrderModal.vue'
import { basicSettingsApi, type Customer, type ProductSetting } from '../services/basicSettings'
import type { Product } from '../types/miniErp'
import { ordersApi, type OrderResponse } from '../services/orders'

const message = useMessage()
const dialog = useDialog()

const orders = ref<OrderResponse[]>([])
const ordersLoading = ref(false)
const showCreateOrderModal = ref(false)
const customers = ref<Customer[]>([])
const customerLoading = ref(false)
const modalProducts = ref<Product[]>([])

const filters = reactive({
  keyword: '',
  status: null as string | null,
  paymentStatus: null as 'paid' | 'unpaid' | null,
  dateRange: null as [number, number] | null,
})

const statusOptions = [
  { label: '待排产', value: 'pending' },
  { label: '生产中', value: 'processing' },
  { label: '已完成', value: 'finished' },
  { label: '已交付', value: 'fulfilled' },
]

const paymentStatusOptions = [
  { label: '已结清', value: 'paid' },
  { label: '待收款', value: 'unpaid' },
]

const orderStatusLabel: Record<string, string> = {
  pending: '待排产',
  processing: '生产中',
  finished: '已完成',
  fulfilled: '已交付',
}

const orderStatusTagType: Record<string, 'info' | 'warning' | 'success'> = {
  pending: 'info',
  processing: 'warning',
  finished: 'success',
  fulfilled: 'success',
}

function formatCurrency(value: number) {
  return `¥${Number(value || 0).toLocaleString('zh-CN', { minimumFractionDigits: 0 })}`
}

function formatDate(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleDateString('zh-CN')
}

const filteredOrders = computed(() => {
  const keyword = filters.keyword.trim().toLowerCase()
  const [start, end] = filters.dateRange ?? []
  return orders.value.filter((order) => {
    if (keyword) {
      const target = `${order.order_number} ${order.customer_name ?? ''}`.toLowerCase()
      if (!target.includes(keyword)) return false
    }
    if (filters.status && order.order_status !== filters.status) return false
    if (filters.paymentStatus && order.payment_status !== filters.paymentStatus) return false
    if (start || end) {
      const ts = new Date(order.order_date).getTime()
      if (start && ts < start) return false
      if (end && ts > end) return false
    }
    return true
  })
})

const orderColumns = computed<DataTableColumns<OrderResponse>>(() => [
  {
    title: '订单号',
    key: 'order_number',
    minWidth: 200,
    render: (row) =>
      h('div', { class: 'order-id-cell' }, [
        h('div', { class: 'order-id-cell__id' }, row.order_number),
        h('div', { class: 'order-id-cell__date' }, formatDate(row.order_date)),
      ]),
  },
  {
    title: '客户',
    key: 'customer_name',
    minWidth: 160,
    render: (row) => row.customer_name ?? '—',
  },
  {
    title: '总金额',
    key: 'total_amount',
    width: 120,
    align: 'right',
    render: (row) => formatCurrency(row.total_amount),
  },
  {
    title: '付款状态',
    key: 'payment_status',
    width: 160,
    render: (row) => {
      const due = Math.max(row.total_amount - row.paid_amount, 0)
      const isPaid = due <= 0
      const label = isPaid ? '已结清' : `待收 ${formatCurrency(due)}`
      return h(NTag, { type: isPaid ? 'success' : 'warning', size: 'small' }, { default: () => label })
    },
  },
  {
    title: '订单状态',
    key: 'order_status',
    width: 140,
    render: (row) =>
      h(
        NTag,
        {
          type: orderStatusTagType[row.order_status] ?? 'info',
          size: 'small',
        },
        { default: () => orderStatusLabel[row.order_status] ?? row.order_status },
      ),
  },
  {
    title: '工单号',
    key: 'work_order',
    width: 140,
    render: (row) => row.work_order || '—',
  },
  {
    title: '操作',
    key: 'actions',
    width: 160,
    render: (row) =>
      h('div', { class: 'orders-actions' }, [
        h(
          NButton,
          {
            text: true,
            size: 'small',
            onClick: () => handlePrintOrder(row),
          },
          { default: () => '打印' },
        ),
        h(
          NButton,
          {
            text: true,
            type: 'error',
            size: 'small',
            onClick: () => handleDeleteOrder(row),
          },
          { default: () => '删除' },
        ),
      ]),
  },
])

function orderRowKey(row: OrderResponse) {
  return row.order_id
}

async function fetchOrders() {
  ordersLoading.value = true
  try {
    orders.value = await ordersApi.listOrders()
  } catch {
    message.error('加载订单失败，请稍后重试')
  } finally {
    ordersLoading.value = false
  }
}

async function loadCustomers(force = false) {
  if (customerLoading.value) return
  if (!force && customers.value.length) return
  customerLoading.value = true
  try {
    customers.value = await basicSettingsApi.listCustomers()
  } catch (error) {
    const err = error as { response?: { data?: { detail?: { message?: string | { zh?: string } } } } }
    const detail = err.response?.data?.detail?.message
    if (typeof detail === 'object' && detail !== null) {
      message.error(detail.zh ?? '加载客户列表失败')
    } else if (typeof detail === 'string') {
      message.error(detail)
    } else {
      message.error('加载客户列表失败')
    }
  } finally {
    customerLoading.value = false
  }
}

async function loadProducts() {
  try {
    const list = await basicSettingsApi.listProducts()
    modalProducts.value = list.map((product: ProductSetting) => ({
      id: product.product_id,
      name: product.name,
      spec: product.spec || product.size || '',
      unit: '套',
      stock: Number(product.quantity ?? 0),
      price: Number(product.price ?? 0),
    }))
  } catch {
    message.error('加载商品列表失败')
  }
}

function resetFilters() {
  filters.keyword = ''
  filters.status = null
  filters.paymentStatus = null
  filters.dateRange = null
}

function openCreateModal() {
  showCreateOrderModal.value = true
  if (!customers.value.length) {
    loadCustomers().catch(() => null)
  }
  if (!modalProducts.value.length) {
    loadProducts().catch(() => null)
  }
}

function handleCreateFromModal(order: OrderResponse) {
  orders.value = [order, ...orders.value]
  showCreateOrderModal.value = false
}

function handleDeleteOrder(order: OrderResponse) {
  dialog.warning({
    title: '删除订单',
    content: `确认删除订单 ${order.order_number} 吗？`,
    positiveText: '删除',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await ordersApi.deleteOrder(order.order_id)
        orders.value = orders.value.filter((item) => item.order_id !== order.order_id)
        message.success('订单已删除')
      } catch {
        message.error('删除失败，请稍后重试')
      }
    },
  })
}

function handlePrintOrder(order: OrderResponse) {
  const printWindow = window.open('', '_blank')
  if (!printWindow) {
    message.error('浏览器已阻止打印窗口')
    return
  }
  const rows = order.items
    .map(
      (item, index) => `
        <tr>
          <td style="border:1px solid #ccc;padding:8px;text-align:center;">${index + 1}</td>
          <td style="border:1px solid #ccc;padding:8px;">${item.product_name}</td>
          <td style="border:1px solid #ccc;padding:8px;">${item.color ?? ''}</td>
          <td style="border:1px solid #ccc;padding:8px;">${item.size ?? ''}</td>
          <td style="border:1px solid #ccc;padding:8px;text-align:center;">${item.quantity ?? ''}</td>
          <td style="border:1px solid #ccc;padding:8px;text-align:right;">${formatCurrency(Number(item.price ?? 0))}</td>
        </tr>
      `,
    )
    .join('')
  const html = `
    <html>
      <head>
        <meta charset="utf-8" />
        <title>${order.order_number}</title>
      </head>
      <body>
        <h2>销售订单：${order.order_number}</h2>
        <p>客户：${order.customer_name ?? '—'} ｜ 下单日期：${formatDate(order.order_date)}</p>
        <p>总金额：${formatCurrency(order.total_amount)} ｜ 已付：${formatCurrency(order.paid_amount)}</p>
        <table style="border-collapse:collapse;width:100%;margin-top:16px;">
          <thead>
            <tr>
              <th style="border:1px solid #ccc;padding:8px;">#</th>
              <th style="border:1px solid #ccc;padding:8px;">商品</th>
              <th style="border:1px solid #ccc;padding:8px;">颜色</th>
              <th style="border:1px solid #ccc;padding:8px;">尺寸</th>
              <th style="border:1px solid #ccc;padding:8px;">数量</th>
              <th style="border:1px solid #ccc;padding:8px;">单价</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
        <script>
          window.onload = function() {
            window.print();
          };
        <\/script>
      </body>
    </html>
  `
  printWindow.document.write(html)
  printWindow.document.close()
}

onMounted(() => {
  fetchOrders().catch(() => null)
  loadCustomers().catch(() => null)
  loadProducts().catch(() => null)
})
</script>

<style scoped>
.orders-header {
  display: flex;
  justify-content: space-between;
  gap: var(--spacing-lg);
  align-items: flex-end;
  padding: var(--spacing-xl) 0;
  border-bottom: 1px solid var(--border-color);
  margin-bottom: var(--spacing-xl);
}

.orders-header__title h1 {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.5px;
}

.orders-header__title .subtitle {
  margin-top: var(--spacing-xs);
  color: var(--text-secondary);
  font-size: var(--font-size-sm);
  display: flex;
  align-items: center;
  gap: 8px;
}

.orders-header__title .dot {
  width: 6px;
  height: 6px;
  background: var(--primary-color);
  border-radius: 50%;
}

.orders-header__actions {
  display: flex;
  gap: var(--spacing-sm);
  align-items: center;
}

.orders-filter-card {
  background: var(--background-light);
  padding: var(--spacing-md);
  border-radius: var(--radius-lg);
  margin-bottom: var(--spacing-lg);
  border: 1px solid var(--border-color);
}

.orders-filter-bar {
  display: grid;
  grid-template-columns: 1fr 180px 180px 280px auto;
  gap: var(--spacing-md);
  align-items: center;
}

.filter-date-picker {
  width: 100%;
}

.orders-table {
  --n-th-font-weight: 600;
  --n-td-padding: 16px;
}

.order-id-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.order-id-cell__id {
  font-weight: 700;
  color: var(--primary-color);
  font-family: 'JetBrains Mono', monospace;
}

.order-id-cell__date {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary);
}

.orders-actions {
  display: flex;
  gap: var(--spacing-sm);
}

@media (max-width: 1200px) {
  .orders-filter-bar {
    grid-template-columns: 1fr 1fr;
  }
  .orders-filter-bar__actions {
    grid-column: span 2;
    justify-content: flex-end;
  }
}

@media (max-width: 768px) {
  .orders-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--spacing-md);
  }
  
  .orders-filter-bar {
    grid-template-columns: 1fr;
  }
  .orders-filter-bar__actions {
    grid-column: span 1;
  }
}
</style>
