<template>
  <transition name="fade">
    <div v-if="show" class="modal-mask" @click.self="close">
      <div class="modal-body">
        <header>
          <h3>入库单详情 · {{ receipt?.receiptId }}</h3>
          <button type="button" @click="close">×</button>
        </header>
        <div v-if="receipt" class="modal-content">
          <div class="grid">
            <p><strong>对应加工单：</strong> {{ receipt.woId }}</p>
            <p><strong>生成日期：</strong> {{ receipt.receiptDate }}</p>
            <p><strong>入库数量：</strong> {{ receipt.totalQuantity }} 件</p>
            <p><strong>状态：</strong> {{ receipt.status === 'confirmed' ? '已入库' : '待入库' }}</p>
          </div>
          <section>
            <h4>产品概要</h4>
            <p>{{ receipt.productSummary }}</p>
          </section>
          <section>
            <h4>系统记录</h4>
            <p>{{ receipt.notes }}</p>
          </section>
        </div>
        <footer>
          <button type="button" class="inventory-btn inventory-btn--primary" @click="close">关闭</button>
        </footer>
      </div>
    </div>
  </transition>
</template>

<script setup lang="ts">
import type { InventoryReceipt } from '../../types/production'

const props = defineProps<{
  show: boolean
  receipt: InventoryReceipt | null
}>()

const emit = defineEmits<{
  (e: 'close'): void
}>()

function close() {
  emit('close')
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
  width: min(540px, 95vw);
  background: #fff;
  border-radius: 20px;
  overflow: hidden;
}

header {
  padding: 18px 22px;
  background: #fee2e2;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

header button {
  border: none;
  background: none;
  font-size: 22px;
  cursor: pointer;
}

.modal-content {
  padding: 20px 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
  font-size: 14px;
  color: #374151;
}

section h4 {
  margin: 0 0 6px;
  color: #111827;
}

section p {
  margin: 0;
  color: #4b5563;
  font-size: 14px;
}

footer {
  padding: 16px 22px;
  background: #f9fafb;
  display: flex;
  justify-content: flex-end;
}

.inventory-btn {
  border: none;
  border-radius: 999px;
  padding: 10px 20px;
  font-weight: 600;
  cursor: pointer;
}

.inventory-btn--primary {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: #fff;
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
