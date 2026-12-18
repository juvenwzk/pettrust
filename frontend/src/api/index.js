import { http } from './http'

export const api = {
  /* 公共接口 */
  health: () => http.get('/api/health'),
  bootstrap: (limit = 8) => http.get('/api/bootstrap', { params: { limit } }),
  stats: () => http.get('/api/stats'),
  quote: (payload) => http.post('/api/quote', payload),
  message: (payload) => http.post('/api/messages', payload),

  /* 订单 */
  orders: (params) => http.get('/api/orders', { params }),
  order: (id) => http.get('/api/orders/' + encodeURIComponent(id)),
  createOrder: (payload) => http.post('/api/orders', payload),
  deleteOrder: (id) => http.delete('/api/orders/' + encodeURIComponent(id)),
  patchStatus: (id, status) => http.patch('/api/orders/' + encodeURIComponent(id) + '/status', { status }),
  cancelOrder: (id) => http.post('/api/orders/' + encodeURIComponent(id) + '/cancel'),

  /* 账号 */
  register: (payload) => http.post('/api/auth/register', payload),
  login: (payload) => http.post('/api/auth/login', payload),
  logout: () => http.post('/api/auth/logout', {}),
  me: () => http.get('/api/auth/me'),

  /* 调度后台 */
  adminMessages: (params) => http.get('/api/admin/messages', { params }),
  updateMessageStatus: (id, status) => http.patch('/api/admin/messages/' + id, { status }),
  deleteMessage: (id) => http.delete('/api/admin/messages/' + id)
}