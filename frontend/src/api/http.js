import axios from 'axios'

export const http = axios.create({
  baseURL: '',
  timeout: 10000
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('pt_token')
  if (token) {
    config.headers.Authorization = 'Bearer ' + token
  }
  return config
})

http.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const status = err.response && err.response.status
    const detail = err.response && err.response.data && err.response.data.detail
    let msg
    if (Array.isArray(detail)) {
      msg = (detail[0] && detail[0].msg) || '请检查表单填写'
    } else if (typeof detail === 'string') {
      msg = detail
    } else if (!err.response) {
      msg = '连不上后端服务，请先运行 一键启动.bat'
    } else {
      msg = '接口错误 HTTP ' + status
    }
    if (status === 401) {
      localStorage.removeItem('pt_token')
      localStorage.removeItem('pt_user')
      window.dispatchEvent(new CustomEvent('pt:auth-expired'))
    }
    return Promise.reject(new Error(msg))
  }
)