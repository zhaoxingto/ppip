<template>
  <transition name="fade">
    <div v-if="show" class="modal-mask" @click.self="close">
      <div class="modal-body">
        <header class="modal-header">
          <div>
            <h3>生成加工单</h3>
            <p>汇总物料需求、选择负责人员并确认排产。</p>
          </div>
          <button type="button" @click="close">×</button>
        </header>

        <div class="modal-content">
          <section class="modal-section modal-section--summary">
            <div>
              <strong>包含订单：</strong>
              <span>{{ orders.length }} 条</span>
            </div>
            <div>
              <strong>总产量：</strong>
              <span>{{ totalQuantity }} 件</span>
            </div>
            <div>
              <label>负责人员 *</label>
              <select v-model="selectedPersonnelId">
                <option value="" disabled>请选择负责人</option>
                <option v-for="person in personnel" :key="person.id" :value="person.id">
                  {{ person.name }}
                </option>
              </select>
            </div>
          </section>

          <section class="modal-section">
            <h4>包含的销售订单</h4>
            <ul class="order-list">
              <li v-for="order in orders" :key="order.id">
                <strong>{{ order.productName }}</strong>
                <span>{{ order.quantity }} 件 · 订单号 {{ order.orderNumber }}</span>
              </li>
            </ul>
          </section>

          <section class="modal-section modal-section--tip">
            <h4>排产提示</h4>
            <p>产品组成：{{ productSummary }}</p>
            <p>关键物料：{{ topMaterials.join('、') || '—' }}</p>
            <small>建议按不同产品批次排期，提前确认物料库存。</small>
          </section>

          <section class="modal-section">
            <div class="modal-section__header">
              <h4>物料汇总 (可编辑)</h4>
              <button type="button" class="secondary-btn" @click="addMaterial">添加物料</button>
            </div>
            <div class="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>物料名称</th>
                    <th>总需求量</th>
                    <th>单位</th>
                    <th style="width: 60px">操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!editableMaterials.length">
                    <td class="empty-cell" colspan="4">此产品暂无 BOM 数据。</td>
                  </tr>
                  <tr v-for="item in editableMaterials" :key="item.id">
                    <td>
                      <input v-model="item.material" placeholder="物料名称" />
                    </td>
                    <td>
                      <input v-model="item.totalRequired" type="number" min="0" step="0.01" />
                    </td>
                    <td>
                      <input v-model="item.unit" placeholder="单位" />
                    </td>
                    <td>
                      <button type="button" class="link danger" @click="removeMaterial(item.id)">移除</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </div>

        <footer class="modal-footer">
          <button type="button" class="inventory-btn inventory-btn--ghost" @click="close">取消</button>
          <button
            type="button"
            class="inventory-btn inventory-btn--primary"
            :disabled="!canSubmit"
            @click="handleConfirm"
          >
            确认生成加工单
          </button>
        </footer>
      </div>
    </div>
  </transition>
</template>

<script setup lang="ts">
import { computed, reactive, watch } from 'vue'
import type { BomRequirement, Personnel, SalesOrder } from '../../types/production'

interface EditableMaterial {
  id: string
  material: string
  unit: string
  totalRequired: string
}

const props = defineProps<{
  show: boolean
  orders: SalesOrder[]
  bomMap: Record<string, BomRequirement[]>
  personnel: Personnel[]
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'confirm', payload: { totalQuantity: number; materials: EditableMaterial[]; summary: string; personnel: Personnel; analysis: string }): void
}>()

const editableMaterials = reactive<EditableMaterial[]>([])
const selectedPersonnelId = reactive<{ value: string }>({ value: '' })

const totalQuantity = computed(() => props.orders.reduce((sum, order) => sum + order.quantity, 0))

const productSummary = computed(() =>
  props.orders
    .map((order) => `${order.productName} x${order.quantity}`)
    .join('；'),
)

const topMaterials = computed(() => editableMaterials.slice(0, 3).map((item) => `${item.material} (${item.totalRequired}${item.unit})`))

const canSubmit = computed(() => Boolean(selectedPersonnelId.value && editableMaterials.some((item) => item.material.trim() && Number(item.totalRequired) > 0)))

watch(
  () => props.orders,
  () => {
    rebuildMaterials()
  },
  { immediate: true },
)

function rebuildMaterials() {
  editableMaterials.splice(0)
  const map = new Map<string, { material: string; unit: string; totalRequired: number }>()
  props.orders.forEach((order) => {
    const bom = props.bomMap[order.productCode] ?? []
    bom.forEach((item) => {
      const key = `${item.material}-${item.unit}`
      if (!map.has(key)) {
        map.set(key, { material: item.material, unit: item.unit, totalRequired: 0 })
      }
      map.get(key)!.totalRequired += item.required * order.quantity
    })
  })
  let index = 0
  map.forEach((value) => {
    editableMaterials.push({
      id: `material-${index++}`,
      material: value.material,
      unit: value.unit,
      totalRequired: value.totalRequired.toFixed(2),
    })
  })
}

function close() {
  emit('close')
}

function addMaterial() {
  editableMaterials.push({
    id: `material-${Date.now()}`,
    material: '',
    unit: '',
    totalRequired: '0',
  })
}

function removeMaterial(id: string) {
  const index = editableMaterials.findIndex((item) => item.id === id)
  if (index >= 0) {
    editableMaterials.splice(index, 1)
  }
}

function handleConfirm() {
  const personnel = props.personnel.find((item) => item.id === selectedPersonnelId.value)
  if (!personnel) return
  const sanitized = editableMaterials
    .filter((item) => item.material.trim())
    .map((item, idx) => ({
      id: item.id || `material-${idx}`,
      material: item.material.trim(),
      unit: item.unit.trim() || '—',
      totalRequired: Number(item.totalRequired) || 0,
    }))
  emit('confirm', {
    totalQuantity: totalQuantity.value,
    materials: sanitized,
    summary: productSummary.value,
    personnel,
    analysis: `包含${props.orders.length} 个销售订单，建议流水线排产并重点关注物料准备。`,
  })
}
</script>

<style scoped>
.modal-mask {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  z-index: 1000;
}

.modal-body {
  width: min(1040px, 95vw);
  max-height: 95vh;
  background: #fff;
  border-radius: 24px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.modal-header {
  padding: 20px 28px;
  background: #eef2ff;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  margin: 0;
  font-size: 20px;
}

.modal-header p {
  margin: 4px 0 0;
  color: #6b7280;
}

.modal-header button {
  border: none;
  background: none;
  font-size: 24px;
  cursor: pointer;
  color: #6b7280;
}

.modal-content {
  flex: 1;
  overflow-y: auto;
  padding-bottom: 20px;
}

.modal-section {
  padding: 20px 28px;
  border-bottom: 1px solid #f3f4f6;
}

.modal-section--summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 16px;
  background: #f9fafb;
}

.modal-section--summary select {
  width: 100%;
  padding: 8px;
  border-radius: 8px;
  border: 1px solid #d1d5db;
}

.modal-section--tip {
  background: #f0f9ff;
}

.modal-section__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.order-list {
  list-style: none;
  padding: 0;
  margin: 12px 0 0;
  max-height: 120px;
  overflow: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.order-list li {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: #4b5563;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 10px 12px;
  border-bottom: 1px solid #eef1f7;
  font-size: 14px;
  text-align: left;
}

td input {
  width: 100%;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 8px;
}

.empty-cell {
  text-align: center;
  color: #9ca3af;
}

.modal-footer {
  padding: 20px 28px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  background: #fff;
}

.inventory-btn {
  border: none;
  border-radius: 999px;
  padding: 10px 20px;
  font-weight: 600;
  cursor: pointer;
}

.inventory-btn--primary {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
}

.inventory-btn--ghost {
  border: 1px solid #d1d5db;
  background: #fff;
  color: #374151;
}

.secondary-btn {
  border: none;
  background: #f97316;
  color: #fff;
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 13px;
  cursor: pointer;
}

.link.danger {
  background: none;
  border: none;
  color: #dc2626;
  cursor: pointer;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
