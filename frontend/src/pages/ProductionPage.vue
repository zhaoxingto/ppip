<template>
  <div class="production-page">
    <div class="production-wrapper">
      <section class="hero-card">
        <div>
          <h1>生产计划中心</h1>
          <p>将销售订单转化为加工单，掌握物料消耗、进度反馈与入库状态。</p>
        </div>
        <div class="hero-stats">
          <div>
            <span>待处理订单</span>
            <strong>{{ pendingOrdersCount }}</strong>
          </div>
          <div>
            <span>生产中加工单</span>
            <strong>{{ processingOrders.length }}</strong>
          </div>
          <div>
            <span>待确认入库单</span>
            <strong>{{ inventoryReceipts.length }}</strong>
          </div>
        </div>
      </section>

      <SalesOrderPanel
        :orders="filteredSalesOrders"
        :selected-ids="selectedOrderIds"
        :selected-count="selectedOrders.length"
        :search-term="searchTerm"
        @update:searchTerm="(val) => (searchTerm = val)"
        @toggle="toggleSelection"
        @generate="openGenerateModal"
      />

      <ProcessingOrdersPanel :orders="processingOrders" @report="openProgressModal" />

      <InventoryReceiptsPanel :receipts="inventoryReceipts" @view="openReceiptDetail" />
    </div>

    <ProcessingOrderModal
      :show="showGenerateModal"
      :orders="selectedOrders"
      :bom-map="bomData"
      :personnel="availablePersonnel"
      @close="showGenerateModal = false"
      @confirm="handleConfirmProduction"
    />

    <ProgressReportModal
      :show="showProgressModal"
      :order="activeProcessingOrder"
      @close="closeProgressModal"
      @submit="handleProgressSubmit"
    />

    <ReceiptDetailModal
      :show="showReceiptModal"
      :receipt="activeReceipt"
      @close="closeReceiptModal"
    />

    <transition name="slide">
      <div v-if="notification" class="notification" :class="`is-${notification.type}`">
        <span>{{ notification.message }}</span>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import SalesOrderPanel from '../components/production/SalesOrderPanel.vue'
import ProcessingOrdersPanel from '../components/production/ProcessingOrdersPanel.vue'
import InventoryReceiptsPanel from '../components/production/InventoryReceiptsPanel.vue'
import ProcessingOrderModal from '../components/production/ProcessingOrderModal.vue'
import ProgressReportModal from '../components/production/ProgressReportModal.vue'
import ReceiptDetailModal from '../components/production/ReceiptDetailModal.vue'
import { ordersApi } from '../services/orders'
import type {
  InventoryReceipt,
  MaterialRequirement,
  ProcessingOrder,
  SalesOrder,
  BomRequirement,
  Personnel,
} from '../types/production'

type StoredBomMaterial = {
  material?: string
  unit?: string
  required?: number
}

type StoredBomVersion = {
  materials?: StoredBomMaterial[]
}

type StoredBomMap = Record<string, Record<string, StoredBomVersion>>
type StoredDefaultMap = Record<string, string>

const BOM_STORAGE_KEY = 'production_bom_map'
const BOM_DEFAULT_KEY = 'production_bom_default'


const availablePersonnel: Personnel[] = [
  { id: 'P001', name: '王师傅（木工）' },
  { id: 'P002', name: '李焊工' },
  { id: 'P003', name: '张组长（装配）' },
  { id: 'P004', name: '赵经理（调度）' },
]

const salesOrders = ref<SalesOrder[]>([])
const selectedOrderIds = ref<string[]>([])
const processingOrders = ref<ProcessingOrder[]>([])
const inventoryReceipts = ref<InventoryReceipt[]>([])
const searchTerm = ref('')
const bomData = ref<Record<string, BomRequirement[]>>({})
const ordersLoading = ref(false)

const showGenerateModal = ref(false)
const showProgressModal = ref(false)
const showReceiptModal = ref(false)
const activeProcessingOrder = ref<ProcessingOrder | null>(null)
const activeReceipt = ref<InventoryReceipt | null>(null)

const notification = ref<{ type: 'success' | 'error'; message: string } | null>(null)

const pendingOrdersCount = computed(() => salesOrders.value.filter((item) => item.status === 'pending').length)

const filteredSalesOrders = computed(() => {
  const keyword = searchTerm.value.trim().toLowerCase()
  return salesOrders.value.filter(
    (order) =>
      order.status === 'pending' &&
      (!keyword ||
        order.productName.toLowerCase().includes(keyword) ||
        order.customer.toLowerCase().includes(keyword) ||
        order.orderNumber.toLowerCase().includes(keyword)),
  )
})

const selectedOrders = computed(() => salesOrders.value.filter((order) => selectedOrderIds.value.includes(order.id)))

function parseJson<T>(raw: string | null, fallback: T): T {
  if (!raw) return fallback
  try {
    const parsed = JSON.parse(raw) as T
    return parsed ?? fallback
  } catch {
    return fallback
  }
}

function buildBomMapFromStorage(): Record<string, BomRequirement[]> {
  const stored = parseJson<StoredBomMap>(localStorage.getItem(BOM_STORAGE_KEY), {})
  const defaults = parseJson<StoredDefaultMap>(localStorage.getItem(BOM_DEFAULT_KEY), {})
  const result: Record<string, BomRequirement[]> = {}
  Object.entries(stored).forEach(([productCode, versions]) => {
    if (!versions || typeof versions !== 'object') return
    const keys = Object.keys(versions)
    if (!keys.length) return
    const preferred = defaults[productCode]
    const selectedKey = preferred && versions[preferred] ? preferred : keys[0]
    const materials = versions[selectedKey]?.materials ?? []
    if (!Array.isArray(materials) || !materials.length) return
    result[productCode] = materials
      .map((item) => {
        const material = String(item?.material ?? '').trim()
        if (!material) return null
        const required = Number(item?.required ?? 0)
        return {
          material,
          unit: String(item?.unit ?? ''),
          required: Number.isFinite(required) ? required : 0,
        }
      })
      .filter((item): item is BomRequirement => Boolean(item))
  })
  return result
}

function loadBomData() {
  bomData.value = buildBomMapFromStorage()
}

async function loadOrders() {
  ordersLoading.value = true
  try {
    const list = await ordersApi.listOrders()
    const mapped: SalesOrder[] = []
    list.forEach((order) => {
      const items = order.items ?? []
      items.forEach((item, idx) => {
        mapped.push({
          id: item.item_id || `${order.order_id}-${idx}`,
          orderNumber: order.order_number,
          customer: order.customer_name ?? '未填写客户',
          productCode: item.product_id || item.product_name || '未命名商品',
          productName: item.product_name || '未命名商品',
          quantity: Number(item.quantity ?? 0),
          neededBy: order.order_date ? order.order_date.slice(0, 10) : '',
          status: ['finished', 'fulfilled', 'completed'].includes(order.order_status) ? 'processed' : 'pending',
        })
      })
    })
    salesOrders.value = mapped
  } catch (error: any) {
    showToast('error', error?.response?.data?.detail?.message?.zh ?? '加载订单失败')
  } finally {
    ordersLoading.value = false
  }
}

function toggleSelection(orderId: string) {
  if (selectedOrderIds.value.includes(orderId)) {
    selectedOrderIds.value = selectedOrderIds.value.filter((id) => id !== orderId)
  } else {
    selectedOrderIds.value = [...selectedOrderIds.value, orderId]
  }
}

function openGenerateModal() {
  if (!selectedOrders.value.length) return
  loadBomData()
  showGenerateModal.value = true
}

function handleConfirmProduction(payload: {
  totalQuantity: number
  materials: MaterialRequirement[]
  summary: string
  personnel: { id: string; name: string }
  analysis: string
}) {
  const woId = `PO-${String(processingOrders.value.length + 1).padStart(3, '0')}`
  const newOrder: ProcessingOrder = {
    woId,
    orderIds: selectedOrders.value.map((order) => order.orderNumber),
    totalQuantity: payload.totalQuantity,
    materials: payload.materials,
    customerSummary: selectedOrders.value.map((order) => order.customer).join(' / '),
    productSummary: payload.summary,
    creationDate: new Date().toLocaleDateString('zh-CN'),
    scheduledStart: new Date().toLocaleDateString('zh-CN'),
    scheduledEnd: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toLocaleDateString('zh-CN'),
    status: 'in-progress',
    analysis: payload.analysis,
    personnel: payload.personnel,
    progress: 0,
    completedPieces: 0,
    lastReportDate: '—',
    progressNote: '待开工',
  }
  processingOrders.value = [newOrder, ...processingOrders.value]
  salesOrders.value = salesOrders.value.map((order) =>
    selectedOrderIds.value.includes(order.id) ? { ...order, status: 'processed' } : order,
  )
  selectedOrderIds.value = []
  showGenerateModal.value = false
  showToast('success', `已生成加工单 ${woId}`)
}

function openProgressModal(order: ProcessingOrder) {
  activeProcessingOrder.value = order
  showProgressModal.value = true
}

function closeProgressModal() {
  activeProcessingOrder.value = null
  showProgressModal.value = false
}

function handleProgressSubmit(payload: { woId: string; progress: number; completedPieces: number; note: string; complete: boolean }) {
  processingOrders.value = processingOrders.value.map((order) => {
    if (order.woId !== payload.woId) return order
    const updated: ProcessingOrder = {
      ...order,
      progress: payload.progress,
      completedPieces: payload.completedPieces,
      progressNote: payload.note,
      lastReportDate: new Date().toLocaleDateString('zh-CN'),
      status: payload.complete ? 'completed' : order.status,
    }
    if (payload.complete) {
      generateReceipt(updated)
    }
    return updated
  })
  closeProgressModal()
  showToast('success', '进度已更新')
}

function generateReceipt(order: ProcessingOrder) {
  const receipt: InventoryReceipt = {
    receiptId: `IR-${String(inventoryReceipts.value.length + 1).padStart(3, '0')}`,
    woId: order.woId,
    totalQuantity: order.totalQuantity,
    productSummary: order.productSummary,
    receiptDate: new Date().toLocaleDateString('zh-CN'),
    notes: `根据加工单 ${order.woId} 完成的 ${order.totalQuantity} 件产品入库。`,
  }
  inventoryReceipts.value = [receipt, ...inventoryReceipts.value]
}

function openReceiptDetail(receipt: InventoryReceipt) {
  activeReceipt.value = receipt
  showReceiptModal.value = true
}

function closeReceiptModal() {
  activeReceipt.value = null
  showReceiptModal.value = false
}

function showToast(type: 'success' | 'error', message: string) {
  notification.value = { type, message }
  setTimeout(() => {
    notification.value = null
  }, 3000)
}

onMounted(() => {
  loadBomData()
  loadOrders()
})
</script>

<style scoped>
.production-page {
  min-height: 100vh;
  background: var(--background-gray, #f4f6fb);
  padding: var(--spacing-xxl, 24px);
}

.production-wrapper {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.hero-card {
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
  padding: 28px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.hero-card h1 {
  margin: 0;
  font-size: 28px;
  color: #111827;
}

.hero-card p {
  margin: 4px 0 0;
  color: #6b7280;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
}

.hero-stats div {
  background: #f8fafc;
  border-radius: 16px;
  padding: 12px 16px;
  border: 1px solid #eef2ff;
}

.hero-stats span {
  display: block;
  font-size: 12px;
  color: #6b7280;
}

.hero-stats strong {
  display: block;
  font-size: 26px;
  color: #4338ca;
}

.notification {
  position: fixed;
  right: 24px;
  bottom: 24px;
  padding: 14px 18px;
  color: #fff;
  border-radius: 16px;
  box-shadow: 0 15px 30px rgba(0, 0, 0, 0.18);
}

.notification.is-success {
  background: linear-gradient(135deg, #22c55e, #16a34a);
}

.notification.is-error {
  background: linear-gradient(135deg, #ef4444, #dc2626);
}

.slide-enter-active,
.slide-leave-active {
  transition: transform 0.2s, opacity 0.2s;
}

.slide-enter-from,
.slide-leave-to {
  transform: translateY(20px);
  opacity: 0;
}
</style>
