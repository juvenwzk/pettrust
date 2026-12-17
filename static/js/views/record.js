/* =========================================================
   视图：托付详情（单条记录 + 状态时间线 + 推进 / 删除）
   ========================================================= */
var RecordView = {
  data: function () { return { rec: null, loading: true, err: '', busy: false }; },
  computed: {
    user: function () { return PT.auth.user; },
    priceText: function () {
      if (!this.rec) return '—';
      if (!this.rec.price) return '面议 / 免费';
      return PT.money(this.rec.price);
    },
    timeline: function () {
      if (!this.rec) return [];
      var now = PT.timelineIndex(this.rec.status);
      return TIMELINE.map(function (t, i) {
        return {
          label: t.title,
          note: t.note,
          cls: i < now ? 'is-done' : (i === now ? 'is-done is-now' : '')
        };
      });
    },
    nextStatus: function () {
      if (!this.rec || !this.rec.nextStatus || !this.rec.nextStatus.length) return '';
      return this.rec.nextStatus[0];
    },
    canDelete: function () {
      if (!this.rec || !this.user) return false;
      return String(this.user.phone || '') === String(this.rec.phone || '');
    }
  },
  template: `
  <div>
    <pt-page-head title="托付详情"
      :sub="rec ? (rec.service + ' · ' + rec.from + ' → ' + rec.to) : '正在读取订单…'"
      :crumb="[{label:'首页', to:'/'}, {label:'托付记录', to:'/records'}, {label:'详情'}]"></pt-page-head>

    <section class="section">
      <div class="container" style="max-width:900px">
        <div class="panel" v-if="loading"><p class="hint">正在读取订单信息…</p></div>

        <div class="panel" v-else-if="err">
          <h2 style="margin-bottom:10px">没有找到这条订单</h2>
          <p class="hint">{{ err }}</p>
          <div class="form-actions" style="margin-top:18px">
            <router-link class="btn btn--primary" to="/records">返回记录列表</router-link>
          </div>
        </div>

        <template v-else>
          <div class="panel">
            <div class="detail-head">
              <div>
                <span class="order-no">{{ rec.id }}</span>
                <h2 style="margin:14px 0 6px">{{ rec.pet }} · {{ rec.weight }}kg</h2>
                <p class="hint">{{ rec.service }}　{{ rec.date }} 接宠</p>
              </div>
              <pt-status :status="rec.status"></pt-status>
            </div>

            <dl class="detail-dl">
              <div><dt>宠物品种</dt><dd>{{ rec.pet }}</dd></div>
              <div><dt>体重</dt><dd>{{ rec.weight }} kg</dd></div>
              <div><dt>服务类型</dt><dd>{{ rec.service }}</dd></div>
              <div><dt>行程</dt><dd>{{ rec.from }} → {{ rec.to }}</dd></div>
              <div><dt>接宠日期</dt><dd>{{ rec.date }}</dd></div>
              <div><dt>当前状态</dt><dd>{{ rec.status }}</dd></div>
              <div><dt>费用合计</dt><dd>{{ priceText }}</dd></div>
              <div><dt>责任人</dt><dd>{{ rec.status === '已完成' ? '已归档' : '调度 07 号' }}</dd></div>
              <div v-if="rec.owner"><dt>联系人</dt><dd>{{ rec.owner }}　{{ maskPhone(rec.phone) }}</dd></div>
              <div v-if="rec.vaccine"><dt>疫苗情况</dt><dd>{{ rec.vaccine }}</dd></div>
              <div v-if="rec.note" class="col-2"><dt>补充说明</dt><dd>{{ rec.note }}</dd></div>
            </dl>
          </div>

          <div class="panel" style="margin-top:22px">
            <h3 style="margin-bottom:18px">服务进度</h3>
            <ul class="timeline">
              <li v-for="(t, i) in timeline" :key="i" :class="t.cls">
                <b>{{ t.label }}</b>
                <span>{{ t.note }}</span>
              </li>
            </ul>
          </div>

          <div class="detail-actions">
            <router-link class="btn btn--line" to="/records">返回列表</router-link>
            <button class="btn btn--primary" v-if="nextStatus" type="button" :disabled="busy"
                    @click="advance">推进到「{{ nextStatus }}」</button>
            <button class="btn btn--danger" v-if="canDelete" type="button" :disabled="busy"
                    @click="remove">删除这条订单</button>
          </div>
          <p class="hint" style="margin-top:12px" v-if="!user">
            状态推进与删除需要登录，且删除仅限订单所属手机号对应的账号。
          </p>
        </template>
      </div>
    </section>
  </div>`,
  mounted: function () { this.load(); },
  watch: {
    '$route.params.id': function () { this.load(); }
  },
  methods: {
    maskPhone: PT.maskPhone,
    load: function () {
      var self = this;
      var id = this.$route.params.id;
      this.loading = true;
      this.err = '';
      var hit = PT.store.records.filter(function (r) { return r.id === id; })[0];
      if (hit) { this.rec = hit; this.loading = false; }
      if (!PT.API.available) {
        if (!hit) this.err = '当前为演示模式，且本地数据中没有该单号。';
        this.loading = false;
        return;
      }
      PT.API.order(id).then(function (o) {
        self.rec = PT.serverOrderToRecord(o);
      }).catch(function (e) {
        if (!hit) self.err = e.message || '接口未返回该订单。';
      }).then(function () { self.loading = false; });
    },
    advance: function () {
      var self = this;
      if (!this.user) {
        PT.toast('请先登录再操作订单状态');
        this.$router.push({ path: '/login', query: { redirect: '/record/' + this.rec.id } });
        return;
      }
      if (!this.nextStatus) return;
      if (!PT.API.available) {
        this.rec.status = this.nextStatus;
        PT.toast('状态已更新（本地演示）');
        return;
      }
      this.busy = true;
      PT.API.patchStatus(this.rec.id, this.nextStatus).then(function (o) {
        self.rec = PT.serverOrderToRecord(o);
        PT.toast('状态已更新为「' + self.rec.status + '」');
      }).catch(function (e) {
        PT.toast(e.message || '状态更新失败');
      }).then(function () { self.busy = false; });
    },
    remove: function () {
      var self = this;
      if (!window.confirm('确定删除订单 ' + this.rec.id + ' 吗？')) return;
      if (!PT.API.available) {
        PT.store.records = PT.store.records.filter(function (r) { return r.id !== self.rec.id; });
        PT.toast('已删除（本地演示）');
        this.$router.push('/records');
        return;
      }
      this.busy = true;
      PT.API.deleteOrder(this.rec.id).then(function () {
        PT.store.records = PT.store.records.filter(function (r) { return r.id !== self.rec.id; });
        PT.toast('已删除 ' + self.rec.id);
        self.$router.push('/records');
      }).catch(function (e) {
        PT.toast(e.message || '删除失败');
      }).then(function () { self.busy = false; });
    }
  }
};
