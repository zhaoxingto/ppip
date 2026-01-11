export interface Material {
  id: string
  name: string
  spec: string
  unit: string
  stock: number
  price: number
}

export interface Product {
  id: string
  name: string
  spec: string
  unit: string
  stock: number
  price: number
  bom?: Record<string, number>
}

export interface OrderLine {
  pid: string
  qty: number
  color?: string
  position?: string
  holeSize?: string
  frameSize?: string
  doorPanel?: string
  doorPanelSize?: string
  coverPanel?: string
  trim?: string
  lockHole?: string
  remark?: string
  unitPrice?: number
}

export interface SalesOrder {
  id: string
  customer: string
  date: string
  total: number
  paid: number
  status: '待排产' | '生产中' | '待发货' | '已完成'
  items: OrderLine[]
}
