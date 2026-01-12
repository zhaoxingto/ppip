export interface SalesOrder {
  id: string
  orderNumber: string
  customer: string
  productCode: string
  productName: string
  quantity: number
  neededBy: string
  status: 'pending' | 'processed'
}

export interface BomRequirement {
  material: string
  unit: string
  required: number
}

export interface Personnel {
  id: string
  name: string
}

export interface MaterialRequirement {
  id: string
  material: string
  unit: string
  totalRequired: number
}

export interface ProcessingOrder {
  productionId: string
  woId: string
  orderIds: string[]
  totalQuantity: number
  materials: MaterialRequirement[]
  customerSummary: string
  productSummary: string
  creationDate: string
  scheduledStart: string
  scheduledEnd: string
  status: 'pending' | 'in-progress' | 'completed'
  analysis: string
  personnel?: Personnel
  progress: number
  completedPieces: number
  lastReportDate: string
  progressNote: string
}

export interface InventoryReceipt {
  receiptId: string
  woId: string
  totalQuantity: number
  productSummary: string
  receiptDate: string
  notes: string
  status: 'pending' | 'confirmed'
}
