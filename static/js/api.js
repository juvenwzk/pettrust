/* =========================================================
   接口层：统一用 jQuery.ajax 调 FastAPI（AJAX 加分项）
   同源访问用相对路径；直接用 file:// 打开时连本机 8000 端口。
   ========================================================= */
PT.API = {
  base: location.protocol === 'file:' ? 'http://127.0.0.1:8000' : '',
  available: false,
  token: localStorage.getItem('pt_token') || '',
  user: (function () {
    try { return JSON.parse(localStorage.getItem('pt_user') || 'null'); } catch (e) { return null; }
  })(),

  headers: function () {
    return this.token ? { Authorization: 'Bearer ' + this.token } : {};
  },

  /* 统一请求：返回 Promise，失败时抛出带中文 detail 的 Error */
  request: function (method, path, data) {
    var self = this;
    return new Promise(function (resolve, reject) {
      $.ajax({
        url: self.base + path,
        method: method,
        dataType: 'json',
        contentType: 'application/json; charset=utf-8',
        data: data === undefined ? undefined : JSON.stringify(data),
        headers: self.headers(),
        timeout: 8000
      }).done(function (res) {
        resolve(res);
      }).fail(function (xhr) {
        var detail = xhr.responseJSON && xhr.responseJSON.detail;
        var msg;
        if ($.isArray(detail)) {
          msg = (detail[0] && detail[0].msg) || '请检查表单填写';
        } else if (typeof detail === 'string') {
          msg = detail;
        } else if (xhr.status === 0) {
          msg = '连不上后端服务，请先运行 一键启动.bat';
        } else {
          msg = '接口错误 HTTP ' + xhr.status;
        }
        if (xhr.status === 401) self.clearAuth();
        reject(new Error(msg));
      });
    });
  },

  get: function (p) { return this.request('GET', p); },
  post: function (p, d) { return this.request('POST', p, d); },
  patch: function (p, d) { return this.request('PATCH', p, d); },
  del: function (p) { return this.request('DELETE', p); },

  /* ---------- 业务接口 ---------- */
  health: function () { return this.get('/api/health'); },
  bootstrap: function (limit) { return this.get('/api/bootstrap?limit=' + (limit || 50)); },
  quote: function (payload) { return this.post('/api/quote', payload); },
  orders: function (query) {
    var qs = $.param({ service: query.service || '', keyword: query.keyword || '', limit: query.limit || 100 });
    return this.get('/api/orders?' + qs);
  },
  order: function (id) { return this.get('/api/orders/' + encodeURIComponent(id)); },
  createOrder: function (payload) { return this.post('/api/orders', payload); },
  deleteOrder: function (id) { return this.del('/api/orders/' + encodeURIComponent(id)); },
  patchStatus: function (id, status) { return this.patch('/api/orders/' + encodeURIComponent(id) + '/status', { status: status }); },
  message: function (payload) { return this.post('/api/messages', payload); },

  /* ---------- 账号 ---------- */
  register: function (payload) { return this.post('/api/auth/register', payload); },
  login: function (payload) { return this.post('/api/auth/login', payload); },
  logout: function () { return this.post('/api/auth/logout', {}); },

  setAuth: function (token, user) {
    this.token = token || '';
    this.user = user || null;
    localStorage.setItem('pt_token', this.token);
    localStorage.setItem('pt_user', JSON.stringify(this.user));
    if (PT.bus) PT.bus.$emit('auth-changed');
  },

  clearAuth: function () {
    this.token = '';
    this.user = null;
    localStorage.removeItem('pt_token');
    localStorage.removeItem('pt_user');
    if (PT.bus) PT.bus.$emit('auth-changed');
  }
};
