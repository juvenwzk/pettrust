/* =========================================================
   视图：托付记录（筛选 + 删除 + 详情跳转）
   ========================================================= */
var RecordsView = {
  data: function () {
    return {
      services: SERVICES,
      filter: { service: '', keyword: '' },
      loading: false,
      deleting: '',
      visited: false
    };
  },
  computed: {
    user: function () { return PT.auth.user; },
    all: function () { return PT.store.records; },
    list: function () {
      var f = this.filter;
      var kw = (f.keyword || '').toLowerCase().trim();
      return this.all.filter(function (r) {
        var key = r.serviceKey || PT.serviceKeyOf(r.service);
        if (f.service && key !== f.service) return false;
        if (!kw) return true;
        return (r.id + ' ' + r.pet + ' ' + r.owner + ' ' + r.from + ' ' + r.to + ' ' + r.status)
          .toLowerCase().indexOf(kw) > -1;
      });
    },
    counts: function () {
      var c = { all: this.all.length, way: 0, foster: 0, done: 0 };
      this.all.forEach(function (r) {
        if (r.status === '运输中' || r.status === '寄养中' || r.status === '已接宠') c.way++;
        if ((r.serviceKey || PT.serviceKeyOf(r.service)) === 'foster') c.foster++;
        if (r.status === '已完成') c.done++;
      });
      return c;
    },
    canDelete: function () { return !!this.user; },
    apiOk: function () { return PT.store.apiOk; },
    serviceName: function () {
      var key = this.filter.service;
      var hit = SERVICES.filter(function (s) { return s.key === key; })[0];
      return hit ? hit.name : '所选服务';
    }
  },
  template: `
  <div>
    <pt-page-head title="托付记录"
      sub="按单号、宠物、城市或状态检索全部订单。登录后可删除自己名下（手机号一致）的订单。"
      :crumb="[{label:'首页', to:'/'}, {label:'托付记录'}]"></pt-page-head>

    <section class="section">
      <div class="container">
        <div class="panel">
          <div class="form-grid records-filter">
            <div class="field">
              <label>服务类型</label>
              <select v-model="filter.service">
                <option value="">全部服务</option>
                <option v-for="s in services" :key="s.key" :value="s.key">{{ s.name }}</option>
              </select>
            </div>
            <div class="field">
              <label>关键词</label>
              <input type="search" v-model.trim="filter.keyword" placeholder="单号 / 品种 / 联系人 / 城市 / 状态">
            </div>
            <div class="field">
              <label>&nbsp;</label>
              <button class="btn btn--line btn--block" type="button" @click="reset">清空条件</button>
            </div>
          </div>
          <div class="chips">
            <span class="chip">全部 {{ counts.all }}</span>
            <span class="chip">在途 / 服务中 {{ counts.way }}</span>
            <span class="chip">寄养单 {{ counts.foster }}</span>
            <span class="chip">已完成 {{ counts.done }}</span>
            <span class="chip chip--muted">筛选结果 {{ list.length }}</span>
          </div>
        </div>

        <div class="tbl-wrap" style="margin-top:22px">
          <table class="data">
            <thead>
              <tr>
                <th><span>订单编号</span></th><th><span>宠物</span></th><th><span>服务类型</span></th>
                <th><span>行程</span></th><th><span>日期</span></th><th><span>状态</span></th><th><span>操作</span></th>
              </tr>
            </thead>
            <tbody>
              <pt-record-row v-for="r in list" :key="r.id" :rec="r"
                             :deletable="canDelete" @delete="askDelete"></pt-record-row>
              <tr v-if="!list.length">
                <td colspan="7" class="empty-cell">
                  <template v-if="filter.service">「{{ serviceName }}」暂时没有订单记录。</template>
                  <template v-else>没有符合条件的记录。</template>
                  试试清空筛选条件，或先去 <router-link class="link" to="/order">下一单</router-link>。
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="tbl-foot">
          <span>{{ apiOk ? '数据来源：后端 /api/orders' : '演示模式 · 使用页面内置数据' }}</span>
          <div class="row-actions">
            <a class="link" href="javascript:;" @click="refresh">刷新数据</a>
            <router-link class="btn btn--primary btn--sm" to="/order">新增预约</router-link>
          </div>
        </div>

        <p class="hint" style="margin-top:14px" v-if="!user">
          未登录时只能查看记录，删除功能需要 <router-link class="link" to="/login">登录</router-link> 后使用。
        </p>
      </div>
    </section>
  </div>`,
  mounted: function () { this.refresh(); },
  methods: {
    reset: function () {
      this.filter = { service: '', keyword: '' };
      PT.toast('已清空筛选条件');
    },
    refresh: function () {
      var self = this;
      if (!PT.API.available) return;
      this.loading = true;
      PT.API.orders({ limit: 200 }).then(function (res) {
        var rows = res.items || res || [];
        PT.store.records = rows.map(PT.serverOrderToRecord);
        PT.toast('已刷新 ' + rows.length + ' 条记录');
      }).catch(function (err) {
        PT.toast(err.message || '刷新失败');
      }).then(function () { self.loading = false; });
    },
    askDelete: function (rec) {
      var self = this;
      if (!this.user) {
        PT.toast('请先登录后再删除订单');
        this.$router.push({ path: '/login', query: { redirect: '/records' } });
        return;
      }
      if (!window.confirm('确定删除订单 ' + rec.id + ' 吗？删除后不可恢复。')) return;
      if (!PT.API.available) {
        PT.store.records = PT.store.records.filter(function (r) { return r.id !== rec.id; });
        PT.toast('已删除 ' + rec.id + '（本地演示）');
        return;
      }
      this.deleting = rec.id;
      PT.API.deleteOrder(rec.id).then(function () {
        PT.store.records = PT.store.records.filter(function (r) { return r.id !== rec.id; });
        PT.toast('已删除 ' + rec.id);
      }).catch(function (err) {
        PT.toast(err.message || '删除失败');
      }).then(function () { self.deleting = ''; });
    }
  }
};
