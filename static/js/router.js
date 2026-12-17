/* =========================================================
   路由表：11 个视图 + 404
   ========================================================= */
var NotFoundView = {
  template: `
  <div>
    <pt-page-head title="页面走丢了"
      sub="这个地址没有对应的页面，可能是旧链接或输错了路径。"
      :crumb="[{label:'首页', to:'/'}, {label:'404'}]"></pt-page-head>
    <section class="section">
      <div class="container" style="max-width:760px">
        <div class="panel">
          <h2 style="margin-bottom:12px">404 · Not Found</h2>
          <p class="hint">可以回到首页，或直接查看服务项目与价格。</p>
          <div class="form-actions" style="margin-top:20px">
            <router-link class="btn btn--primary" to="/">返回首页</router-link>
            <router-link class="btn btn--line" to="/services">服务项目</router-link>
          </div>
        </div>
      </div>
    </section>
  </div>`
};

var SITE_NAME = '宠信 PetTrust | 宠物托运与寄养';

var routes = [
  { path: '/', component: HomeView, meta: { title: '首页' } },
  { path: '/about', component: AboutView, meta: { title: '关于宠信' } },
  { path: '/services', component: ServicesView, meta: { title: '服务项目' } },
  { path: '/services/:key', component: ServicesView, meta: { title: '服务项目' } },
  { path: '/price', component: PriceView, meta: { title: '价格查询' } },
  { path: '/order', component: OrderView, meta: { title: '在线预约' } },
  { path: '/records', component: RecordsView, meta: { title: '托付记录' } },
  { path: '/record/:id', component: RecordView, meta: { title: '托付详情' } },
  { path: '/contact', component: ContactView, meta: { title: '联系我们' } },
  { path: '/login', component: LoginView, meta: { title: '登录' } },
  { path: '/register', component: RegisterView, meta: { title: '注册' } },
  { path: '*', component: NotFoundView, meta: { title: '页面未找到' } }
];

var router = new VueRouter({
  routes: routes,
  scrollBehavior: function (to, from, saved) {
    if (saved) return saved;
    if (to.hash) return { selector: to.hash, offset: { x: 0, y: 76 } };
    return { x: 0, y: 0 };
  }
});

router.afterEach(function (to) {
  var t = to.meta && to.meta.title;
  document.title = (t ? t + ' · ' : '') + SITE_NAME;
});
