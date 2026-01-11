<template>
  <section class="panel panel--receipts">
    <header class="panel__title">
      <h2>入库单记录</h2>
      <p>加工完结后自动生成入库单，可点击查看详情。</p>
    </header>
    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>入库单号</th>
            <th>对应工单</th>
            <th>入库数量</th>
            <th>产品概要</th>
            <th>生成日期</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!receipts.length">
            <td class="empty-cell" colspan="5">暂无入库单。</td>
          </tr>
          <tr v-for="receipt in receipts" :key="receipt.receiptId">
            <td class="link-cell" @click="$emit('view', receipt)">{{ receipt.receiptId }}</td>
            <td>{{ receipt.woId }}</td>
            <td class="text-strong">{{ receipt.totalQuantity }} 件</td>
            <td class="truncate-cell" :title="receipt.productSummary">{{ receipt.productSummary }}</td>
            <td>{{ receipt.receiptDate }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { InventoryReceipt } from '../../types/production'

defineProps<{
  receipts: InventoryReceipt[]
}>()

defineEmits<{
  (e: 'view', receipt: InventoryReceipt): void
}>()
</script>

<style scoped>
.panel {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.06);
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.panel__title h2 {
  margin: 0;
  font-size: 20px;
  color: #b91c1c;
}

.panel__title p {
  margin: 4px 0 0;
  color: #6b7280;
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
  padding: 12px 16px;
  border-bottom: 1px solid #eef1f7;
  font-size: 14px;
  text-align: left;
}

.empty-cell {
  text-align: center;
  color: #9ca3af;
}

.link-cell {
  color: #dc2626;
  font-weight: 600;
  cursor: pointer;
}

.text-strong {
  font-weight: 600;
  color: #dc2626;
}

.truncate-cell {
  max-width: 320px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
