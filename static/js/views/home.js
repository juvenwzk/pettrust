/* =========================================================
   视图：首页
   ========================================================= */
var HomeView = {
  data: function () {
    return {
      heroShots: SLIDES.map(function (s) { return s.img; }),
      bgIndex: 0,
      bgTimer: null,
      services: SERVICES,
      flow: FLOW,
      reviews: REVIEWS,
      quick: { service: 'ride', from: '广州', to: '长沙', weight: 0 },
      cities: CITY_LIST,
      weights: WEIGHT_LABEL
    };
  },
  computed: {
    records: function () { return PT.store.records.slice(0, 8); },
    stats: function () {
      var s = PT.store.stats;
      return [
        { to: 128600, suffix: '+', label: '累计完成托付次数', decimal: 0 },
        { to: 98.6, suffix: '%', label: '准时送达率', decimal: 1 },
        { to: 320, suffix: '+', label: '认证寄养家庭', decimal: 0 },
        { to: 46, suffix: '座', label: '覆盖服务城市', decimal: 0 }
      ];
    }
  },
  template: `
  <div>
    <!-- Hero -->
    <section class="hr">
      <div class="container hr-in">
        <div class="hr-copy">
          <span class="hr-kicker">46 城直营 · 328 家认证寄养家庭</span>
          <h1>把宠物托付给<br><em>靠谱的人</em></h1>
          <p>宠物专车托运、家庭式寄养、上门喂养与门到门接送。一次下单，行程、照片和健康档案都落在同一个订单里，随时可查。</p>
          <div class="hr-actions">
            <router-link class="btn btn--primary" to="/order">立即预约托付</router-link>
            <router-link class="btn btn--line" to="/price">先算参考价</router-link>
          </div>
          <ul class="hr-chips">
            <li class="chip">准点送达 98.6%</li>
            <li class="chip chip--cyan">全程可视化</li>
            <li class="chip chip--pink">一宠一档</li>
          </ul>
        </div>

        <div class="hr-visual">
          <figure class="hr-card">
            <span class="hr-tape" aria-hidden="true"></span>
            <div class="hr-shot">
              <img v-for="(src, i) in heroShots" :key="i" :src="src"
                   :class="{'is-on': i === bgIndex}" alt="宠物托运在途实拍">
            </div>
            <figcaption><b>在途实拍</b><span>PT-20261217-0042 · 广州 → 长沙</span></figcaption>
          </figure>
          <span class="hr-badge">已签收 ✓</span>
          <span class="hr-note" aria-hidden="true">车厢 24℃ · 一宠一隔间</span>
        </div>
      </div>
    </section>

    <!-- 快捷查询 -->
    <div class="container quick">
      <div class="quick-card">
        <div class="field">
          <label>服务类型</label>
          <select v-model="quick.service">
            <option v-for="s in services.slice(0,4)" :key="s.key" :value="s.key">{{ s.name }}</option>
          </select>
        </div>
        <div class="field">
          <label>出发城市</label>
          <select v-model="quick.from"><option v-for="c in cities" :key="c" :value="c">{{ c }}</option></select>
        </div>
        <div class="field">
          <label>目的城市</label>
          <select v-model="quick.to"><option v-for="c in cities" :key="c" :value="c">{{ c }}</option></select>
        </div>
        <div class="field">
          <label>宠物体重</label>
          <select v-model.number="quick.weight">
            <option v-for="(w, i) in weights" :key="i" :value="i">{{ w }}</option>
          </select>
        </div>
        <button class="btn btn--primary btn--block" @click="quickQuote">查询参考价</button>
      </div>
    </div>

    <!-- 服务项目 -->
    <section class="section">
      <div class="container">
        <div class="sec-head" v-reveal>
          <h2>服务项目</h2>
          <p>托运、寄养、上门、接送、健康档案与托付保障，六件事围绕同一只宠物展开，档案跟着宠物走。</p>
        </div>
        <div class="svc-grid">
          <pt-svc-card v-for="s in services" :key="s.key" :svc="s" v-reveal></pt-svc-card>
        </div>
      </div>
    </section>

    <!-- 数据 -->
    <section class="stats">
      <div class="container stats-grid">
        <div class="stat" v-for="(s, i) in stats" :key="i" v-reveal>
          <b><pt-count :to="s.to" :decimal="s.decimal"></pt-count><span>{{ s.suffix }}</span></b>
          <span>{{ s.label }}</span>
        </div>
      </div>
    </section>

    <!-- 流程 -->
    <section class="section section--soft">
      <div class="container">
        <div class="sec-head" v-reveal>
          <h2>一次托付是怎么完成的</h2>
          <p>从下单到送宠回家，五个节点全部有记录、有人负责、可回溯。</p>
        </div>
        <ol class="flow">
          <li v-for="(f, i) in flow" :key="i" v-reveal><h3>{{ f.title }}</h3><p>{{ f.note }}</p></li>
        </ol>
      </div>
    </section>

    <!-- 最新托付记录 -->
    <section class="section">
      <div class="container">
        <div class="sec-head" v-reveal>
          <h2>最新托付记录</h2>
          <p>所有在途与历史订单均可在「托付记录」中查询状态，开头为 PT 的单号即平台受理编号。</p>
        </div>
        <div class="tbl-wrap" v-reveal>
          <table class="data">
            <thead>
              <tr>
                <th><span>订单编号</span></th><th><span>宠物</span></th><th><span>服务类型</span></th>
                <th><span>行程</span></th><th><span>日期</span></th><th><span>状态</span></th><th><span>操作</span></th>
              </tr>
            </thead>
            <tbody>
              <pt-record-row v-for="r in records" :key="r.id" :rec="r"></pt-record-row>
              <tr v-if="!records.length"><td colspan="7" class="empty-cell">暂无记录</td></tr>
            </tbody>
          </table>
        </div>
        <div class="tbl-foot">
          <span>展示最近 8 条记录，数据为演示样例。</span>
          <router-link class="btn btn--line btn--sm" to="/records">查看全部记录</router-link>
        </div>
      </div>
    </section>

    <!-- 实景 -->
    <section class="section section--soft section--tight">
      <div class="container">
        <div class="sec-head" v-reveal>
          <h2>托付实景</h2>
          <p>车里的位置、寄养家庭的沙发、上门喂养的那一碗水，都是我们每天在拍的东西。</p>
        </div>
        <div class="gal-grid">
          <figure class="gal" v-reveal>
            <img src="https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/NTIhb3VxoovB1ZxS4FucBBeYnkb" alt="专车后排宠物安全垫上的两只小狗" loading="lazy">
            <figcaption><b>专车后排 · 固定安全垫</b><span>一宠一隔间，全程空调 24℃</span></figcaption>
          </figure>
          <figure class="gal" v-reveal>
            <img src="https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/ITg3biho5o6UdOxMPCac1W1lnze" alt="寄养家庭窗台上休息的猫咪" loading="lazy">
            <figcaption><b>寄养家庭 · 窗边晒太阳</b><span>猫咪单独房间，不与其他宠物混养</span></figcaption>
          </figure>
          <figure class="gal" v-reveal>
            <img src="https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/H4T5bfTO3oaJKDxTfDBcbpfenid" alt="主人抱起柯基犬" loading="lazy">
            <figcaption><b>送宠到家 · 当面交接</b><span>健康复核通过后签字，档案自动归档</span></figcaption>
          </figure>
        </div>
      </div>
    </section>

    <!-- 评价 -->
    <section class="section">
      <div class="container">
        <div class="sec-head" v-reveal>
          <h2>他们这样评价宠信</h2>
          <p>以下评价来自平台真实订单回访，为保护隐私仅保留姓氏。</p>
        </div>
        <div class="quote-grid">
          <article class="quote" v-for="(r, i) in reviews" :key="i" v-reveal>
            <p>{{ r.text }}</p>
            <div class="quote-by">
              <span class="avatar">{{ r.avatar }}</span>
              <div class="who"><b>{{ r.who }}</b><span>{{ r.meta }}</span></div>
            </div>
          </article>
        </div>
      </div>
    </section>

    <!-- 联系条 -->
    <section class="cta-band">
      <div class="container cta-inner">
        <div class="cta-text">
          <span class="cta-ico">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true">
              <path d="M6.5 3.5h3l1.5 4-2 1.5a12 12 0 0 0 6 6l1.5-2 4 1.5v3c0 1.1-.9 2-2 2A16.5 16.5 0 0 1 4.5 5.5c0-1.1.9-2 2-2z"/>
            </svg>
          </span>
          <div>
            <h2>7 × 24 小时有人接电话</h2>
            <p>任何时段都可以拨打 <b>400-826-1919</b>，由值班调度直接安排接宠与在途跟进。</p>
          </div>
        </div>
        <router-link class="btn btn--ghost" to="/contact">联系我们</router-link>
      </div>
    </section>
  </div>`,
  mounted: function () { this.startBg(); },
  beforeDestroy: function () { this.stopBg(); },
  methods: {
    /* 首屏实拍图轮换，1.2s 淡入 */
    startBg: function () {
      var self = this;
      this.stopBg();
      if (this.heroShots.length < 2) return;
      this.bgTimer = setInterval(function () {
        self.bgIndex = (self.bgIndex + 1) % self.heroShots.length;
      }, 5200);
    },
    stopBg: function () {
      if (this.bgTimer) { clearInterval(this.bgTimer); this.bgTimer = null; }
    },
    quickQuote: function () {
      this.$router.push({
        path: '/price',
        query: { service: this.quick.service, from: this.quick.from, to: this.quick.to, weight: this.quick.weight }
      });
      PT.toast('已按您填写的条件计算参考价');
    }
  }
};
