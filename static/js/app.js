/* =========================================================
   应用入口：全局总线 / 状态 / 自定义指令 / 启动引导
   ========================================================= */
PT.bus = new Vue();

/* 登录态做成响应式，视图与顶栏同步刷新 */
PT.auth = new Vue({
  data: { user: PT.API.user || null, token: PT.API.token || '' }
});
PT.bus.$on('auth-changed', function () {
  PT.auth.user = PT.API.user || null;
  PT.auth.token = PT.API.token || '';
});

/* 订单与统计的共享状态 */
PT.store = new Vue({
  data: {
    records: [],
    apiOk: false,
    stats: { orders: 0, done: 0, messages: 0 }
  }
});

/* 演示数据补齐字段，保证与接口返回结构一致 */
function normalizeRecord(r) {
  if (!r.serviceKey) {
    var hit = SERVICES.filter(function (s) {
      return s.name.indexOf(r.service) > -1 || r.service.indexOf(s.name) > -1;
    })[0];
    r.serviceKey = hit ? hit.key : '';
  }
  if (!r.nextStatus) {
    if (r.status === '寄养中') r.nextStatus = ['已完成'];
    else {
      var i = STATUS_ORDER.indexOf(r.status);
      r.nextStatus = i > -1 && i < STATUS_ORDER.length - 1 ? [STATUS_ORDER[i + 1]] : [];
    }
  }
  if (!r.owner) r.owner = '';
  if (!r.phone) r.phone = '';
  if (!r.note) r.note = '';
  if (!r.vaccine) r.vaccine = '';
  return r;
}
PT.store.records = DEMO_RECORDS.map(normalizeRecord);

/* 滚动入场动画（原生 IntersectionObserver，不引入第三方库） */
Vue.directive('reveal', {
  inserted: function (el) {
    el.classList.add('reveal');
    var show = function () {
      if (el.classList.contains('in')) return;
      el.classList.add('in');
      PT.bus.$emit('counters-run');
    };
    /* 视口内（首屏）元素直接显示，避免长区块因阈值过高永远不出现 */
    if (el.getBoundingClientRect().top < window.innerHeight * 0.95) { show(); }
    if (!('IntersectionObserver' in window)) { show(); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { show(); io.unobserve(en.target); }
      });
    }, { threshold: 0.02, rootMargin: '0px 0px -40px 0px' });
    io.observe(el);
    el.__io = io;
  },
  unbind: function (el) {
    if (el.__io) { el.__io.disconnect(); el.__io = null; }
  }
});

/* 启动引导：健康检查 → 拉取订单 → 广播接口状态 */
PT.boot = function () {
  PT.API.health().then(function () {
    PT.API.available = true;
    PT.store.apiOk = true;
    PT.bus.$emit('api-state', { ok: true, text: '接口已连接 · FastAPI 服务运行中' });
    return PT.API.bootstrap(200);
  }).then(function (res) {
    if (!res) return;
    var rows = res.orders || res.records || [];
    if (rows.length) {
      PT.store.records = rows.map(PT.serverOrderToRecord).map(normalizeRecord);
    }
    if (res.stats) {
      PT.store.stats = Object.assign({}, PT.store.stats, res.stats);
    }
  }).catch(function () {
    PT.API.available = false;
    PT.store.apiOk = false;
    PT.bus.$emit('api-state', { ok: false, text: '演示模式 · 未连接后端，使用页面内置数据' });
  });
};

var app = new Vue({
  el: '#app',
  router: router,
  data: { ready: true },
  mounted: function () {
    PT.boot();
  }
});
