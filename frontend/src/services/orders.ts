import http from './http'

export interface OrderItemPayload {
  product_id?: string | null
  product_name: string
  color?: string | null
  size?: string | null
  quantity?: number | null
  price?: number | null
  note?: string | null
  custom_field1?: string | null
  custom_field2?: string | null
  custom_field3?: string | null
}

export interface OrderCreatePayload {
  customer_id: string
  order_number?: string | null
  order_date?: string | null
  payment_method?: string | null
  order_status?: string
  payment_status?: 'paid' | 'unpaid'
  paid_amount?: number | null
  work_order?: string | null
  note?: string | null
  items: OrderItemPayload[]
}

export interface OrderItemResponse extends OrderItemPayload {
  item_id: string
  created_at: string
}

export interface OrderResponse {
  order_id: string
  order_number: string
  customer_id: string
  customer_name: string | null
  order_date: string
  payment_method: string | null
  order_status: string
  payment_status: 'paid' | 'unpaid'
  paid_amount: number
  total_amount: number
  work_order: string | null
  note: string | null
  created_at: string
  updated_at: string
  items: OrderItemResponse[]
}

export const ordersApi = {
  listOrders: () => http.get<OrderResponse[]>('/orders').then((res) => res.data),
  createOrder: (payload: OrderCreatePayload) => http.post<OrderResponse>('/orders', payload).then((res) => res.data),
  deleteOrder: (orderId: string) => http.delete(`/orders/${orderId}`),
  getNextOrderNumber: () => http.get<{ order_number: string }>('/orders/next-number').then((res) => res.data.order_number),
}
