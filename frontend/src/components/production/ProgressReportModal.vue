<template>
  <transition name="fade">
    <div v-if="show" class="modal-mask" @click.self="close">
      <div class="modal-body">
        <header>
          <h3>加工单进度反馈 · {{ order?.woId }}</h3>
          <button type="button" @click="close">×</button>
        </header>

        <div class="modal-content" v-if="order">
          <p class="summary">
            产品：{{ order.productSummary }} ｜ 总量：<strong>{{ order.totalQuantity }} 件</strong>
          </p>

          <label class="field-label">当前进度：{{ progress }}%</label>
          <input class="range" type="range" min="0" max="100" v-model.number="progress" />

          <div class="grid">
            <label>
              <span>已完成件数</span>
              <input type="number" min="0" :max="order.totalQuantity" v-model.number="completedPieces" />
            </label>
            <label>
              <span>备注</span>
              <textarea rows="2" v-model="note" placeholder="例如：等待喷漆，明日继续。" />
            </label>
          </div>

          <div v-if="isComplete" class="alert">
            <strong>提示：</strong> 完结后将自动生成入库单。
          </div>
        </div>

        <footer>
          <button type="button" class="inventory-btn inventory-btn--ghost" @click="close">取消</button>
          <button type="button" class="inventory-btn inventory-btn--primary" @click="handleSubmit">提交反馈</button>
        </footer>
      </div>
    </div>
  </transition>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { ProcessingOrder } from '../../types/production'

const props = defineProps<{
  show: boolean
  order: ProcessingOrder | null
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'submit', payload: { woId: string; progress: number; completedPieces: number; note: string; complete: boolean }): void
}>()

const progress = ref(0)
const completedPieces = ref(0)
const note = ref('')

const isComplete = computed(() => progress.value >= 100)

watch(
  () => props.order,
  (order) => {
    if (!order) return
    progress.value = order.progress
    completedPieces.value = order.completedPieces
    note.value = order.progressNote
  },
  { immediate: true },
)

watch(progress, (value) => {
  if (!props.order) return
  completedPieces.value = Math.round((value / 100) * props.order.totalQuantity)
})

watch(completedPieces, (value) => {
  if (!props.order) return
  const safeValue = Math.min(props.order.totalQuantity, Math.max(0, value))
  completedPieces.value = safeValue
  progress.value = props.order.totalQuantity > 0 ? Math.round((safeValue / props.order.totalQuantity) * 100) : 0
})

function close() {
  emit('close')
}

function handleSubmit() {
  if (!props.order) return
  emit('submit', {
    woId: props.order.woId,
    progress: progress.value,
    completedPieces: completedPieces.value,
    note: note.value,
    complete: isComplete.value,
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
  width: min(640px, 95vw);
  background: #fff;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

header {
  padding: 20px 24px;
  background: #fef3c7;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

header h3 {
  margin: 0;
  font-size: 18px;
}

header button {
  border: none;
  background: none;
  font-size: 24px;
  cursor: pointer;
}

.modal-content {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.summary {
  margin: 0;
  color: #374151;
}

.field-label {
  font-size: 14px;
  color: #374151;
}

.range {
  width: 100%;
}

.grid {
  display: grid;
  gap: 12px;
}

.grid label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: #4b5563;
}

input,
textarea {
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 8px;
}

.alert {
  background: #fee2e2;
  color: #b91c1c;
  padding: 10px 12px;
  border-radius: 10px;
  font-size: 13px;
}

footer {
  padding: 18px 24px;
  background: #f9fafb;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.inventory-btn {
  border: none;
  border-radius: 999px;
  padding: 10px 20px;
  font-weight: 600;
  cursor: pointer;
}

.inventory-btn--primary {
  background: linear-gradient(135deg, #f97316, #ea580c);
  color: #fff;
}

.inventory-btn--ghost {
  border: 1px solid #d1d5db;
  background: #fff;
  color: #374151;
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
