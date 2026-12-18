/* 全局工具：金额、里程、手机号脱敏、校验规则、接口订单 → 页面记录结构 */
export function money(n) {
  return '¥' + Math.round(Number(n) || 0).toLocaleString('zh-CN')
}

export function maskPhone(p) {
  return String(p || '').replace(/^(\d{3})\d{4}(\d{4})$/, '$1****$2')
}

export function todayStr() {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate())
}

export const valid = {
  name: (v) => String(v || '').trim().length >= 2,
  phone: (v) => /^1[3-9]\d{9}$/.test(String(v || '').trim()),
  weight: (v) => {
    const n = Number(v)
    return v !== '' && n >= 0.5 && n <= 90
  },
  breed: (v) => String(v || '').trim().length > 0,
  date: (v) => /^\d{4}-\d{2}-\d{2}$/.test(String(v || '')) && v >= todayStr(),
  password: (v) => /^[A-Za-z0-9_.@-]{6,20}$/.test(String(v || '')),
  content: (v) => String(v || '').trim().length >= 5,
  agree: (v) => !!v
}

/* 中文服务名 → 服务键；接口返回 service_key 时优先用它 */
export const SERVICE_ALIAS = {
  家庭寄养: 'foster', 寄养: 'foster',
  健康档案: 'health', 宠物健康: 'health',
  专车托运: 'ride', 宠物托运: 'ride',
  上门喂养: 'feed', 门到门: 'escort', 接送: 'escort'
}

export function serviceKeyOf(name, key, services) {
  if (key) return key
  const list = services || []
  for (const s of list) {
    if (s.name === name) return s.key
  }
  if (SERVICE_ALIAS[name]) return SERVICE_ALIAS[name]
  for (const alias of Object.keys(SERVICE_ALIAS)) {
    if (name && String(name).indexOf(alias) > -1) return SERVICE_ALIAS[alias]
  }
  return ''
}

/* 后端 /api/orders 返回 → 页面统一记录结构 */
export function serverOrderToRecord(o, services) {
  return {
    id: o.id,
    pet: o.breed,
    petType: o.pet_type,
    weight: o.weight,
    from: o.from_city,
    to: o.to_city,
    serviceKey: serviceKeyOf(o.service_name, o.service_key, services),
    service: o.service_name,
    date: o.date,
    status: o.status,
    price: o.price,
    owner: o.owner,
    phone: o.phone,
    vaccine: o.vaccine,
    note: o.note,
    priceText: o.price_text,
    timeline: o.timeline || [],
    nextStatus: o.next_status || [],
    mine: !!o.mine,
    canCancel: !!o.can_cancel,
    canDelete: !!o.can_delete,
    logs: o.logs || [],
    createdAt: o.created_at
  }
}

/* 状态 → 时间线节点下标（已取消返回 -1） */
export function timelineIndex(status) {
  if (status === '运输中' || status === '寄养中') return 2
  if (status === '已送达') return 3
  if (status === '已完成') return 4
  if (status === '已接宠') return 1
  if (status === '已取消') return -1
  return 0
}