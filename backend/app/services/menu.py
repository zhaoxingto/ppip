from __future__ import annotations

from typing import List

from app.schemas import MenuItem


CORE_MENU = [
    MenuItem(name='dashboard', title='工作台', path='/', icon='home-outline'),
    MenuItem(name='orders', title='订单中心', path='/orders', icon='clipboard-outline'),
    MenuItem(
        name='purchase',
        title='生产管理',
        path='/purchase',
        icon='cart-outline',
        children=[
            MenuItem(name='production-bom', title='BOM 管理', path='/production/bom'),
            MenuItem(name='production-receipts', title='入库确认', path='/production/receipts'),
        ],
    ),
    MenuItem(name='inventory', title='库存管理', path='/inventory', icon='cube-outline'),
    MenuItem(name='reports', title='报表查看', path='/reports', icon='stats-chart-outline'),
]

COMPANY_ADMIN_EXTRA = [
    MenuItem(name='finance', title='财务管理', path='/finance', icon='cash-outline'),
    MenuItem(
        name='basic-settings',
        title='基础设置',
        path='/settings/basic',
        icon='settings-outline',
        children=[
            MenuItem(name='basic-settings-suppliers', title='供应商管理', path='/settings/basic/suppliers'),
            MenuItem(name='basic-settings-customers', title='客户管理', path='/settings/basic/customers'),
            MenuItem(name='basic-settings-terminal-customers', title='终端客户', path='/settings/basic/terminal-customers'),
            MenuItem(name='basic-settings-units', title='计量单位', path='/settings/basic/units'),
            MenuItem(name='basic-settings-warehouses', title='仓库管理', path='/settings/basic/warehouses'),
            MenuItem(name='basic-settings-accounts', title='资金账户', path='/settings/basic/accounts'),
        ],
    ),
    MenuItem(name='settings', title='公司设置', path='/settings', icon='settings-outline'),
]

SUPER_ADMIN_EXTRA = [
    MenuItem(
        name='admin-panel',
        title='后台管理',
        path='/admin',
        icon='shield-checkmark-outline',
        children=[
            MenuItem(name='admin-accounts', title='管理账号', path='/admin/accounts'),
            MenuItem(name='admin-companies', title='管理公司', path='/admin/companies'),
            MenuItem(name='admin-profile', title='资料', path='/admin/profile'),
            MenuItem(name='admin-reports', title='报表', path='/admin/reports'),
        ],
    ),
]

ROLE_MAP = {
    'super_admin': CORE_MENU + COMPANY_ADMIN_EXTRA + SUPER_ADMIN_EXTRA,
    'company_admin': CORE_MENU + COMPANY_ADMIN_EXTRA,
    'admin': CORE_MENU + COMPANY_ADMIN_EXTRA,  # 兼容旧数据中的管理员角色
    'user': CORE_MENU,
}


class MenuService:
    @staticmethod
    def get_menus_for_role(role: str) -> List[MenuItem]:
        menus = ROLE_MAP.get(role, ROLE_MAP['user'])
        return [menu.model_copy(deep=True) for menu in menus]
