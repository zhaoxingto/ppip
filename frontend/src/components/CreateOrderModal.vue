<template>
  <div v-if="show" class="erp-modal-mask">
    <div class="erp-modal">
      <header class="erp-modal__header">
        <div class="erp-modal__header-content">
          <div class="erp-modal__header-icon">
            <ShoppingCart />
          </div>
          <div>
            <h3>新建销售订单</h3>
            <p>请填写客户信息与订购商品详情</p>
          </div>
        </div>
        <div class="erp-modal__header-meta">
          <div class="erp-order-number" :class="{ 'erp-order-number--loading': orderNumberLoading }">
            <span class="label">订单编号</span>
            <strong class="value">{{ orderNumber || '获取中…' }}</strong>
          </div>
          <button class="erp-modal__close" type="button" @click="handleClose">
            <X />
          </button>
        </div>
      </header>

      <form ref="formRef" class="erp-modal__body" @submit="handleCreateOrder">
        <section class="erp-modal-section">
          <h4><User />客户信息</h4>
          <div class="erp-form-grid">
            <label class="erp-form-field">
              <span>客户名称 *</span>
              <input
                name="customerName"
                ref="customerNameInput"
                :list="customerDatalistId"
                required
                type="text"
                placeholder="请选择或输入客户名称"
                autocomplete="off"
                @input="handleCustomerNameInput"
              />
              <datalist :id="customerDatalistId">
                <option
                  v-for="customer in customers"
                  :key="customer.customer_id"
                  :value="customer.name"
                >
                  {{ formatCustomerOption(customer) }}
                </option>
                <option v-if="!customers.length" disabled>暂无客户，请先在基础设置中创建</option>
              </datalist>
            </label>
            <label class="erp-form-field">
              <span>终端客户</span>
              <input ref="customerPhoneInput"   placeholder="终端客户" />
            </label>
            <label class="erp-form-field">
              <span>联系电话</span>
              <input ref="customerPhoneInput" name="phone" type="tel" placeholder="138xxxx..." />
            </label>
            <label class="erp-form-field">
              <span>收货地址</span>
              <input ref="customerAddressInput" name="address" type="text" placeholder="输入详细收货地址" />
            </label>
            <label class="erp-form-field">
              <span>下单日期 *</span>
              <input v-model="orderDate" name="orderDate" type="date" required />
            </label>
            <label class="erp-form-field">
              <span>工单编号</span>
              <input v-model="workOrder" name="workOrder" type="text" placeholder="填写工单编号" />
            </label>
          </div>
        </section>

        <section class="erp-modal-section">
          <header class="erp-modal-section__header">
            <h4><ShoppingCart />订购商品</h4>
            <button class="erp-btn erp-btn--ghost" type="button" @click="addRow">
              <Plus />
              添加一行
            </button>
          </header>
          <div class="erp-table-wrapper">
            <table class="erp-table erp-table--orders">
              <thead>
                <tr>
                  <th>序号</th>
                  <th>品名</th>
                  <th>颜色</th>
                  <th>位置</th>
                  <th>洞口尺寸(高*宽*厚)</th>
                  <th>包框尺寸(高*宽*厚)</th>
                  <th>门板</th>
                  <th>门板尺寸</th>
                  <th>套板</th>
                  <th>套线</th>
                  <th>锁孔</th>
                  <th>单价</th>
                  <th>数量</th>
                  <th>备注</th>
                  <th>小计</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(item, index) in orderItems" :key="item.id">
                  <td class="erp-text-center">#{{ index + 1 }}</td>
                  <td>
                    <select
                      v-model="item.pid"
                      class="erp-table-input erp-table-input--product"
                      :required="index === 0"
                      @change="handleProductChange(item)"
                    >
                      <option value="">-- 请选择商品 --</option>
                      <option v-for="product in products" :key="product.id" :value="product.id">
                        {{ product.name }} ({{ product.spec }})
                      </option>
                    </select>
                  </td>
                  <td><input v-model="item.color" class="erp-table-input erp-table-input--size2" type="text" placeholder="颜色" /></td>
                  <td><input v-model="item.position" class="erp-table-input erp-table-input--size4" type="text" placeholder="位置" /></td>
                  <td><input v-model="item.holeSize" class="erp-table-input erp-table-input--size" type="text" placeholder="示例：1200×2400" /></td>
                  <td><input v-model="item.frameSize" class="erp-table-input erp-table-input--size" type="text" placeholder="包框尺寸" /></td>
                  <td><input v-model="item.doorPanel" class="erp-table-input erp-table-input--size4" type="text" placeholder="门板" /></td>
                  <td><input v-model="item.doorPanelSize" class="erp-table-input erp-table-input--size4" type="text" placeholder="门板尺寸" /></td>
                  <td><input v-model="item.coverPanel" class="erp-table-input erp-table-input--size4" type="text" placeholder="套板" /></td>
                  <td><input v-model="item.trim" class="erp-table-input erp-table-input--size4" type="text" placeholder="套线" /></td>
                  <td><input v-model="item.lockHole" class="erp-table-input erp-table-input--size4" type="text" placeholder="锁孔" /></td>
                  <td class="erp-text-center">
                    <input v-model.number="item.price" class="erp-table-input erp-table-input--size4" type="number" min="0" step="0.01" placeholder="0.00" />
                  </td>
                  <td class="erp-text-center">
                    <input v-model.number="item.qty" :required="Boolean(item.pid)" class="erp-table-input erp-table-input--size4" min="1" type="number" placeholder="1" />
                  </td>
                  <td><input v-model="item.remark" class="erp-table-input erp-table-input--size" type="text" placeholder="备注" /></td>
                  <td class="erp-text-right">¥{{ getSubtotal(item).toLocaleString() }}</td>
                  <td class="erp-text-center">
                    <button class="erp-icon-btn" type="button" :disabled="orderItems.length === 1" @click="removeRow(item.id)">
                      <Trash2 />
                    </button>
                  </td>
                </tr>
              </tbody>
              <tfoot>
                <tr>
                  <td colspan="14" class="erp-text-right">订单总计:</td>
                  <td class="erp-text-right erp-total">¥{{ totalAmount.toLocaleString() }}</td>
                  <td />
                </tr>
              </tfoot>
            </table>
          </div>
        </section>

        <section class="erp-modal-section erp-modal-section--highlight">
          <div class="erp-modal-section__header">
            <h4><Banknote />结算与支付</h4>
          </div>
          <div class="erp-settlement">
            <div class="erp-settlement__main">
              <label class="erp-settlement__field">
                <span>支付方式</span>
                <select v-model="paymentMethod">
                  <option value="银行转账">银行转账</option>
                  <option value="微信/支付宝">微信/支付宝</option>
                  <option value="现金">现金</option>
                  <option value="货到付款">货到付款 (未付)</option>
                </select>
              </label>
              <label class="erp-settlement__field">
                <span>本次实付 / 定金</span>
                <div class="erp-settlement__input">
                  <span class="currency">¥</span>
                  <input v-model.number="paidAmount" name="paidAmount" type="number" min="0" :max="totalAmount" placeholder="0.00" />
                </div>
              </label>
            </div>
            <div class="erp-settlement__divider"></div>
            <div class="erp-settlement__side">
              <div class="erp-settlement__summary">
                <span class="label">剩余欠款 (待收)</span>
                <strong class="value">¥{{ remainingDebt.toLocaleString() }}</strong>
              </div>
            </div>
          </div>
        </section>

        <footer class="erp-modal__footer">
          <p class="erp-tip">
            <span>TIP</span>
            接单后，请及时前往"生产管理"进行排产
          </p>
          <div class="erp-modal__actions">
            <button class="erp-btn erp-btn--ghost" type="button" @click="handleClose">取消</button>
            <button class="erp-btn erp-btn--primary" type="submit" :disabled="submitDisabled">
              <CheckCircle2 />
              确认下单
            </button>
          </div>
        </footer>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Banknote, CheckCircle2, Plus, ShoppingCart, Trash2, User, X } from 'lucide-vue-next'
import { useMessage } from 'naive-ui'
import type { Customer } from '../services/basicSettings'
import type { Product } from '../types/miniErp'
import { ordersApi, type OrderResponse } from '../services/orders'

const emit = defineEmits<{
  close: []
  create: [order: OrderResponse]
}>()

const message = useMessage()

const formRef = ref<HTMLFormElement | null>(null)
const orderItems = ref<OrderRow[]>([])
const paidAmount = ref(0)
const orderDate = ref(currentDateInputValue())
const workOrder = ref('')
const paymentMethod = ref('银行转账')
const orderNumber = ref('')
const orderNumberLoading = ref(false)
const creating = ref(false)
const customerDatalistId = `customer-options-${Math.random().toString(36).slice(2, 8)}`
const customerNameInput = ref<HTMLInputElement | null>(null)
const customerPhoneInput = ref<HTMLInputElement | null>(null)
const customerAddressInput = ref<HTMLInputElement | null>(null)

interface OrderRow {
  id: number
  pid: string
  qty: number
  color: string
  position: string
  holeSize: string
  frameSize: string
  doorPanel: string
  doorPanelSize: string
  coverPanel: string
  trim: string
  lockHole: string
  remark: string
  price: number | null
}

const props = defineProps<{
  show: boolean
  products: Product[]
  customers: Customer[]
}>()

function currentDateInputValue() {
  return new Date().toISOString().split('T')[0]
}

function createOrderRow(): OrderRow {
  return {
    id: Date.now() + Math.floor(Math.random() * 1000),
    pid: '',
    qty: 1,
    color: '',
    position: '',
    holeSize: '',
    frameSize: '',
    doorPanel: '',
    doorPanelSize: '',
    coverPanel: '',
    trim: '',
    lockHole: '',
    remark: '',
    price: null,
  }
}

const totalAmount = computed(() => {
  return orderItems.value.reduce((sum, item) => {
    const unitPrice = getUnitPrice(item)
    const qty = Number.isFinite(item.qty) ? item.qty : 0
    return sum + unitPrice * Math.max(0, qty)
  }, 0)
})

const remainingDebt = computed(() => Math.max(0, totalAmount.value - paidAmount.value))
const submitDisabled = computed(
  () => orderNumberLoading.value || creating.value || !orderNumber.value || totalAmount.value === 0,
)

function getProduct(pid: string) {
  return props.products.find((product) => product.id === pid)
}

function getUnitPrice(item: OrderRow) {
  if (item.price != null && Number.isFinite(item.price)) {
    return Math.max(0, item.price)
  }
  const product = getProduct(item.pid)
  return product?.price ?? 0
}

function getSubtotal(item: OrderRow) {
  const qty = Number.isFinite(item.qty) ? item.qty : 0
  return getUnitPrice(item) * Math.max(0, qty)
}

function addRow() {
  orderItems.value.push(createOrderRow())
}

function removeRow(id: number) {
  if (orderItems.value.length === 1) return
  orderItems.value = orderItems.value.filter((item) => item.id !== id)
}

function resetForm() {
  orderItems.value = [createOrderRow()]
  paidAmount.value = 0
  orderDate.value = currentDateInputValue()
  workOrder.value = ''
  paymentMethod.value = '银行转账'
  formRef.value?.reset()
}

async function fetchOrderNumber() {
  orderNumberLoading.value = true
  try {
    const nextNumber = await ordersApi.getNextOrderNumber()
    orderNumber.value = String(nextNumber ?? '').trim()
    if (!orderNumber.value) {
      message.warning('获取订单编号失败，请稍后重试')
    }
  } catch {
    orderNumber.value = ''
    message.error('获取订单编号失败，请稍后重试')
  } finally {
    orderNumberLoading.value = false
  }
}

function handleProductChange(item: OrderRow) {
  const product = getProduct(item.pid)
  item.price = product?.price ?? null
}

function normalizeText(value: string) {
  const trimmed = value.trim()
  return trimmed.length > 0 ? trimmed : undefined
}

function formatCustomerOption(customer: Customer) {
  const parts = [customer.name]
  if (customer.code) {
    parts.push(`编号: ${customer.code}`)
  }
  if (customer.contact_name) {
    parts.push(`联系人: ${customer.contact_name}`)
  }
  if (customer.contact_phone) {
    parts.push(`电话: ${customer.contact_phone}`)
  }
  return parts.join(' | ')
}

function handleCustomerNameInput(event: Event) {
  const input = event.target as HTMLInputElement
  const value = input.value.trim()
  const matchedCustomer = props.customers.find((customer) => customer.name === value)
  if (matchedCustomer) {
    autofillCustomerContact(matchedCustomer)
  }
}

function autofillCustomerContact(customer: Customer) {
  if (customerPhoneInput.value) {
    customerPhoneInput.value.value = customer.contact_phone ?? ''
  }
  if (customerAddressInput.value) {
    customerAddressInput.value.value = customer.address ?? ''
  }
}

function handleClose() {
  resetForm()
  emit('close')
}

function buildSizeText(item: OrderRow) {
  const parts = []
  if (item.holeSize.trim()) {
    parts.push(`洞口:${item.holeSize.trim()}`)
  }
  if (item.frameSize.trim()) {
    parts.push(`包框:${item.frameSize.trim()}`)
  }
  if (item.doorPanelSize.trim()) {
    parts.push(`门板:${item.doorPanelSize.trim()}`)
  }
  return parts.length ? parts.join(' | ') : undefined
}

function buildNote(item: OrderRow) {
  const parts = []
  if (item.doorPanel.trim()) {
    parts.push(`门板:${item.doorPanel.trim()}`)
  }
  if (item.lockHole.trim()) {
    parts.push(`锁孔:${item.lockHole.trim()}`)
  }
  if (item.remark.trim()) {
    parts.push(item.remark.trim())
  }
  return parts.length ? parts.join('；') : undefined
}

async function handleCreateOrder(event: Event) {
  event.preventDefault()
  if (creating.value) {
    return
  }
  const form = event.target as HTMLFormElement
  const formData = new FormData(form)
  const customer = String(formData.get('customerName') ?? '').trim()
  if (!orderNumber.value) {
    message.warning('订单编号生成中，请稍后重试')
    return
  }

  const matchedCustomer = props.customers.find((item) => item.name === customer)
  if (!matchedCustomer) {
    message.error('请选择已存在的客户')
    return
  }

  const normalizedItems = orderItems.value
    .map((orderItem) => {
      const product = getProduct(orderItem.pid)
      const qty = Number(orderItem.qty)
      if (!product || !Number.isFinite(qty) || qty <= 0) return null
      return { product, orderItem, qty }
    })
    .filter((item): item is { product: Product; orderItem: OrderRow; qty: number } => Boolean(item))

  if (!normalizedItems.length) {
    message.warning('请至少填写一条有效商品行')
    return
  }

  const isoDate = orderDate.value ? new Date(`${orderDate.value}T00:00:00`).toISOString() : new Date().toISOString()
  const paymentStatus = paidAmount.value >= totalAmount.value ? 'paid' : 'unpaid'
  const payload = {
    customer_id: matchedCustomer.customer_id,
    order_number: orderNumber.value,
    order_date: isoDate,
    payment_method: paymentMethod.value,
    order_status: 'pending',
    payment_status: paymentStatus as 'paid' | 'unpaid',
    paid_amount: Math.max(0, Math.min(paidAmount.value, totalAmount.value)),
    work_order: normalizeText(workOrder.value),
    items: normalizedItems.map(({ product, orderItem, qty }) => {
      const productName = product.spec ? `${product.name} (${product.spec})` : product.name
      return {
        product_id: product.id,
        product_name: productName,
        color: normalizeText(orderItem.color),
        size: buildSizeText(orderItem),
        quantity: qty,
        price: getUnitPrice(orderItem),
        note: buildNote(orderItem),
        custom_field1: normalizeText(orderItem.position),
        custom_field2: normalizeText(orderItem.coverPanel),
        custom_field3: normalizeText(orderItem.trim),
      }
    }),
  }

  creating.value = true
  try {
    const createdOrder = await ordersApi.createOrder(payload)
    message.success('订单创建成功')
    emit('create', createdOrder)
    resetForm()
    fetchOrderNumber().catch(() => null)
  } catch (error) {
    const err = error as { response?: { data?: { detail?: string | { zh?: string } } } }
    const detail = err.response?.data?.detail
    if (typeof detail === 'object' && detail !== null) {
      message.error(detail.zh ?? '创建订单失败')
    } else if (typeof detail === 'string') {
      message.error(detail)
    } else {
      message.error('创建订单失败')
    }
  } finally {
    creating.value = false
  }
}

watch(
  () => props.show,
  (visible) => {
    if (visible) {
      resetForm()
      fetchOrderNumber().catch(() => null)
    } else {
      orderNumber.value = ''
    }
  },
  { immediate: true },
)

watch(
  () => props.customers,
  () => {
    const currentName = customerNameInput.value?.value.trim()
    if (!currentName) {
      return
    }
    const matchedCustomer = props.customers.find((customer) => customer.name === currentName)
    if (matchedCustomer) {
      autofillCustomerContact(matchedCustomer)
    }
  },
  { deep: true },
)
</script>
