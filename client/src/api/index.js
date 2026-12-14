/**
 * axios 实例与拦截器
 * - 请求拦截：自动附带 Authorization: Bearer <token>
 * - 响应拦截：统一解包 { code, message, data }，code !== 0 转为 reject
 * - 401 统一跳转登录页（清除本地凭据）
 */
import axios from 'axios';
import router from '../router';

const api = axios.create({ baseURL: '/api', timeout: 10000 });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('pt_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (resp) => {
    const body = resp.data;
    if (body && typeof body.code === 'number') {
      if (body.code === 0) return body.data;
      const err = new Error(body.message || '请求失败');
      err.code = body.code;
      return Promise.reject(err);
    }
    return body;
  },
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('pt_token');
      localStorage.removeItem('pt_user');
      router.push('/login');
    }
    return Promise.reject(error);
  }
);

export default api;
