/* =========================================================
   视图：价格查询（/api/quote，失败退回本地同公式计算）
   ========================================================= */
var PriceView = {
  data: function () {
    return {
      cities: CITY_LIST,
      weights: WEIGHT_LABEL,
      form: {
        service: 'ride', from: '广州', to: '上海', weight: 0,
        urgent: false, tier: 108, days: 5, times: 6, petType: 'dog'
      },
      result: null,
      loading: false
    };
  },
  computed: {
    user: function () { return PT.auth.user; },
    show: function () {
      var s = this.form.service;
      return {
        cityFrom: ['ride', 'foster', 'feed', 'escort'].indexOf(s) > -1,
        cityTo: ['ride', 'escort'].indexOf(s) > -1,
        weight: ['ride', 'escort'].indexOf(s) > -1,
        urgent: ['ride', 'escort'].indexOf(s) > -1,
        tier: s === 'foster',
        days: s === 'foster',
        times: s === 'feed',
        petType: ['foster', 'feed'].indexOf(s) > -1
      };
    },
    daysForHead: function () { return this.form.service === 'foster' ? this.form.days : 0; }
  },
  template: `
  <div>
    <pt-page-head title="价格查询"
      sub="选择服务与城市，页面会即时给出费用明细。以下为参考价，实际以客服核实宠物状况后的报价为准。"
      :crumb="[{label:'首页', to:'/'}, {label:'价格查询'}]"></pt-page-head>

    <section class="section">
      <div class="container calc-grid">
        <div class="panel">
          <div class="form-grid">
            <div class="field col-2">
              <label>服务类型</label>
              <select v-model="form.service" @change="recompute">
                <option value="ride">宠物专车托运</option>
                <option value="foster">家庭式寄养</option>
                <option value="feed">上门喂养</option>
                <option value="escort">门到门接送</option>
                <option value="health">宠物健康档案</option>
                <option value="trust">托付保障</option>
              </select>
            </div>
            <div class="field" v-show="show.cityFrom">
              <label>出发 / 所在城市</label>
              <select v-model="form.from" @change="recompute">
                <option v-for="c in cities" :key="c" :value="c">{{ c }}</option>
              </select>
            </div>
            <div class="field" v-show="show.cityTo">
              <label>目的城市</label>
              <select v-model="form.to" @change="recompute">
                <option v-for="c in cities" :key="c" :value="c">{{ c }}</option>
              </select>
            </div>
            <div class="field" v-show="show.weight">
              <label>宠物体重</label>
              <select v-model.number="form.weight" @change="recompute">
                <option v-for="(w, i) in weights" :key="i" :value="i">{{ w }}</option>
              </select>
            </div>
            <div class="field" v-show="show.urgent">
              <label>时效要求</label>
              <select v-model="form.urgent" @change="recompute">
                <option :value="false">标准（次日内发车）</option>
                <option :value="true">加急（当日发车）</option>
              </select>
            </div>
            <div class="field" v-show="show.tier">
              <label>寄养标准</label>
              <select v-model.number="form.tier" @change="recompute">
                <option :value="78">标准家庭 78 元/天</option>
                <option :value="108">优选家庭 108 元/天</option>
                <option :value="158">豪华独栋 158 元/天</option>
              </select>
            </div>
            <div class="field" v-show="show.days">
              <label>寄养天数</label>
              <input type="number" min="1" max="90" v-model.number="form.days" @input="recompute">
            </div>
            <div class="field" v-show="show.times">
              <label>上门次数</label>
              <input type="number" min="1" max="60" v-model.number="form.times" @input="recompute">
            </div>
            <div class="field" v-show="show.petType">
              <label>宠物类型</label>
              <select v-model="form.petType" @change="recompute">
                <option value="dog">犬</option>
                <option value="cat">猫（寄养价 85 折）</option>
                <option value="other">其他</option>
              </select>
            </div>
          </div>
          <div class="form-actions">
            <button class="btn btn--primary" @click="onCalc">计算参考价</button>
            <button class="btn btn--line" type="button" @click="goOrder">直接预约</button>
          </div>
          <p class="hint" style="margin-top:16px">说明：里程按城市间公路里程估算，多宠物同行第二只起按 70% 计价；夜间 22:00-06:00 接宠加收 80 元。</p>
          <p class="hint" style="margin-top:8px" v-if="!user">
            当前未登录：点击「计算参考价」或「直接预约」会先跳转登录页，登录后自动回到本页。
          </p>
        </div>

        <div class="panel panel--dark">
          <p class="calc-empty" v-if="!user">登录后可查看费用明细与参考总价。</p>
          <pt-quote-panel v-else :result="result" :loading="loading" :days="daysForHead"></pt-quote-panel>
        </div>
      </div>
    </section>
  </div>`,
  mounted: function () {
    var q = this.$route.query;
    if (q.service) this.form.service = q.service;
    if (q.from) this.form.from = q.from;
    if (q.to) this.form.to = q.to;
    if (q.weight !== undefined) this.form.weight = Number(q.weight) || 0;
    if (this.user) this.compute();
  },
  methods: {
    /* 未登录：拦下并跳登录（redirect 回本页） */
    onCalc: function () {
      if (!PT.requireLogin(this, '/price', '计算参考价')) return;
      this.compute();
    },
    goOrder: function () {
      if (!PT.requireLogin(this, '/order', '预约下单')) return;
      this.$router.push('/order');
    },
    /* 表单变更时静默重算：未登录不弹提示，也不跳转 */
    recompute: function () {
      if (this.user) this.compute();
    },
    payload: function () {
      return {
        service: this.form.service,
        from_city: this.form.from,
        to_city: this.form.to,
        weight_index: this.form.weight,
        urgent: !!this.form.urgent,
        tier: String(this.form.tier),
        days: Math.max(1, Math.min(90, Number(this.form.days) || 1)),
        times: Math.max(1, Math.min(60, Number(this.form.times) || 1)),
        pet_type: this.form.petType
      };
    },

    compute: function () {
      if (!PT.auth.user) return;
      var self = this;
      var payload = this.payload();
      if (!PT.API.available) { this.result = this.localQuote(payload); return; }
      this.loading = true;
      PT.API.quote(payload).then(function (q) {
        q.source = '数据来源：后端 /api/quote';
        self.result = q;
      }).catch(function () {
        self.result = self.localQuote(payload);
      }).then(function () {
        self.loading = false;
      });
    },

    /* 后端不可用时的同公式计算 */
    localQuote: function (p) {
      var km = PT.distKm(p.from_city, p.to_city);
      var rows = [];
      var total = 0;
      var note = '参考价已含基础保险与平台服务费，不含特殊需求（如代购物品、临时加夜）。';
      var wIdx = p.weight_index;

      if (p.service === 'ride') {
        var base = 168;
        var mileFee = km * 1.15;
        var weightFee = (base + mileFee) * (WEIGHT_FACTOR[wIdx] - 1);
        var safe = 20;
        var sub = base + mileFee + weightFee + safe;
        rows.push({ label: '起步价（含 10 公里）', value: PT.money(base) });
        rows.push({ label: '里程费 · ' + km + ' 公里 × ¥1.15', value: PT.money(mileFee) });
        rows.push({ label: '体重系数 · ' + WEIGHT_LABEL[wIdx] + ' ×' + WEIGHT_FACTOR[wIdx], value: PT.money(weightFee) });
        rows.push({ label: '平台保障与保险', value: PT.money(safe) });
        if (p.urgent) {
          var extra = sub * 0.25;
          rows.push({ label: '加急调度（当日发车）+25%', value: PT.money(extra) });
          sub += extra;
        }
        total = sub;
      } else if (p.service === 'foster') {
        var petFactor = p.pet_type === 'cat' ? 0.85 : 1;
        var dayFee = Number(p.tier) * petFactor;
        total = dayFee * p.days + 60;
        rows.push({ label: '寄养日价 · ' + p.tier + ' 元/天' + (p.pet_type === 'cat' ? '（猫 85 折）' : ''), value: PT.money(dayFee) + ' × ' + p.days + ' 天' });
        rows.push({ label: '寄养天数', value: p.days + ' 天' });
        rows.push({ label: '接送服务（可选）', value: PT.money(60) });
        note = '连续寄养满 7 天按 95 折、满 15 天按 9 折结算，折扣在客服确认时体现。';
      } else if (p.service === 'feed') {
        total = 58 * p.times + 20;
        rows.push({ label: '单次上门 · ¥58', value: PT.money(58) + ' × ' + p.times + ' 次' });
        rows.push({ label: '交通补贴', value: PT.money(20) });
        if (p.times >= 6) {
          var off = total * 0.1;
          total -= off;
          rows.push({ label: '连续 6 次以上 9 折', value: '-' + PT.money(off) });
        }
        note = '每只宠物每次上门 40 分钟起，多一只加 20 元。';
      } else if (p.service === 'escort') {
        var baseE = 168;
        var mileE = km * 1.6;
        var subE = baseE + mileE;
        rows.push({ label: '起步价（含 8 公里）', value: PT.money(baseE) });
        rows.push({ label: '里程费 · ' + km + ' 公里 × ¥1.6', value: PT.money(mileE) });
        if (p.urgent) {
          var extraE = subE * 0.3;
          subE += extraE;
          rows.push({ label: '半小时加急 +30%', value: PT.money(extraE) });
        }
        total = subE;
        note = '接送范围限同城及相邻城市，跨省接送请选择专车托运。';
      } else if (p.service === 'health') {
        rows.push({ label: '健康档案建档', value: '免费' });
        rows.push({ label: '疫苗 / 体检本转录', value: '¥30 / 次' });
        total = 0;
        note = '档案服务对平台订单免费开放，单独建档收取 30 元转录费。';
      } else {
        rows.push({ label: '托付保障', value: '按订单金额 3% 计费' });
        total = 0;
        note = '保障方案随订单自动附加，无需单独下单；如需提高保额请联系客服。';
      }

      return { total: Math.round(total), rows: rows, note: note };
    }
  }
};
