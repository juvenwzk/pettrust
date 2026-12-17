/* =========================================================
   全局组件：顶栏、页脚、页头、服务卡、状态徽章、计数器、报价面板
   ========================================================= */

/* ---------------- 顶栏 ---------------- */
Vue.component('pt-header', {
  data: function () {
    return {
      navOpen: false,
      subOpen: false,
      solid: false,
      auth: { user: PT.API.user, token: PT.API.token },
      services: SERVICES
    };
  },
  computed: {
    /* 首页把顶栏变成悬浮胶囊，其余页面保留深色吸顶栏 */
    heroMode: function () { return this.$route.path === '/'; }
  },
  template: `
  <header class="site-header" :class="{'is-hero': heroMode, 'is-solid': solid}">
    <div class="container nav-wrap">
      <router-link class="brand" to="/" aria-label="宠信 PetTrust 首页">
        <span class="brand-mark">
          <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <ellipse cx="7" cy="9" rx="2.1" ry="2.6"/><ellipse cx="12" cy="6.6" rx="2.1" ry="2.7"/>
            <ellipse cx="17" cy="9" rx="2.1" ry="2.6"/><ellipse cx="19.4" cy="13.4" rx="2" ry="2.2"/>
            <path d="M12 10.6c2.7 0 5 2.2 5 4.9 0 2-1.6 3.5-3.6 3.5-.9 0-1.3-.3-1.4-.3s-.5.3-1.4.3c-2 0-3.6-1.5-3.6-3.5 0-2.7 2.3-4.9 5-4.9z"/>
          </svg>
        </span>
        <span class="brand-text"><b>宠信</b><em>PETTRUST</em></span>
      </router-link>

      <nav aria-label="主导航">
        <ul class="main-nav" :class="{'is-open': navOpen}">
          <li><router-link to="/" exact-active-class="is-active">首页</router-link></li>
          <li><router-link to="/about" active-class="is-active">关于宠信</router-link></li>
          <li :class="{'is-open': subOpen}">
            <router-link to="/services" active-class="is-active"
                         @click.native="onServicesClick">服务项目<span class="caret">▾</span></router-link>
            <ul class="dropdown">
              <li v-for="s in services" :key="s.key">
                <router-link :to="'/services/' + s.key">{{ s.name }}</router-link>
              </li>
            </ul>
          </li>
          <li><router-link to="/price" active-class="is-active">价格查询</router-link></li>
          <li><router-link to="/order" active-class="is-active">在线预约</router-link></li>
          <li><router-link to="/records" active-class="is-active">托付记录</router-link></li>
          <li><router-link to="/contact" active-class="is-active">联系我们</router-link></li>
        </ul>
      </nav>

      <div class="nav-right">
        <span class="nav-phone">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
            <path d="M6.5 3.5h3l1.5 4-2 1.5a12 12 0 0 0 6 6l1.5-2 4 1.5v3c0 1.1-.9 2-2 2A16.5 16.5 0 0 1 4.5 5.5c0-1.1.9-2 2-2z"/>
          </svg>
          <span>400-826-1919</span>
        </span>

        <div class="nav-user" v-if="auth.user">
          <span class="who">
            <span class="dot">{{ auth.user.nickname ? auth.user.nickname.slice(0,1) : '宠' }}</span>
            <span class="name">{{ auth.user.nickname || auth.user.username }}</span>
          </span>
          <button class="btn btn--ghost-line btn--sm" type="button" @click="logout">退出</button>
        </div>
        <div class="nav-user" v-else>
          <router-link class="btn btn--ghost-line btn--sm" to="/login">登录</router-link>
          <router-link class="btn btn--primary btn--sm nav-register" to="/register">注册</router-link>
        </div>

        <router-link class="hero-cta" to="/order">立即预约</router-link>

        <button class="nav-toggle" aria-label="展开菜单" :aria-expanded="navOpen ? 'true' : 'false'"
                @click="navOpen = !navOpen">
          <span></span><span></span><span></span>
        </button>
      </div>
    </div>
  </header>`,
  created: function () {
    PT.bus.$on('auth-changed', this.syncAuth);
  },
  mounted: function () {
    window.addEventListener('scroll', this.onScroll, { passive: true });
    this.onScroll();
  },
  beforeDestroy: function () {
    PT.bus.$off('auth-changed', this.syncAuth);
    window.removeEventListener('scroll', this.onScroll);
  },
  watch: {
    $route: function () {
      this.navOpen = false;
      this.subOpen = false;
      this.onScroll();
    }
  },
  methods: {
    onScroll: function () {
      this.solid = this.heroMode && window.scrollY > 40;
    },
    syncAuth: function () {
      this.auth = { user: PT.API.user || null, token: PT.API.token };
    },
    onServicesClick: function () {
      if (window.innerWidth <= 880) {
        this.subOpen = !this.subOpen;
      }
    },
    logout: function () {
      var self = this;
      var done = function () {
        PT.API.clearAuth();
        self.syncAuth();
        PT.toast('已退出登录');
        if (self.$route.path.indexOf('/records') === 0) self.$router.push('/records');
      };
      if (!PT.API.available) { done(); return; }
      PT.API.logout().then(done).catch(done);
    }
  }
});

/* ---------------- 页脚 ---------------- */
Vue.component('pt-footer', {
  data: function () {
    return { apiOk: false, apiText: '接口：检测中…' };
  },
  template: `
  <footer class="site-footer">
    <div class="container">
      <div class="foot-grid">
        <div>
          <div class="foot-brand">
            <span class="brand-mark">
              <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <ellipse cx="7" cy="9" rx="2.1" ry="2.6"/><ellipse cx="12" cy="6.6" rx="2.1" ry="2.7"/>
                <ellipse cx="17" cy="9" rx="2.1" ry="2.6"/><ellipse cx="19.4" cy="13.4" rx="2" ry="2.2"/>
                <path d="M12 10.6c2.7 0 5 2.2 5 4.9 0 2-1.6 3.5-3.6 3.5-.9 0-1.3-.3-1.4-.3s-.5.3-1.4.3c-2 0-3.6-1.5-3.6-3.5 0-2.7 2.3-4.9 5-4.9z"/>
              </svg>
            </span>
            <b>宠信 PETTRUST</b>
          </div>
          <p class="foot-about">专注宠物托运与托付服务，覆盖 46 座城市、328 家认证寄养家庭。言而有信，宠有所托。</p>
          <div class="foot-contact">
            <span>服务热线：400-826-1919</span>
            <span>总部：广州市天河区科韵路 16 号</span>
          </div>
        </div>
        <div class="foot-col">
          <h4>服务项目</h4>
          <router-link to="/services/ride">宠物专车托运</router-link>
          <router-link to="/services/foster">家庭式寄养</router-link>
          <router-link to="/services/feed">上门喂养</router-link>
          <router-link to="/services/escort">门到门接送</router-link>
        </div>
        <div class="foot-col">
          <h4>帮助中心</h4>
          <router-link to="/price">价格查询</router-link>
          <router-link to="/records">托付记录</router-link>
          <router-link to="/contact">常见问题</router-link>
          <router-link to="/order">在线预约</router-link>
        </div>
        <div class="foot-col">
          <h4>关于</h4>
          <router-link to="/about">公司简介</router-link>
          <router-link to="/about">团队与资质</router-link>
          <router-link to="/contact">联系我们</router-link>
          <router-link to="/login">账号登录</router-link>
        </div>
      </div>
      <div class="foot-bottom">
        <span>© 2026 宠信 PetTrust · 本站为课程作业演示页面，数据均为示例</span>
        <span class="api-state" :class="{'is-ok': apiOk}">
          <i class="api-dot"></i><span>{{ apiText }}</span>
        </span>
        <span>粤 ICP 备 0000000 号 · 演示用途，不作商业宣传</span>
      </div>
    </div>
  </footer>`,
  created: function () {
    var self = this;
    PT.bus.$on('api-state', function (info) {
      self.apiOk = !!info.ok;
      self.apiText = info.text;
    });
  }
});

/* ---------------- 内页页头 ---------------- */
Vue.component('pt-page-head', {
  props: { title: String, sub: String, crumb: { type: Array, default: function () { return []; } } },
  template: `
  <div class="page-head">
    <div class="container">
      <div class="crumb">
        <template v-for="(c, i) in crumb">
          <router-link :to="c.to" v-if="c.to">{{ c.label }}</router-link>
          <span v-else>{{ c.label }}</span>
          <span v-if="i < crumb.length - 1"> / </span>
        </template>
      </div>
      <h1>{{ title }}</h1>
      <p v-if="sub">{{ sub }}</p>
    </div>
  </div>`
});

/* ---------------- 服务卡 ---------------- */
Vue.component('pt-svc-card', {
  props: { svc: Object },
  computed: {
    icon: function () { return ICONS[this.svc.icon] || ''; }
  },
  template: `
  <router-link class="svc-card" :to="'/services/' + svc.key">
    <span class="svc-ico" v-html="icon"></span>
    <div class="svc-body">
      <h3>{{ svc.name }}</h3>
      <p>{{ svc.short }}</p>
      <span class="svc-more">了解详情</span>
    </div>
  </router-link>`
});

/* ---------------- 状态徽章 ---------------- */
Vue.component('pt-status', {
  props: { status: String },
  computed: {
    cls: function () { return 'pill pill--' + (STATUS_CLASS[this.status] || 'done'); }
  },
  template: `<span :class="cls">{{ status }}</span>`
});

/* ---------------- 数字计数 ---------------- */
Vue.component('pt-count', {
  props: { to: Number, decimal: { type: Number, default: 0 } },
  data: function () { return { val: 0, done: false }; },
  template: `<span>{{ decimal ? val.toFixed(decimal) : Math.round(val).toLocaleString('zh-CN') }}</span>`,
  methods: {
    run: function () {
      if (this.done) return;
      this.done = true;
      var self = this;
      var target = this.to;
      var start = performance.now();
      var step = function (now) {
        var p = Math.min(1, (now - start) / 1400);
        var eased = 1 - Math.pow(1 - p, 3);
        self.val = target * eased;
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }
  },
  mounted: function () { PT.bus.$on('counters-run', this.run); }
});

/* ---------------- 订单表格行 ---------------- */
Vue.component('pt-record-row', {
  props: { rec: Object, deletable: Boolean },
  template: `
  <tr>
    <td><code>{{ rec.id }}</code></td>
    <td><span>{{ rec.pet }} · {{ rec.weight }}kg</span></td>
    <td><span>{{ rec.service }}</span></td>
    <td><span>{{ rec.from }} → {{ rec.to }}</span></td>
    <td><span>{{ rec.date }}</span></td>
    <td><pt-status :status="rec.status"></pt-status></td>
    <td>
      <div class="row-actions">
        <router-link class="link" :to="'/record/' + rec.id">详情</router-link>
        <a v-if="deletable" class="link link--danger" href="javascript:;"
           @click="$emit('delete', rec)">删除</a>
      </div>
    </td>
  </tr>`
});

/* ---------------- 报价结果面板 ---------------- */
Vue.component('pt-quote-panel', {
  props: {
    result: Object,
    loading: Boolean,
    days: { type: Number, default: 0 }
  },
  computed: {
    total: function () {
      if (!this.result) return 0;
      return Number(this.result.total) || 0;
    }
  },
  template: `
  <div>
    <div v-if="loading" class="calc-empty">正在向服务端询价…</div>
    <div v-else-if="!result" class="calc-empty">选择服务并填写信息后，这里会显示费用明细。</div>
    <div v-else>
      <div class="result-head">
        <span>预估费用<span v-if="days > 1">（{{ days }} 天）</span></span>
        <span class="total" v-if="total > 0"><small>¥</small>{{ total.toLocaleString('zh-CN') }}</span>
        <span class="total" v-else style="font-size:26px">面议 / 免费</span>
      </div>
      <ul class="result-rows">
        <li v-for="(row, i) in result.rows" :key="i">
          <span>{{ row.label }}</span><b>{{ row.value }}</b>
        </li>
      </ul>
      <p class="result-note">{{ result.note }}</p>
      <p class="result-note" v-if="result.source" style="color:rgba(126,226,168,.8)">{{ result.source }}</p>
    </div>
  </div>`
});
