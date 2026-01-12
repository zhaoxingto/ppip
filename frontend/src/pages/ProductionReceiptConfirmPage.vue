<template>
  <div class="receipt-confirm-page">
    <header class="page-header">
      <div>
        <h1>入库确认</h1>
        <p>核对加工完成的入库单，并确认入库。</p>
      </div>
      <div class="page-actions">
        <n-button quaternary circle @click="loadReceipts" :loading="loading">
          <template #icon>
            <div class="i-carbon-renew"></div>
          </template>
        </n-button>
      </div>
    </header>

    <section class="table-card">
      <div class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>入库单号</th>
              <th>对应工单</th>
              <th>数量</th>
              <th>产品摘要</th>
              <th>生成日期</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="!receipts.length">
              <td class="empty-cell" colspan="7">暂无入库单</td>
            </tr>
            <tr v-for="receipt in receipts" :key="receipt.receipt_id">
              <td class="text-strong">{{ receipt.receipt_number }}</td>
              <td>{{ receipt.wo_number }}</td>
              <td>{{ receipt.total_quantity }}</td>
              <td class="truncate-cell" :title="receipt.product_summary || ''">{{ receipt.product_summary || '—' }}</td>
              <td>{{ formatDate(receipt.receipt_date) }}</td>
              <td>
                <n-tag :type="receipt.status === 'confirmed' ? 'success' : 'warning'" size="small">
                  {{ receipt.status === 'confirmed' ? '已入库' : '待入库' }}
                </n-tag>
              </td>
              <td>
                <n-button
                  size="small"
                  type="primary"
                  :disabled="receipt.status === 'confirmed' || confirmingIds.includes(receipt.receipt_id)"
                  :loading="confirmingIds.includes(receipt.receipt_id)"
                  @click="confirmReceipt(receipt)"
                >
                  确认入库
                </n-button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { NButton, NTag, useMessage } from 'naive-ui'
import { productionApi, type ProductionReceiptResponse } from '../services/production'

const message = useMessage()
const receipts = ref<ProductionReceiptResponse[]>([])
const loading = ref(false)
const confirmingIds = ref<string[]>([])

function formatDate(value?: string | null) {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleDateString('zh-CN')
}

async function loadReceipts() {
  loading.value = true
  try {
    receipts.value = await productionApi.listProductionReceipts()
  } catch {
    message.error('加载入库单失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

async function confirmReceipt(receipt: ProductionReceiptResponse) {
  if (receipt.status === 'confirmed' || confirmingIds.value.includes(receipt.receipt_id)) return
  confirmingIds.value = [...confirmingIds.value, receipt.receipt_id]
  try {
    const updated = await productionApi.confirmProductionReceipt(receipt.receipt_id)
    receipts.value = receipts.value.map((item) => (item.receipt_id === updated.receipt_id ? updated : item))
    message.success(`入库单 ${updated.receipt_number} 已确认`)
  } catch (error: any) {
    message.error(error?.response?.data?.detail?.message?.zh ?? '入库确认失败')
  } finally {
    confirmingIds.value = confirmingIds.value.filter((id) => id !== receipt.receipt_id)
  }
}

onMounted(loadReceipts)
</script>

<style scoped>
.receipt-confirm-page {
  min-height: 100vh;
  padding: var(--spacing-xxl, 24px);
  background: var(--background-gray, #f4f6fb);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: var(--spacing-lg);
  padding-bottom: var(--spacing-lg);
  border-bottom: 1px solid var(--border-color);
  margin-bottom: var(--spacing-xl);
}

.page-header h1 {
  margin: 0;
  font-size: 28px;
  color: var(--text-primary);
}

.page-header p {
  margin: 6px 0 0;
  color: var(--text-secondary);
  font-size: 14px;
}

.page-actions {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.table-card {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.06);
  padding: 16px;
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
  text-align: left;
  font-size: 14px;
}

.text-strong {
  font-weight: 600;
  color: #111827;
}

.truncate-cell {
  max-width: 260px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.empty-cell {
  text-align: center;
  color: #9ca3af;
}
</style>
