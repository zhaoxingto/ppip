import http from './http'

export interface ProductionMaterialPayload {
  material: string
  unit: string
  total_required: number
}

export interface ProductionOrderCreatePayload {
  order_numbers: string[]
  total_quantity: number
  materials: ProductionMaterialPayload[]
  customer_summary?: string | null
  product_summary?: string | null
  analysis?: string | null
  personnel_id?: string | null
  personnel_name?: string | null
  scheduled_start?: string | null
  scheduled_end?: string | null
}

export interface ProductionMaterialResponse {
  material: string
  unit: string | null
  total_required: number
}

export interface ProductionOrderResponse {
  production_id: string
  wo_number: string
  status: string
  order_numbers: string[]
  total_quantity: number
  materials: ProductionMaterialResponse[]
  customer_summary: string | null
  product_summary: string | null
  analysis: string | null
  personnel_id: string | null
  personnel_name: string | null
  scheduled_start: string | null
  scheduled_end: string | null
  progress: number
  completed_pieces: number
  last_report_at: string | null
  progress_note: string | null
  created_at: string
  updated_at: string
}

export interface ProductionReceiptResponse {
  receipt_id: string
  receipt_number: string
  production_id: string
  wo_number: string
  status: string
  total_quantity: number
  product_summary: string | null
  receipt_date: string
  notes: string | null
  confirmed_at: string | null
  confirmed_by: string | null
  created_at: string
}

export interface ProductionProgressPayload {
  progress: number
  completed_pieces: number
  note: string
  complete: boolean
}

export interface ProductionProgressResponse {
  order: ProductionOrderResponse
  receipt?: ProductionReceiptResponse | null
}

export const productionApi = {
  listProductionOrders: () => http.get<ProductionOrderResponse[]>('/production/orders').then((res) => res.data),
  createProductionOrder: (payload: ProductionOrderCreatePayload) =>
    http.post<ProductionOrderResponse>('/production/orders', payload).then((res) => res.data),
  updateProductionProgress: (productionId: string, payload: ProductionProgressPayload) =>
    http.put<ProductionProgressResponse>(`/production/orders/${productionId}/progress`, payload).then((res) => res.data),
  listProductionReceipts: () => http.get<ProductionReceiptResponse[]>('/production/receipts').then((res) => res.data),
  confirmProductionReceipt: (receiptId: string) =>
    http.post<ProductionReceiptResponse>(`/production/receipts/${receiptId}/confirm`).then((res) => res.data),
}
