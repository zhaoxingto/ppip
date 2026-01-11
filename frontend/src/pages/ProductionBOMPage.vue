<template>
  <div class="bom-page">
    <section class="bom-header">
      <div class="header-icon">
        <ClipboardList class="icon" />
      </div>
      <div>
        <h1>成品多版本 BOM 管理中心</h1>
        <p>为每个成品维护多个版本的物料清单，方便排产、替换与追溯。</p>
      </div>
    </section>

    <div class="bom-layout">
      <aside class="product-panel">
        <div class="panel-title">
          <Box class="icon" />
          <div>
            <h3>成品列表</h3>
            <span>{{ filteredProducts.length }} 个成品</span>
          </div>
        </div>
        <label class="search-field">
          <Search class="search-icon" />
          <input
            v-model.trim="productSearch"
            type="text"
            placeholder="搜索成品代码/名称"
          />
        </label>
        <div class="product-list">
          <button
            v-for="product in filteredProducts"
            :key="product.productCode"
            type="button"
            class="product-card"
            :class="{ 'is-active': product.productCode === selectedCode }"
            @click="handleSelectProduct(product.productCode)"
          >
            <div class="product-card__header">
              <span class="code" :title="product.productCode">{{ product.displayCode }}</span>
              <Layers v-if="productHasBoms(product.productCode)" class="badge" />
            </div>
            <p>{{ product.productName }}</p>
          </button>
        </div>
        <p v-if="!filteredProducts.length" class="product-empty">
          {{ productsLoading ? '成品列表加载中…' : '暂无成品，请先在基础设置中添加。' }}
        </p>
      </aside>

      <section class="bom-panel" aria-live="polite">
        <div v-if="!selectedCode" class="empty-state">
          <ClipboardList class="icon" />
          <p>请在左侧选择一个成品开始管理 BOM。</p>
        </div>

        <div v-else class="bom-panel__content">
          <div class="version-panel">
            <div class="section-header">
              <Layers class="icon" />
              <div>
                <h4>BOM 版本</h4>
                <span>{{ bomVersionEntries.length }} 个版本</span>
              </div>
            </div>
            <div class="version-list">
              <button
                v-for="([bomId, bom]) in bomVersionEntries"
                :key="bomId"
                type="button"
                class="version-card"
                :class="{ 'is-active': bomId === selectedBomId }"
                @click="selectedBomId = bomId"
              >
                <strong>{{ bomId }}</strong>
                <span>{{ bom.name || '未命名 BOM' }}</span>
              </button>
              <p v-if="!bomVersionEntries.length" class="version-empty">暂无 BOM 版本，请先创建。</p>
            </div>
            <div class="new-version">
              <label>创建新版本</label>
              <input
                v-model="newBomId"
                type="text"
                placeholder="输入新 BOM ID (如: V2-2024)"
              />
              <button
                type="button"
                class="btn-primary"
                :disabled="!isNewBomIdValid"
                @click="handleCreateNewBOM"
              >
                <PlusCircle class="icon" />
                创建 BOM
              </button>
            </div>
          </div>

          <div class="editor-panel">
            <div v-if="!selectedBomId" class="empty-state">
              <ChevronRight class="icon" />
              <p>选择或创建一个 BOM 版本后即可编辑。</p>
            </div>

            <div v-else class="editor">
              <header class="editor__header">
                <div>
                  <h3>
                    <BookOpen class="icon" />
                    {{ isEditingExistingBom ? '编辑 BOM' : '创建 BOM' }}
                  </h3>
                  <p>
                    成品:
                    <strong>{{ getProductInfo(selectedCode).productName }}</strong>
                    <span class="muted">({{ selectedCode }})</span>
                    ｜版本 ID:
                    <code>{{ selectedBomId }}</code>
                  </p>
                </div>
                <button
                  v-if="isEditingExistingBom"
                  type="button"
                  class="btn-danger ghost"
                  @click="handleDeleteBOMVersion"
                >
                  <Trash2 class="icon" />
                  删除此版本
                </button>
              </header>

              <label class="field">
                <span>BOM 版本名称</span>
                <input
                  v-model="editingBomName"
                  type="text"
                  placeholder="请输入对该版本的描述"
                />
              </label>

              <transition name="fade">
                <div
                  v-if="saveMessage"
                  class="alert"
                  :class="saveMessage.type === 'success' ? 'is-success' : 'is-error'"
                >
                  <div class="alert__content">
                    <component :is="saveMessage.type === 'success' ? CheckCircle : X" class="icon" />
                    <span>{{ saveMessage.text }}</span>
                  </div>
                  <button class="alert__close" type="button" @click="saveMessage = null">
                    <X class="icon" />
                  </button>
                </div>
              </transition>

              <div class="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>物料名称</th>
                      <th>数量</th>
                      <th>单位</th>
                      <th>操作</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="item in editableBom" :key="item.key">
                      <td>
                        <select
                          :value="item.code"
                          :disabled="!rawMaterialOptions.length"
                          @change="(event) => handleMaterialChange(item.key, 'materialCode', (event.target as HTMLSelectElement).value)"
                        >
                          <option disabled value="">
                            {{
                              rawMaterialOptions.length
                                ? '-- 选择物料 --'
                                : rawMaterialsLoading
                                  ? '原料列表加载中…'
                                  : '暂无可用原料'
                            }}
                          </option>
                          <option v-for="raw in rawMaterialOptions" :key="raw.id" :value="raw.id">
                            {{ raw.label }}
                          </option>
                        </select>
                      </td>
                      <td>
                        <input
                          :value="item.required"
                          type="number"
                          min="0"
                          step="0.001"
                          @input="(event) => handleMaterialChange(item.key, 'required', (event.target as HTMLInputElement).value)"
                        />
                      </td>
                      <td>
                        <select
                          :value="item.unit"
                          @change="(event) => handleMaterialChange(item.key, 'unit', (event.target as HTMLSelectElement).value)"
                        >
                          <option v-for="unit in unitOptions" :key="unit" :value="unit">{{ unit }}</option>
                        </select>
                      </td>
                      <td class="actions">
                        <button type="button" class="ghost" @click="handleDeleteMaterial(item.key)">
                          <Trash2 class="icon" />
                        </button>
                      </td>
                    </tr>
                    <tr v-if="!editableBom.length">
                      <td colspan="4" class="empty-row">暂无物料，请先添加。</td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div class="editor__actions">
                <button type="button" class="ghost" @click="handleAddMaterial">
                  <PlusCircle class="icon" />
                  添加物料项
                </button>
                <button type="button" class="btn-primary" :disabled="!editingBomName" @click="handleSaveBOM">
                  <Save class="icon" />
                  保存 BOM
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import {
  Box,
  CheckCircle,
  ChevronRight,
  ClipboardList,
  Layers,
  PlusCircle,
  Save,
  Search,
  Trash2,
  BookOpen,
  X,
} from 'lucide-vue-next'
import { basicSettingsApi, type ProductSetting, type RawMaterialSetting } from '../services/basicSettings'

type Message = { type: 'success' | 'error'; text: string }

interface ProductInfo {
  productCode: string
  productName: string
  displayCode: string
}

interface RawMaterialOption {
  id: string
  name: string
  code: string | null
  unit: string
  label: string
}

interface BomMaterial {
  material: string
  code: string
  unit: string
  required: number
}

interface BomVersion {
  name: string
  materials: BomMaterial[]
}

type MultiBomMap = Record<string, Record<string, BomVersion>>

interface EditableMaterial extends BomMaterial {
  key: string
}

const BOM_STORAGE_KEY = 'production_bom_map'
const BOM_DEFAULT_KEY = 'production_bom_default'

const productsMaster = ref<ProductInfo[]>([])

const rawMaterialOptions = ref<RawMaterialOption[]>([])
const productsLoading = ref(false)
const rawMaterialsLoading = ref(false)
const defaultUnits = ['个', 'm', 'm2', 'kg', 'L', '小时', 'm3', '套']
const multiBomMap = ref<MultiBomMap>({})
const defaultBomMap = ref<Record<string, string>>({})

const selectedCode = ref<string | null>(null)

const selectedBomId = ref<string | null>(null)
const editableBom = ref<EditableMaterial[]>([])
const editingBomName = ref('')
const newBomId = ref('')
const productSearch = ref('')
const saveMessage = ref<Message | null>(null)
const unitOptions = computed(() => {
  const set = new Set(defaultUnits)
  rawMaterialOptions.value.forEach((item) => {
    if (item.unit) {
      set.add(item.unit)
    }
  })
  return Array.from(set)
})

const allProducts = computed<ProductInfo[]>(() => {
  const productMap = new Map<string, ProductInfo>()
  productsMaster.value.forEach((item) => productMap.set(item.productCode, item))
  Object.keys(multiBomMap.value).forEach((code) => {
    if (!productMap.has(code)) {
      const fallbackName = '(未命名成品)'
      productMap.set(code, {
        productCode: code,
        productName: fallbackName,
        displayCode: code.slice(-6).toUpperCase(),
      })
    }
  })
  return Array.from(productMap.values()).sort((a, b) => a.productName.localeCompare(b.productName))
})

const filteredProducts = computed(() => {
  const term = productSearch.value.trim().toLowerCase()
  if (!term) return allProducts.value
  return allProducts.value.filter((product) => {
    const code = product.productCode.toLowerCase()
    const name = product.productName.toLowerCase()
    const display = product.displayCode.toLowerCase()
    return code.includes(term) || name.includes(term) || display.includes(term)
  })
})

const currentProductBOMs = computed<Record<string, BomVersion>>(() => {
  if (!selectedCode.value) return {}
  return multiBomMap.value[selectedCode.value] ?? {}
})

const bomVersionEntries = computed(() => Object.entries(currentProductBOMs.value))

const isNewBomIdValid = computed(() => {
  if (!selectedCode.value) return false
  const sanitized = sanitizeBomId(newBomId.value)
  if (!sanitized) return false
  return !currentProductBOMs.value[sanitized]
})

const isEditingExistingBom = computed(() => {
  if (!selectedBomId.value) return false
  return Boolean(currentProductBOMs.value[selectedBomId.value])
})

watch(
  selectedCode,
  (code) => {
    if (!code) {
      selectedBomId.value = null
      return
    }
    const currentBoms = multiBomMap.value[code] ?? {}
    const preferred = defaultBomMap.value[code]
    const firstKey = Object.keys(currentBoms)[0] ?? null
    selectedBomId.value = preferred && currentBoms[preferred] ? preferred : firstKey
  },
  { immediate: true },
)

watch(
  () => [selectedCode.value, selectedBomId.value, currentProductBOMs.value],
  () => {
    if (saveMessage.value?.type === 'success') {
      saveMessage.value = null
    }
    const code = selectedCode.value
    const bomId = selectedBomId.value
    if (!code || !bomId) {
      editableBom.value = []
      editingBomName.value = ''
      return
    }
    const bom = currentProductBOMs.value[bomId]
    if (!bom) {
      const fallback = Object.keys(currentProductBOMs.value)[0] ?? null
      selectedBomId.value = fallback
      editableBom.value = []
      editingBomName.value = ''
      return
    }
    editingBomName.value = bom.name
    editableBom.value = bom.materials.map((item, index) => ({
      ...item,
      key: `${bomId}-${item.code}-${index}-${Math.random().toString(36).slice(2, 6)}`,
    }))
  },
  { immediate: true },
)

function reportError(text: string, error?: unknown) {
  console.error(error)
  saveMessage.value = { type: 'error', text }
}

function formatProductDisplayCode(item: ProductSetting) {
  const detail = item.spec || item.size || item.color
  return detail ? detail : item.product_id.slice(-6).toUpperCase()
}

function formatMaterialLabel(material: RawMaterialSetting) {
  const fallback = material.code || material.spec || material.material_id.slice(-6).toUpperCase()
  return fallback ? `${material.name} (${fallback})` : material.name
}

async function loadProducts() {
  productsLoading.value = true
  try {
    const list = await basicSettingsApi.listProducts()
    productsMaster.value = list.map((item) => ({
      productCode: item.product_id,
      productName: item.name,
      displayCode: formatProductDisplayCode(item),
    }))
    if (!selectedCode.value && productsMaster.value.length) {
      selectedCode.value = productsMaster.value[0].productCode
    }
  } catch (error) {
    reportError('加载成品列表失败，请稍后重试。', error)
  } finally {
    productsLoading.value = false
  }
}

async function loadRawMaterials() {
  rawMaterialsLoading.value = true
  try {
    const list = await basicSettingsApi.listRawMaterialOptions()
    rawMaterialOptions.value = list.map((item) => ({
      id: item.material_id,
      name: item.name,
      code: item.code,
      unit: item.unit || '个',
      label: formatMaterialLabel(item),
    }))
  } catch (error) {
    reportError('加载原料列表失败，请稍后重试。', error)
  } finally {
    rawMaterialsLoading.value = false
  }
}

onMounted(() => {
  loadStoredBoms()
  loadProducts()
  loadRawMaterials()
})

function productHasBoms(code: string) {
  return Boolean(multiBomMap.value[code])
}

function parseJson<T>(raw: string | null, fallback: T): T {
  if (!raw) return fallback
  try {
    const parsed = JSON.parse(raw) as T
    return parsed ?? fallback
  } catch {
    return fallback
  }
}

function loadStoredBoms() {
  multiBomMap.value = parseJson<MultiBomMap>(localStorage.getItem(BOM_STORAGE_KEY), {})
  defaultBomMap.value = parseJson<Record<string, string>>(localStorage.getItem(BOM_DEFAULT_KEY), {})
}

function persistBomMap(next: MultiBomMap) {
  multiBomMap.value = next
  localStorage.setItem(BOM_STORAGE_KEY, JSON.stringify(next))
}

function persistDefaultMap(next: Record<string, string>) {
  defaultBomMap.value = next
  localStorage.setItem(BOM_DEFAULT_KEY, JSON.stringify(next))
}

function setDefaultBom(code: string, bomId: string | null) {
  const next = { ...defaultBomMap.value }
  if (bomId) {
    next[code] = bomId
  } else {
    delete next[code]
  }
  persistDefaultMap(next)
}

function sanitizeBomId(id: string) {
  const cleaned = id.trim().toUpperCase().replace(/[^A-Z0-9-]/g, '')
  return cleaned
}

function handleSelectProduct(code: string) {
  selectedCode.value = code
}

function getProductInfo(code: string | null): ProductInfo {
  if (!code) return { productCode: '', productName: '(未选择成品)' }
  return allProducts.value.find((product) => product.productCode === code) ?? {
    productCode: code,
    productName: '(产品信息缺失)',
  }
}

function handleMaterialChange(key: string, field: 'materialCode' | 'required' | 'unit', value: string) {
  editableBom.value = editableBom.value.map((item) => {
    if (item.key !== key) return item
    if (field === 'materialCode') {
      const selected = rawMaterialOptions.value.find((material) => material.id === value)
      return {
        ...item,
        code: value,
        material: selected?.name ?? '',
        unit: selected?.unit ?? item.unit,
      }
    }
    if (field === 'required') {
      const parsed = parseFloat(value)
      return { ...item, required: Number.isNaN(parsed) ? 0 : parsed }
    }
    return { ...item, unit: value }
  })
}

function handleAddMaterial() {
  editableBom.value = [
    ...editableBom.value,
    {
      material: '',
      code: '',
      unit: unitOptions.value[0] ?? '个',
      required: 1,
      key: `new-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    },
  ]
}

function handleDeleteMaterial(key: string) {
  editableBom.value = editableBom.value.filter((item) => item.key !== key)
}

function handleCreateNewBOM() {
  if (!selectedCode.value) return
  const bomId = sanitizeBomId(newBomId.value)
  if (!bomId) {
    saveMessage.value = { type: 'error', text: '请输入有效的 BOM ID。' }
    return
  }
  if (currentProductBOMs.value[bomId]) {
    saveMessage.value = { type: 'error', text: `BOM ID ${bomId} 已存在。` }
    return
  }
  const nextMap: MultiBomMap = {
    ...multiBomMap.value,
    [selectedCode.value]: {
      ...currentProductBOMs.value,
      [bomId]: { name: '新的物料清单', materials: [] },
    },
  }
  persistBomMap(nextMap)
  selectedBomId.value = bomId
  editingBomName.value = '新的物料清单'
  editableBom.value = []
  newBomId.value = ''
  saveMessage.value = { type: 'success', text: `已创建 BOM 版本 ${bomId}，请添加物料。` }
}

function handleSaveBOM() {
  if (!selectedCode.value || !selectedBomId.value) {
    saveMessage.value = { type: 'error', text: '请选择成品和 BOM 版本。' }
    return
  }
  const cleaned = editableBom.value
    .filter((item) => item.code && item.required > 0)
    .map<BomMaterial>((item) => ({
      material: item.material.trim(),
      code: item.code.trim(),
      unit: item.unit.trim(),
      required: Number(item.required),
    }))
  if (!cleaned.length) {
    saveMessage.value = { type: 'error', text: 'BOM 中没有有效的物料项。' }
    return
  }
  const nextMap: MultiBomMap = {
    ...multiBomMap.value,
    [selectedCode.value]: {
      ...currentProductBOMs.value,
      [selectedBomId.value]: {
        name: editingBomName.value.trim() || selectedBomId.value,
        materials: cleaned,
      },
    },
  }
  persistBomMap(nextMap)
  setDefaultBom(selectedCode.value, selectedBomId.value)
  saveMessage.value = {
    type: 'success',
    text: `BOM 版本 ${selectedBomId.value} (共 ${cleaned.length} 项) 保存成功。`,
  }
}

function handleDeleteBOMVersion() {
  if (!selectedCode.value || !selectedBomId.value) return
  const ok = window.confirm(`确认删除 BOM 版本 ${selectedBomId.value} 吗？该操作不可恢复。`)
  if (!ok) return
  const deletedId = selectedBomId.value
  const next = { ...currentProductBOMs.value }
  delete next[selectedBomId.value]
  const updatedMap = { ...multiBomMap.value }
  if (Object.keys(next).length) {
    updatedMap[selectedCode.value] = next
  } else {
    delete updatedMap[selectedCode.value]
  }
  persistBomMap(updatedMap)
  const currentDefault = defaultBomMap.value[selectedCode.value]
  if (currentDefault === deletedId) {
    const fallbackDefault = Object.keys(next)[0] ?? null
    setDefaultBom(selectedCode.value, fallbackDefault)
  }
  const fallback = Object.keys(next)[0] ?? null
  selectedBomId.value = fallback
  saveMessage.value = { type: 'success', text: 'BOM 版本已删除。' }
}
</script>

<style scoped>
.bom-page {
  min-height: 100vh;
  background: #f3f4f6;
  padding: 32px 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.bom-header {
  background: #fff;
  border-radius: 24px;
  padding: 24px;
  box-shadow: 0 20px 45px rgba(15, 23, 42, 0.08);
  display: flex;
  gap: 16px;
  align-items: center;
  border: 1px solid #fee2e2;
}

.bom-header h1 {
  margin: 0 0 6px;
  font-size: 26px;
  color: #b91c1c;
}

.bom-header p {
  margin: 0;
  color: #6b7280;
}

.header-icon {
  width: 56px;
  height: 56px;
  border-radius: 18px;
  background: #fee2e2;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-icon .icon {
  width: 28px;
  height: 28px;
  color: #dc2626;
}

.bom-layout {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

@media (min-width: 1024px) {
  .bom-layout {
    flex-direction: row;
    align-items: flex-start;
  }
}

.product-panel {
  width: 100%;
  background: #fff;
  border-radius: 24px;
  padding: 24px;
  border: 1px solid #e4e4e7;
  box-shadow: 0 12px 35px rgba(15, 23, 42, 0.08);
}

@media (min-width: 1024px) {
  .product-panel {
    width: 28%;
  }
}

.panel-title {
  display: flex;
  gap: 14px;
  align-items: center;
  margin-bottom: 16px;
}

.panel-title h3 {
  margin: 0;
  font-size: 20px;
  color: #1f2937;
}

.panel-title span {
  font-size: 12px;
  color: #9ca3af;
}

.panel-title .icon {
  width: 36px;
  height: 36px;
  color: #4f46e5;
}

.search-field {
  position: relative;
  display: flex;
  align-items: center;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  padding: 0 12px;
  margin-bottom: 18px;
}

.search-field input {
  border: none;
  flex: 1;
  height: 40px;
  padding-left: 30px;
  font-size: 14px;
  outline: none;
}

.search-field .search-icon {
  position: absolute;
  left: 12px;
  width: 18px;
  height: 18px;
  color: #9ca3af;
}

.product-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 65vh;
  overflow-y: auto;
  padding-right: 6px;
}

.product-empty {
  margin-top: 16px;
  color: #94a3b8;
  text-align: center;
  font-size: 14px;
}

.product-card {
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 14px;
  text-align: left;
  background: #fff;
  transition: all 0.2s ease;
}

.product-card.is-active {
  border-color: #4f46e5;
  background: #eef2ff;
  box-shadow: 0 12px 24px rgba(79, 70, 229, 0.2);
}

.product-card__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.product-card .code {
  font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, monospace;
  font-size: 14px;
  color: #4338ca;
}

.product-card p {
  margin: 0;
  font-size: 13px;
  color: #6b7280;
}

.product-card .badge {
  width: 16px;
  height: 16px;
  color: #16a34a;
}

.bom-panel {
  flex: 1;
  background: #fff;
  border-radius: 24px;
  padding: 0;
  border: 1px solid #fee2e2;
  box-shadow: 0 18px 45px rgba(220, 38, 38, 0.08);
  min-height: 400px;
}

.bom-panel__content {
  display: flex;
  flex-direction: column;
}

@media (min-width: 1024px) {
  .bom-panel__content {
    flex-direction: row;
  }
}

.version-panel {
  width: 100%;
  border-right: 1px solid #f3f4f6;
  padding: 24px;
  background: #fff8f5;
}

@media (min-width: 1024px) {
  .version-panel {
    width: 35%;
  }
}

.section-header {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.section-header h4 {
  margin: 0;
  font-size: 18px;
  color: #b91c1c;
}

.section-header span {
  font-size: 12px;
  color: #9ca3af;
}

.section-header .icon {
  color: #dc2626;
}

.version-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 240px;
  overflow-y: auto;
  margin-bottom: 20px;
  padding-right: 6px;
}

.version-card {
  width: 100%;
  text-align: left;
  border: 1px solid #fde7e7;
  background: #fff;
  border-radius: 16px;
  padding: 10px 12px;
}

.version-card strong {
  display: block;
  font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, monospace;
  color: #991b1b;
}

.version-card span {
  display: block;
  font-size: 12px;
  color: #6b7280;
}

.version-card.is-active {
  background: #fee2e2;
  border-color: #dc2626;
  box-shadow: 0 10px 20px rgba(220, 38, 38, 0.15);
}

.version-empty {
  font-size: 13px;
  color: #9ca3af;
}

.new-version label {
  font-weight: 600;
  color: #b91c1c;
}

.new-version input {
  width: 100%;
  border: 1px solid #fbcfe8;
  border-radius: 14px;
  height: 40px;
  padding: 0 12px;
  margin: 10px 0;
}

.editor-panel {
  flex: 1;
  padding: 24px;
}

.editor__header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.editor__header h3 {
  margin: 0;
  display: flex;
  gap: 8px;
  align-items: center;
  font-size: 22px;
}

.editor__header p {
  margin: 6px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.editor__header .icon {
  color: #dc2626;
}

.editor__header code {
  background: #fee2e2;
  border-radius: 6px;
  padding: 2px 6px;
  color: #991b1b;
}

.editor__header .muted {
  color: #9ca3af;
  font-weight: 400;
}

.field {
  display: flex;
  flex-direction: column;
  margin: 18px 0;
  gap: 6px;
}

.field span {
  font-weight: 600;
}

.field input {
  border: 1px solid #e5e7eb;
  border-radius: 14px;
  height: 42px;
  padding: 0 14px;
}

.table-wrapper {
  border: 1px solid #f3f4f6;
  border-radius: 20px;
  overflow-x: auto;
  box-shadow: inset 0 0 0 1px #f7f7f7;
}

.table-wrapper table {
  width: 100%;
  border-collapse: collapse;
}

.table-wrapper th,
.table-wrapper td {
  padding: 14px;
  text-align: left;
}

.table-wrapper thead {
  background: #fef2f2;
  color: #b91c1c;
}

.table-wrapper select,
.table-wrapper input {
  width: 100%;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  height: 40px;
  padding: 0 12px;
}

.table-wrapper input[type='number'] {
  text-align: center;
}

.table-wrapper tbody tr:nth-child(even) {
  background: #fff5f5;
}

.table-wrapper .actions {
  width: 70px;
  text-align: center;
}

.table-wrapper .empty-row {
  text-align: center;
  color: #9ca3af;
}

.editor__actions {
  margin-top: 18px;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.btn-primary,
.btn-danger,
.ghost {
  border: none;
  border-radius: 14px;
  padding: 10px 16px;
  display: inline-flex;
  gap: 6px;
  align-items: center;
  font-weight: 600;
  cursor: pointer;
}

.btn-primary {
  background: linear-gradient(120deg, #dc2626, #b91c1c);
  color: #fff;
  box-shadow: 0 15px 20px rgba(220, 38, 38, 0.25);
}

.btn-primary:disabled {
  background: #e5e7eb;
  color: #9ca3af;
  box-shadow: none;
  cursor: not-allowed;
}

.btn-danger {
  background: rgba(248, 113, 113, 0.15);
  color: #b91c1c;
}

.ghost {
  background: transparent;
  color: #4f46e5;
  border: 1px solid rgba(79, 70, 229, 0.2);
}

.alert {
  margin: 12px 0;
  border-radius: 16px;
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.alert__content {
  display: flex;
  gap: 8px;
  align-items: center;
}

.alert.is-success {
  background: #ecfdf5;
  color: #047857;
  border: 1px solid #a7f3d0;
}

.alert.is-error {
  background: #fef2f2;
  color: #b91c1c;
  border: 1px solid #fecaca;
}

.alert__close {
  background: transparent;
  border: none;
  color: inherit;
  cursor: pointer;
}

.icon {
  width: 18px;
  height: 18px;
}

.empty-state {
  padding: 32px;
  text-align: center;
  color: #9ca3af;
  display: flex;
  flex-direction: column;
  gap: 14px;
  align-items: center;
  justify-content: center;
}

.empty-state .icon {
  width: 32px;
  height: 32px;
  color: #d1d5db;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
