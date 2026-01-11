import http from './http'

export interface Supplier {
  supplier_id: string
  name: string
  code: string | null
  contact_name: string | null
  contact_phone: string | null
  email: string | null
  address: string | null
  note: string | null
  created_at: string
  updated_at: string
}

export interface Customer {
  customer_id: string
  name: string
  code: string | null
  contact_name: string | null
  contact_phone: string | null
  email: string | null
  address: string | null
  note: string | null
  created_at: string
  updated_at: string
}

export interface TerminalCustomer {
  terminal_customer_id: string
  customer_id: string
  name: string
  contact_name: string | null
  contact_phone: string | null
  address: string | null
  note: string | null
  created_at: string
  updated_at: string
}

export interface MeasureUnit {
  unit_id: string
  name: string
  symbol: string
  description: string | null
  created_at: string
  updated_at: string
}

export interface Warehouse {
  warehouse_id: string
  name: string
  code: string | null
  manager: string | null
  phone: string | null
  address: string | null
  note: string | null
  created_at: string
  updated_at: string
}

export interface FinanceAccount {
  account_id: string
  name: string
  code: string | null
  bank_name: string | null
  account_number: string | null
  note: string | null
  created_at: string
  updated_at: string
}

export type SupplierPayload = Omit<Supplier, 'supplier_id' | 'created_at' | 'updated_at'>
export type CustomerPayload = Omit<Customer, 'customer_id' | 'created_at' | 'updated_at'>
export interface TerminalCustomerPayload {
  customer_id: string
  name: string
  contact_name: string | null
  contact_phone: string | null
  address: string | null
  note: string | null
}
export interface TerminalCustomerUpdatePayload extends Omit<TerminalCustomerPayload, 'customer_id'> {
  customer_id?: string | null
}
export type MeasureUnitPayload = Omit<MeasureUnit, 'unit_id' | 'created_at' | 'updated_at'>
export type WarehousePayload = Omit<Warehouse, 'warehouse_id' | 'created_at' | 'updated_at'>
export type FinanceAccountPayload = Omit<FinanceAccount, 'account_id' | 'created_at' | 'updated_at'>
export interface FinishedProductSetting {
  product_id: string
  name: string
  size: string | null
  spec: string | null
  color: string | null
  cover_board: string | null
  trim: string | null
  lock_hole: string | null
  status: string | null
  price: number | null
  quantity: number | null
  created_at: string
  updated_at: string
}

export type ProductSetting = FinishedProductSetting

export interface RawMaterialSetting {
  material_id: string
  name: string
  code: string | null
  spec: string | null
  unit: string | null
  status: string | null
  price: number | null
  quantity: number | null
  remark: string | null
  created_at: string
  updated_at: string
}

export interface PaginatedResult<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

export type FinishedProductPayload = Omit<FinishedProductSetting, 'product_id' | 'created_at' | 'updated_at'>
export type RawMaterialPayload = Omit<RawMaterialSetting, 'material_id' | 'created_at' | 'updated_at'>

export interface PaginationQuery {
  page?: number
  pageSize?: number
  keyword?: string
}

export const basicSettingsApi = {
  // Suppliers
  listSuppliers: () => http.get<Supplier[]>('/settings/suppliers').then((res) => res.data),
  createSupplier: (payload: SupplierPayload) => http.post<Supplier>('/settings/suppliers', payload).then((res) => res.data),
  updateSupplier: (supplierId: string, payload: SupplierPayload) =>
    http.put<Supplier>(`/settings/suppliers/${supplierId}`, payload).then((res) => res.data),
  deleteSupplier: (supplierId: string) => http.delete(`/settings/suppliers/${supplierId}`),

  // Customers
  listCustomers: () => http.get<Customer[]>('/settings/customers').then((res) => res.data),
  createCustomer: (payload: CustomerPayload) => http.post<Customer>('/settings/customers', payload).then((res) => res.data),
  updateCustomer: (customerId: string, payload: CustomerPayload) =>
    http.put<Customer>(`/settings/customers/${customerId}`, payload).then((res) => res.data),
  deleteCustomer: (customerId: string) => http.delete(`/settings/customers/${customerId}`),

  // Terminal customers
  listTerminalCustomers: (params?: { customerId?: string }) => {
    const query = params?.customerId ? { customer_id: params.customerId } : undefined
    return http.get<TerminalCustomer[]>('/settings/terminal-customers', { params: query }).then((res) => res.data)
  },
  createTerminalCustomer: (payload: TerminalCustomerPayload) =>
    http.post<TerminalCustomer>('/settings/terminal-customers', payload).then((res) => res.data),
  updateTerminalCustomer: (terminalCustomerId: string, payload: TerminalCustomerUpdatePayload) =>
    http.put<TerminalCustomer>(`/settings/terminal-customers/${terminalCustomerId}`, payload).then((res) => res.data),
  deleteTerminalCustomer: (terminalCustomerId: string) => http.delete(`/settings/terminal-customers/${terminalCustomerId}`),

  // Units
  listUnits: () => http.get<MeasureUnit[]>('/settings/units').then((res) => res.data),
  createUnit: (payload: MeasureUnitPayload) => http.post<MeasureUnit>('/settings/units', payload).then((res) => res.data),
  updateUnit: (unitId: string, payload: MeasureUnitPayload) =>
    http.put<MeasureUnit>(`/settings/units/${unitId}`, payload).then((res) => res.data),
  deleteUnit: (unitId: string) => http.delete(`/settings/units/${unitId}`),

  // Warehouses
  listWarehouses: () => http.get<Warehouse[]>('/settings/warehouses').then((res) => res.data),
  createWarehouse: (payload: WarehousePayload) => http.post<Warehouse>('/settings/warehouses', payload).then((res) => res.data),
  updateWarehouse: (warehouseId: string, payload: WarehousePayload) =>
    http.put<Warehouse>(`/settings/warehouses/${warehouseId}`, payload).then((res) => res.data),
  deleteWarehouse: (warehouseId: string) => http.delete(`/settings/warehouses/${warehouseId}`),

  // Finance accounts
  listAccounts: () => http.get<FinanceAccount[]>('/settings/accounts').then((res) => res.data),
  createAccount: (payload: FinanceAccountPayload) => http.post<FinanceAccount>('/settings/accounts', payload).then((res) => res.data),
  updateAccount: (accountId: string, payload: FinanceAccountPayload) =>
    http.put<FinanceAccount>(`/settings/accounts/${accountId}`, payload).then((res) => res.data),
  deleteAccount: (accountId: string) => http.delete(`/settings/accounts/${accountId}`),

  // Finished products
  listFinishedProducts: (params: PaginationQuery = {}) => {
    const query = {
      page: params.page,
      page_size: params.pageSize,
      keyword: params.keyword,
    }
    return http
      .get<PaginatedResult<FinishedProductSetting>>('/settings/finished-products', { params: query })
      .then((res) => res.data)
  },
  createFinishedProduct: (payload: FinishedProductPayload) =>
    http.post<FinishedProductSetting>('/settings/finished-products', payload).then((res) => res.data),
  updateFinishedProduct: (productId: string, payload: FinishedProductPayload) =>
    http.put<FinishedProductSetting>(`/settings/finished-products/${productId}`, payload).then((res) => res.data),
  deleteFinishedProduct: (productId: string) => http.delete(`/settings/finished-products/${productId}`),

  // Simple helpers for modules that just need all products
  listProducts: (params: { keyword?: string; pageSize?: number } = {}) => {
    const size = Math.min(params.pageSize ?? 200, 200)
    const query = {
      keyword: params.keyword,
      page: 1,
      page_size: size,
    }
    return http
      .get<PaginatedResult<FinishedProductSetting>>('/settings/finished-products', { params: query })
      .then((res) => res.data.items)
  },

  listRawMaterialOptions: (params: { keyword?: string; pageSize?: number } = {}) => {
    const size = Math.min(params.pageSize ?? 200, 200)
    const query = {
      keyword: params.keyword,
      page: 1,
      page_size: size,
    }
    return http
      .get<PaginatedResult<RawMaterialSetting>>('/settings/raw-materials', { params: query })
      .then((res) => res.data.items)
  },

  // Raw materials
  listRawMaterials: (params: PaginationQuery = {}) => {
    const query = {
      page: params.page,
      page_size: params.pageSize,
      keyword: params.keyword,
    }
    return http
      .get<PaginatedResult<RawMaterialSetting>>('/settings/raw-materials', { params: query })
      .then((res) => res.data)
  },
  createRawMaterial: (payload: RawMaterialPayload) =>
    http.post<RawMaterialSetting>('/settings/raw-materials', payload).then((res) => res.data),
  updateRawMaterial: (materialId: string, payload: RawMaterialPayload) =>
    http.put<RawMaterialSetting>(`/settings/raw-materials/${materialId}`, payload).then((res) => res.data),
  deleteRawMaterial: (materialId: string) => http.delete(`/settings/raw-materials/${materialId}`),
}
