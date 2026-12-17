/* =========================================================
   工具函数与校验规则（正则集中在这里，表单校验统一调用）
   ========================================================= */
var PT = window.PT || {};
window.PT = PT;

PT.money = function (n) {
  return '¥' + Math.round(Number(n) || 0).toLocaleString('zh-CN');
};

PT.distKm = function (a, b) {
  if (!a || !b) return 0;
  if (a === b) return 24;
  if (CITIES[a] === undefined || CITIES[b] === undefined) return 0;
  return Math.abs(CITIES[a] - CITIES[b]);
};

PT.todayStr = function () {
  var d = new Date();
  var p = function (n) { return String(n).padStart(2, '0'); };
  return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
};

PT.maskPhone = function (p) {
  return String(p || '').replace(/^(\d{3})\d{4}(\d{4})$/, '$1****$2');
};

/* 轻提示：用 jQuery 控制显隐 */
PT.toast = function (msg) {
  var $t = $('#toast');
  $t.text(msg).addClass('is-show');
  clearTimeout(PT._toastTimer);
  PT._toastTimer = setTimeout(function () { $t.removeClass('is-show'); }, 2600);
};

/* 表单校验规则：返回 true 表示通过 */
PT.valid = {
  name: function (v) { return String(v || '').trim().length >= 2; },
  phone: function (v) { return /^1[3-9]\d{9}$/.test(String(v || '').trim()); },
  weight: function (v) { var n = Number(v); return v !== '' && n >= 0.5 && n <= 90; },
  breed: function (v) { return String(v || '').trim().length > 0; },
  date: function (v) { return /^\d{4}-\d{2}-\d{2}$/.test(String(v || '')) && v >= PT.todayStr(); },
  password: function (v) { return /^[A-Za-z0-9_.@-]{6,20}$/.test(String(v || '')); },
  content: function (v) { return String(v || '').trim().length >= 5; },
  agree: function (v) { return !!v; }
};

/* 中文服务名 → 服务键；接口返回 service_key 时优先用它 */
PT.SERVICE_ALIAS = {
  '家庭寄养': 'foster', '寄养': 'foster',
  '健康档案': 'health', '宠物健康': 'health',
  '专车托运': 'ride', '宠物托运': 'ride',
  '上门喂养': 'feed', '门到门': 'escort', '接送': 'escort'
};

PT.serviceKeyOf = function (name, key) {
  if (key) return key;
  for (var i = 0; i < SERVICES.length; i++) {
    if (SERVICES[i].name === name) return SERVICES[i].key;
  }
  if (PT.SERVICE_ALIAS[name]) return PT.SERVICE_ALIAS[name];
  for (var a in PT.SERVICE_ALIAS) {
    if (name && String(name).indexOf(a) > -1) return PT.SERVICE_ALIAS[a];
  }
  return '';
};

PT.serverOrderToRecord = function (o) {
  return {
    id: o.id,
    pet: o.breed,
    weight: o.weight,
    from: o.from_city,
    to: o.to_city,
    serviceKey: PT.serviceKeyOf(o.service_name, o.service_key),
    service: o.service_name,
    date: o.date,
    status: o.status,
    price: o.price,
    owner: o.owner,
    phone: o.phone,
    vaccine: o.vaccine,
    note: o.note,
    priceText: o.price_text,
    timeline: o.timeline,
    nextStatus: o.next_status || []
  };
};

/* =========================================================
   登录校验：未登录时提示并带 redirect 跳登录页
   用法：if (!PT.requireLogin(this, '/price', '计算参考价')) return;
   ========================================================= */
PT.requireLogin = function (vm, redirect, action) {
  if (PT.auth.user) return true;
  PT.toast('请先登录后再' + (action || '继续操作'));
  vm.$router.push({ path: '/login', query: { redirect: redirect || vm.$route.path } });
  return false;
};

/* 状态 → 时间线节点下标 */
PT.timelineIndex = function (status) {
  if (status === '运输中' || status === '寄养中') return 2;
  var i = STATUS_ORDER.indexOf(status);
  return i < 0 ? 0 : i;
};
