import type { BomRequirement, Personnel, SalesOrder } from '../types/production'

export const initialSalesOrders: SalesOrder[] = [
  { id: 'SO-1001', orderNumber: 'SO-1001', customer: '宜家', productCode: 'T-02', productName: '实木餐桌', quantity: 45, neededBy: '2023-12-25', status: 'pending' },
  { id: 'SO-1002', orderNumber: 'SO-1002', customer: '红星', productCode: 'T-05', productName: '金属桌腿', quantity: 300, neededBy: '2023-12-20', status: 'pending' },
  { id: 'SO-1003', orderNumber: 'SO-1003', customer: '李先生', productCode: 'Y-01', productName: '实木餐椅', quantity: 10, neededBy: '2023-12-30', status: 'pending' },
  { id: 'SO-1004', orderNumber: 'SO-1004', customer: '电商A', productCode: 'L-10', productName: '皮革沙发', quantity: 15, neededBy: '2023-12-15', status: 'pending' },
  { id: 'SO-1005', orderNumber: 'SO-1005', customer: '内部补货', productCode: 'T-02', productName: '实木餐桌', quantity: 100, neededBy: '2024-01-10', status: 'pending' },
]

export const bomData: Record<string, BomRequirement[]> = {
  'T-02': [
    { material: '木材A级', unit: 'm³', required: 0.5 },
    { material: '螺丝M8', unit: '个', required: 16 },
    { material: '油漆Y-50', unit: 'L', required: 0.1 },
  ],
  'T-05': [
    { material: '钢管304', unit: 'm', required: 2 },
    { material: '焊接工时', unit: '小时', required: 0.15 },
  ],
  'Y-01': [
    { material: '木材B级', unit: 'm³', required: 0.1 },
    { material: '螺丝M8', unit: '个', required: 8 },
    { material: '皮革L-20', unit: 'm²', required: 0.2 },
  ],
  'L-10': [
    { material: '皮革L-50', unit: 'm²', required: 15 },
    { material: '海绵S-30', unit: 'm³', required: 1.2 },
    { material: '框架钢材', unit: 'kg', required: 20 },
  ],
}

export const availablePersonnel: Personnel[] = [
  { id: 'P001', name: '王师傅（木工）' },
  { id: 'P002', name: '李工（焊接）' },
  { id: 'P003', name: '张组长（装配）' },
  { id: 'P004', name: '赵经理（调度）' },
]
