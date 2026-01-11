<template>
  <div class="inventory-page">
    <div class="inventory-wrapper">
      <section class="inventory-hero">
        <div>
          <h1>库存总览</h1>
          <p>集中查看成品与原料库存、价格与周转，支持快捷筛选、分页与新增/编辑操作。</p>
        </div>
        <div class="inventory-tabs">
          <button
            v-for="tab in tabs"
            :key="tab.key"
            type="button"
            class="inventory-tab"
            :class="{ 'is-active': activeTab === tab.key }"
            @click="switchTab(tab.key)"
          >
            {{ tab.label }}
          </button>
        </div>
      </section>

      <section v-if="activeTab === 'finished'" class="inventory-card">
        <div class="inventory-card__meta">
          <p>
            共 <strong>{{ finishedState.total }}</strong> 条成品记录，
            第 <strong>{{ finishedState.page }}</strong> / {{ finishedTotalPages }} 页
          </p>
          <button class="inventory-link" type="button" :disabled="finishedState.loading" @click="loadFinished">{{ finishedState.loading ? '加载中...' : '重新加载' }}</button>
        </div>

        <div class="inventory-toolbar">
          <label class="inventory-search">
            <input
              v-model.trim="finishedState.keyword"
              type="text"
              placeholder="名称 / 规格 / 颜色 / 备注"
              @keyup.enter="handleSearch('finished')"
            />
            <span class="inventory-search__icon" />
          </label>
          <div class="inventory-toolbar__actions">
            <button class="inventory-btn inventory-btn--ghost" type="button" @click="handleSearch('finished')">查询</button>
            <button class="inventory-btn inventory-btn--primary" type="button" @click="openFinishedModal()">
              <span class="inventory-btn__icon">+</span>
              新增成品
            </button>
          </div>
        </div>

        <div class="inventory-table-wrapper">
          <table>
            <thead>
              <tr>
                <th>名称 / ID</th>
                <th>颜色</th>
                <th>规格</th>
                <th>尺寸</th>
                <th>价格 (¥)</th>
                <th>库存</th>
                <th>备注</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="finishedState.loading">
                <td colspan="8" class="inventory-table__empty">加载中...</td>
              </tr>
              <tr v-else-if="!finishedState.items.length">
                <td colspan="8" class="inventory-table__empty">暂无数据，请先添加</td>
              </tr>
              <tr v-for="item in finishedState.items" :key="item.id">
                <td>
                  <div class="inventory-cell__title">
                    <span>{{ item.name }}</span>
                    <small>ID: {{ item.displayId }}</small>
                  </div>
                </td>
                <td>{{ item.color || '—' }}</td>
                <td>{{ item.spec || '—' }}</td>
                <td>{{ item.size || '—' }}</td>
                <td class="text-accent">{{ formatCurrency(item.price) }}</td>
                <td :class="['inventory-quantity', { 'inventory-quantity--low': item.quantity < 50 }]">{{ formatQuantity(item.quantity) }}</td>
                <td class="inventory-remark">{{ item.remark || '—' }}</td>
                <td class="inventory-actions">
                  <button class="inventory-link" type="button" @click="editFinished(item)">编辑</button>
                  <button class="inventory-link" type="button" @click="confirmDeleteFinished(item)">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="finishedTotalPages > 1" class="inventory-pagination">
          <button type="button" :disabled="finishedState.page === 1" @click="changePage('finished', finishedState.page - 1)">« 上一页</button>
          <button
            v-for="page in finishedVisiblePages"
            :key="`finished-${page}`"
            type="button"
            :class="{ 'is-active': page === finishedState.page }"
            @click="changePage('finished', page)"
          >
            {{ page }}
          </button>
          <button type="button" :disabled="finishedState.page === finishedTotalPages" @click="changePage('finished', finishedState.page + 1)">下一页 »</button>
        </div>
      </section>

      <section v-else class="inventory-card">
        <div class="inventory-card__meta">
          <p>
            共 <strong>{{ rawState.total }}</strong> 条原料记录，
            第 <strong>{{ rawState.page }}</strong> / {{ rawTotalPages }} 页
          </p>
          <button class="inventory-link" type="button" :disabled="rawState.loading" @click="loadRaw">{{ rawState.loading ? '加载中...' : '重新加载' }}</button>
        </div>

        <div class="inventory-toolbar">
          <label class="inventory-search">
            <input
              v-model.trim="rawState.keyword"
              type="text"
              placeholder="名称 / 规格 / 单位 / 备注"
              @keyup.enter="handleSearch('raw')"
            />
            <span class="inventory-search__icon" />
          </label>
          <div class="inventory-toolbar__actions">
            <button class="inventory-btn inventory-btn--ghost" type="button" @click="handleSearch('raw')">查询</button>
            <button class="inventory-btn inventory-btn--primary" type="button" @click="openRawModal()">
              <span class="inventory-btn__icon">+</span>
              新增原料
            </button>
          </div>
        </div>

        <div class="inventory-table-wrapper">
          <table>
            <thead>
              <tr>
                <th>名称 / ID</th>
                <th>编码</th>
                <th>规格</th>
                <th>单位</th>
                <th>单价 (¥)</th>
                <th>库存</th>
                <th>备注</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="rawState.loading">
                <td colspan="8" class="inventory-table__empty">加载中...</td>
              </tr>
              <tr v-else-if="!rawState.items.length">
                <td colspan="8" class="inventory-table__empty">暂无数据，请先添加</td>
              </tr>
              <tr v-for="item in rawState.items" :key="item.id">
                <td>
                  <div class="inventory-cell__title">
                    <span>{{ item.name }}</span>
                    <small>ID: {{ item.displayId }}</small>
                  </div>
                </td>
                <td>{{ item.code || '—' }}</td>
                <td>{{ item.spec || '—' }}</td>
                <td>{{ item.unit || '—' }}</td>
                <td class="text-accent">{{ formatCurrency(item.price) }}</td>
                <td :class="['inventory-quantity', { 'inventory-quantity--low': item.quantity < 50 }]">{{ formatQuantity(item.quantity) }}</td>
                <td class="inventory-remark">{{ item.remark || '—' }}</td>
                <td class="inventory-actions">
                  <button class="inventory-link" type="button" @click="editRaw(item)">编辑</button>
                  <button class="inventory-link" type="button" @click="confirmDeleteRaw(item)">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="rawTotalPages > 1" class="inventory-pagination">
          <button type="button" :disabled="rawState.page === 1" @click="changePage('raw', rawState.page - 1)">« 上一页</button>
          <button
            v-for="page in rawVisiblePages"
            :key="`raw-${page}`"
            type="button"
            :class="{ 'is-active': page === rawState.page }"
            @click="changePage('raw', page)"
          >
            {{ page }}
          </button>
          <button type="button" :disabled="rawState.page === rawTotalPages" @click="changePage('raw', rawState.page + 1)">下一页 »</button>
        </div>
      </section>
    </div>

    <transition name="inventory-fade">
      <div v-if="finishedState.modalVisible" class="inventory-modal" @click.self="closeFinishedModal">
        <div class="inventory-modal__body">
          <header>
            <div>
              <h3>{{ finishedState.editingId ? '编辑成品' : '新增成品' }}</h3>
              <p>请填写成品信息，标 * 为必填项</p>
            </div>
            <button type="button" @click="closeFinishedModal">×</button>
          </header>

          <form class="inventory-modal__form" @submit.prevent>
            <div class="inventory-form-grid">
              <label>
                <span>名称 *</span>
                <input v-model="finishedState.form.name" type="text" required />
              </label>
              <label>
                <span>颜色</span>
                <input v-model="finishedState.form.color" type="text" />
              </label>
              <label>
                <span>规格</span>
                <input v-model="finishedState.form.spec" type="text" />
              </label>
              <label>
                <span>尺寸</span>
                <input v-model="finishedState.form.size" type="text" />
              </label>
              <label>
                <span>价格 (¥) *</span>
                <input v-model="finishedState.form.price" type="number" min="0" step="0.01" required />
              </label>
              <label>
                <span>数量 *</span>
                <input v-model="finishedState.form.quantity" type="number" min="0" step="1" required />
              </label>
            </div>
            <label class="inventory-textarea">
              <span>备注</span>
              <textarea v-model="finishedState.form.remark" placeholder="如套板、安装说明等备注" />
            </label>
          </form>

          <footer>
            <button type="button" class="inventory-btn inventory-btn--ghost" @click="closeFinishedModal">取消</button>
            <button
              type="button"
              class="inventory-btn inventory-btn--primary"
              :disabled="!finishedCanSubmit || finishedState.submitting"
              @click="submitFinished"
            >
              {{ finishedState.submitting ? '保存中...' : '保存' }}
            </button>
          </footer>
        </div>
      </div>
    </transition>

    <transition name="inventory-fade">
      <div v-if="rawState.modalVisible" class="inventory-modal" @click.self="closeRawModal">
        <div class="inventory-modal__body">
          <header>
            <div>
              <h3>{{ rawState.editingId ? '编辑原料' : '新增原料' }}</h3>
              <p>请填写原料信息，标 * 为必填项</p>
            </div>
            <button type="button" @click="closeRawModal">×</button>
          </header>

          <form class="inventory-modal__form" @submit.prevent>
            <div class="inventory-form-grid">
              <label>
                <span>名称 *</span>
                <input v-model="rawState.form.name" type="text" required />
              </label>
              <label>
                <span>编码</span>
                <input v-model="rawState.form.code" type="text" />
              </label>
              <label>
                <span>规格</span>
                <input v-model="rawState.form.spec" type="text" />
              </label>
              <label>
                <span>单位</span>
                <input v-model="rawState.form.unit" type="text" placeholder="如 kg / m / 件" />
              </label>
              <label>
                <span>单价 (¥) *</span>
                <input v-model="rawState.form.price" type="number" min="0" step="0.01" required />
              </label>
              <label>
                <span>数量 *</span>
                <input v-model="rawState.form.quantity" type="number" min="0" step="1" required />
              </label>
            </div>
            <label class="inventory-textarea">
              <span>备注</span>
              <textarea v-model="rawState.form.remark" placeholder="如供应商、批次等补充信息" />
            </label>
          </form>

          <footer>
            <button type="button" class="inventory-btn inventory-btn--ghost" @click="closeRawModal">取消</button>
            <button
              type="button"
              class="inventory-btn inventory-btn--primary"
              :disabled="!rawCanSubmit || rawState.submitting"
              @click="submitRaw"
            >
              {{ rawState.submitting ? '保存中...' : '保存' }}
            </button>
          </footer>
        </div>
      </div>
    </transition>

    <transition name="inventory-fade">
      <div v-if="notification" class="inventory-notification" :class="`is-${notification.type}`">
        <span>{{ notification.text }}</span>
        <button type="button" @click="closeNotification">×</button>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, onMounted } from 'vue'
import { useDialog } from 'naive-ui'
import { basicSettingsApi } from '../services/basicSettings'
import type {
  FinishedProductPayload,
  FinishedProductSetting,
  RawMaterialPayload,
  RawMaterialSetting,
} from '../services/basicSettings'

const tabs = [
  { key: 'finished', label: '成品库存' },
  { key: 'raw', label: '原料库存' },
] as const

type TabKey = typeof tabs[number]['key']

const activeTab = ref<TabKey>('finished')
const dialog = useDialog()
const notification = ref<{ type: 'success' | 'error'; text: string } | null>(null)

function showNotification(type: 'success' | 'error', text: string) {
  notification.value = { type, text }
  setTimeout(() => {
    notification.value = null
  }, 2500)
}

const baseFinishedForm = () => ({ name: '', color: '', spec: '', size: '', price: '', quantity: '', remark: '' })
const baseRawForm = () => ({ name: '', code: '', spec: '', unit: '', price: '', quantity: '', remark: '' })

type FinishedItem = { id: string; displayId: string; name: string; color: string | null; spec: string | null; size: string | null; price: number; quantity: number; remark: string | null }
type RawItem = { id: string; displayId: string; name: string; code: string | null; spec: string | null; unit: string | null; price: number; quantity: number; remark: string | null }

const finishedState = reactive({
  keyword: '',
  page: 1,
  pageSize: 10,
  total: 0,
  loading: false,
  modalVisible: false,
  submitting: false,
  editingId: null as string | null,
  form: baseFinishedForm(),
  items: [] as FinishedItem[],
})

const rawState = reactive({
  keyword: '',
  page: 1,
  pageSize: 10,
  total: 0,
  loading: false,
  modalVisible: false,
  submitting: false,
  editingId: null as string | null,
  form: baseRawForm(),
  items: [] as RawItem[],
})

const finishedTotalPages = computed(() => Math.max(1, Math.ceil(Math.max(finishedState.total, 0) / finishedState.pageSize)))
const rawTotalPages = computed(() => Math.max(1, Math.ceil(Math.max(rawState.total, 0) / rawState.pageSize)))

function getVisiblePages(current: number, total: number) {
  const max = 5
  const pages: number[] = []
  let start = Math.max(1, current - Math.floor(max / 2))
  let end = Math.min(total, start + max - 1)
  if (end - start + 1 < max) {
    start = Math.max(1, end - max + 1)
  }
  for (let i = start; i <= end; i += 1) {
    pages.push(i)
  }
  return pages
}

const finishedVisiblePages = computed(() => getVisiblePages(finishedState.page, finishedTotalPages.value))
const rawVisiblePages = computed(() => getVisiblePages(rawState.page, rawTotalPages.value))

function buildSummary(list: Array<{ price: number; quantity: number }>) {
  return list.reduce(
    (acc, cur) => {
      acc.totalQuantity += cur.quantity
      acc.totalValue += cur.quantity * cur.price
      acc.totalItems += 1
      return acc
    },
    { totalQuantity: 0, totalValue: 0, totalItems: 0 },
  )
}

const finishedSummary = computed(() => buildSummary(finishedState.items))
const rawSummary = computed(() => buildSummary(rawState.items))

const finishedCanSubmit = computed(() => {
  return (
    finishedState.form.name.trim() &&
    finishedState.form.price !== '' &&
    Number(finishedState.form.price) >= 0 &&
    finishedState.form.quantity !== '' &&
    Number(finishedState.form.quantity) >= 0
  )
})

const rawCanSubmit = computed(() => {
  return (
    rawState.form.name.trim() &&
    rawState.form.price !== '' &&
    Number(rawState.form.price) >= 0 &&
    rawState.form.quantity !== '' &&
    Number(rawState.form.quantity) >= 0
  )
})

function mapFinished(item: FinishedProductSetting): FinishedItem {
  return {
    id: item.product_id,
    displayId: item.product_id.slice(-6).toUpperCase(),
    name: item.name,
    color: item.color,
    spec: item.spec,
    size: item.size,
    price: Number(item.price ?? 0),
    quantity: Number(item.quantity ?? 0),
    remark: item.cover_board,
  }
}

function mapRaw(item: RawMaterialSetting): RawItem {
  return {
    id: item.material_id,
    displayId: item.material_id.slice(-6).toUpperCase(),
    name: item.name,
    code: item.code,
    spec: item.spec,
    unit: item.unit,
    price: Number(item.price ?? 0),
    quantity: Number(item.quantity ?? 0),
    remark: item.remark,
  }
}

async function loadFinished() {
  finishedState.loading = true
  try {
    const { items, total } = await basicSettingsApi.listFinishedProducts({
      page: finishedState.page,
      pageSize: finishedState.pageSize,
      keyword: finishedState.keyword || undefined,
    })
    finishedState.items = items.map(mapFinished)
    finishedState.total = total
  } catch (error) {
    console.error(error)
    showNotification('error', '加载成品库存失败，请稍后重试')
  } finally {
    finishedState.loading = false
  }
}

async function loadRaw() {
  rawState.loading = true
  try {
    const { items, total } = await basicSettingsApi.listRawMaterials({
      page: rawState.page,
      pageSize: rawState.pageSize,
      keyword: rawState.keyword || undefined,
    })
    rawState.items = items.map(mapRaw)
    rawState.total = total
  } catch (error) {
    console.error(error)
    showNotification('error', '加载原料库存失败，请稍后重试')
  } finally {
    rawState.loading = false
  }
}

function switchTab(tab: TabKey) {
  activeTab.value = tab
  if (tab === 'finished') {
    loadFinished()
  } else {
    loadRaw()
  }
}

function handleSearch(tab: TabKey) {
  if (tab === 'finished') {
    finishedState.page = 1
    loadFinished()
  } else {
    rawState.page = 1
    loadRaw()
  }
}

function changePage(tab: TabKey, page: number) {
  if (tab === 'finished') {
    finishedState.page = page
    loadFinished()
  } else {
    rawState.page = page
    loadRaw()
  }
}

function openFinishedModal() {
  finishedState.editingId = null
  finishedState.form = baseFinishedForm()
  finishedState.modalVisible = true
}

function openRawModal() {
  rawState.editingId = null
  rawState.form = baseRawForm()
  rawState.modalVisible = true
}

function closeFinishedModal() {
  finishedState.modalVisible = false
}

function closeRawModal() {
  rawState.modalVisible = false
}

function editFinished(item: FinishedItem) {
  finishedState.editingId = item.id
  finishedState.form = {
    name: item.name,
    color: item.color ?? '',
    spec: item.spec ?? '',
    size: item.size ?? '',
    price: item.price.toString(),
    quantity: item.quantity.toString(),
    remark: item.remark ?? '',
  }
  finishedState.modalVisible = true
}

function editRaw(item: RawItem) {
  rawState.editingId = item.id
  rawState.form = {
    name: item.name,
    code: item.code ?? '',
    spec: item.spec ?? '',
    unit: item.unit ?? '',
    price: item.price.toString(),
    quantity: item.quantity.toString(),
    remark: item.remark ?? '',
  }
  rawState.modalVisible = true
}

async function submitFinished() {
  if (!finishedCanSubmit.value || finishedState.submitting) {
    return
  }
  finishedState.submitting = true
  try {
    const payload: FinishedProductPayload = {
      name: finishedState.form.name.trim(),
      color: finishedState.form.color.trim() || null,
      spec: finishedState.form.spec.trim() || null,
      size: finishedState.form.size.trim() || null,
      price: Number(finishedState.form.price) || 0,
      quantity: Number(finishedState.form.quantity) || 0,
      cover_board: finishedState.form.remark.trim() || null,
      trim: null,
      lock_hole: null,
      status: 'ACTIVE',
    }
    if (finishedState.editingId) {
      await basicSettingsApi.updateFinishedProduct(finishedState.editingId, payload)
      showNotification('success', '成品已更新')
    } else {
      await basicSettingsApi.createFinishedProduct(payload)
      showNotification('success', '成品已创建')
    }
    closeFinishedModal()
    loadFinished()
  } catch (error) {
    console.error(error)
    showNotification('error', '保存成品失败，请稍后再试')
  } finally {
    finishedState.submitting = false
  }
}

async function submitRaw() {
  if (!rawCanSubmit.value || rawState.submitting) {
    return
  }
  rawState.submitting = true
  try {
    const payload: RawMaterialPayload = {
      name: rawState.form.name.trim(),
      code: rawState.form.code.trim() || null,
      spec: rawState.form.spec.trim() || null,
      unit: rawState.form.unit.trim() || null,
      price: Number(rawState.form.price) || 0,
      quantity: Number(rawState.form.quantity) || 0,
      remark: rawState.form.remark.trim() || null,
      status: 'ACTIVE',
    }
    if (rawState.editingId) {
      await basicSettingsApi.updateRawMaterial(rawState.editingId, payload)
      showNotification('success', '原料已更新')
    } else {
      await basicSettingsApi.createRawMaterial(payload)
      showNotification('success', '原料已创建')
    }
    closeRawModal()
    loadRaw()
  } catch (error) {
    console.error(error)
    showNotification('error', '保存原料失败，请稍后再试')
  } finally {
    rawState.submitting = false
  }
}

function confirmDeleteFinished(item: FinishedItem) {
  dialog.warning({
    title: '确认删除',
    content: `确定删除【${item.name}】吗？`,
    positiveText: '删除',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await basicSettingsApi.deleteFinishedProduct(item.id)
        showNotification('success', '已删除')
        loadFinished()
      } catch (error) {
        console.error(error)
        showNotification('error', '删除失败，请稍后再试')
      }
    },
  })
}

function confirmDeleteRaw(item: RawItem) {
  dialog.warning({
    title: '确认删除',
    content: `确定删除【${item.name}】吗？`,
    positiveText: '删除',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await basicSettingsApi.deleteRawMaterial(item.id)
        showNotification('success', '已删除')
        loadRaw()
      } catch (error) {
        console.error(error)
        showNotification('error', '删除失败，请稍后再试')
      }
    },
  })
}

function formatCurrency(value: number) {
  return `￥${Number(value || 0).toLocaleString('zh-CN', { minimumFractionDigits: 2 })}`
}

function formatQuantity(value: number) {
  return Number(value || 0).toLocaleString('zh-CN', { maximumFractionDigits: 0 })
}

function closeNotification() {
  notification.value = null
}

onMounted(() => {
  loadFinished()
})
</script>

<style scoped>
.inventory-page {
  min-height: 100vh;
  background: var(--background-gray, #f4f6fb);
  padding: 24px;
}

.inventory-wrapper {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.inventory-hero {
  background: #fff;
  border-radius: 20px;
  padding: 24px;
  box-shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.inventory-tabs {
  display: inline-flex;
  gap: 12px;
}

.inventory-tab {
  border: 1px solid #e5e7eb;
  background: #f8fafc;
  padding: 8px 16px;
  border-radius: 999px;
  font-weight: 600;
  color: #64748b;
}

.inventory-tab.is-active {
  background: #4f46e5;
  color: #fff;
  border-color: #4f46e5;
  box-shadow: 0 12px 24px rgba(79, 70, 229, 0.2);
}

.inventory-card {
  background: #fff;
  border-radius: 20px;
  padding: 24px;
  box-shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
}

.inventory-card__meta,
.inventory-toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.inventory-search {
  display: flex;
  align-items: center;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  padding: 0 12px;
  flex: 1;
  min-width: 240px;
}

.inventory-search input {
  border: none;
  flex: 1;
  height: 40px;
  padding-left: 28px;
  outline: none;
}

.inventory-search__icon {
  position: absolute;
  width: 16px;
  height: 16px;
  margin-left: 6px;
  background: url("data:image/svg+xml,%3Csvg viewBox='0 0 24 24' fill='none' stroke='%239CA3AF' stroke-width='2' xmlns='http://www.w3.org/2000/svg'%3E%3Ccircle cx='11' cy='11' r='8'/%3E%3Cpath d='M21 21l-4.35-4.35'/%3E%3C/svg%3E")
    center/contain no-repeat;
}

.inventory-btn {
  border: none;
  border-radius: 12px;
  padding: 10px 16px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
}

.inventory-btn--primary {
  background: linear-gradient(120deg, #4f46e5, #6366f1);
  color: #fff;
  box-shadow: 0 12px 24px rgba(79, 70, 229, 0.2);
}

.inventory-btn--ghost {
  background: transparent;
  border: 1px solid #e5e7eb;
  color: #4b5563;
}

.inventory-table-wrapper {
  overflow-x: auto;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
}

th,
td {
  padding: 14px;
  font-size: 14px;
  text-align: left;
}

thead {
  background: #f9fafb;
}

tbody tr:nth-child(even) {
  background: #fafafa;
}

.inventory-cell__title {
  display: flex;
  flex-direction: column;
  font-weight: 600;
}

.inventory-cell__title small {
  font-size: 12px;
  color: #6b7280;
}

.inventory-table__empty {
  text-align: center;
  color: #9ca3af;
}

.inventory-link {
  border: none;
  background: transparent;
  color: #4f46e5;
  font-weight: 600;
  cursor: pointer;
}

.inventory-quantity--low {
  color: #dc2626;
}

.inventory-remark {
  max-width: 240px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  color: #6b7280;
}

.inventory-pagination {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin-top: 16px;
}

.inventory-pagination button {
  border: 1px solid #e5e7eb;
  background: #fff;
  border-radius: 8px;
  padding: 6px 12px;
  cursor: pointer;
}

.inventory-pagination button.is-active {
  background: #4f46e5;
  color: #fff;
  border-color: #4f46e5;
}

.inventory-modal {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  z-index: 1000;
}

.inventory-modal__body {
  background: #fff;
  border-radius: 20px;
  padding: 24px;
  width: min(720px, 100%);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.inventory-form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.inventory-form-grid label,
.inventory-textarea {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 14px;
}

.inventory-form-grid input,
.inventory-textarea textarea {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 10px 12px;
  font-size: 14px;
}

.inventory-textarea textarea {
  min-height: 90px;
  resize: vertical;
}

.inventory-notification {
  position: fixed;
  right: 24px;
  bottom: 24px;
  padding: 14px 18px;
  border-radius: 16px;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 15px 30px rgba(0, 0, 0, 0.18);
}

.inventory-notification.is-success {
  background: linear-gradient(135deg, #22c55e, #16a34a);
}

.inventory-notification.is-error {
  background: linear-gradient(135deg, #ef4444, #dc2626);
}

.inventory-fade-enter-active,
.inventory-fade-leave-active {
  transition: opacity 0.2s ease;
}

.inventory-fade-enter-from,
.inventory-fade-leave-to {
  opacity: 0;
}
</style>
