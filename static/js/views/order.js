/* =========================================================
   视图：在线预约（表单校验 + 落库 + 成功回执）
   ========================================================= */
var OrderView = {
  data: function () {
    return {
      services: SERVICES.slice(0, 5),
      cities: CITY_LIST,
      form: {
        name: '', phone: '', service: 'ride', petType: '犬', breed: '', weight: '',
        from: '广州', to: '长沙', date: PT.todayStr(), vaccine: '已完成全部疫苗', note: ''
      },
      errors: {},
      submitted: false,
      created: null,
      loading: false,
      apiMode: false
    };
  },
  computed: {
    user: function () { return PT.auth.user; },
    apiOk: function () { return PT.store.apiOk; }
  },
  template: `
  <div>
    <pt-page-head title="在线预约"
      sub="填写后提交，两小时内客服会电话核实宠物状况与行程。提交结果会生成 PT 单号并可随时在「托付记录」查看。"
      :crumb="[{label:'首页', to:'/'}, {label:'在线预约'}]"></pt-page-head>

    <section class="section">
      <div class="container" style="max-width:900px">
        <form class="panel" v-if="!submitted" novalidate @submit.prevent="submit">
          <div class="form-grid">
            <div class="field" :class="{'is-err': errors.name}">
              <label>联系人</label>
              <input type="text" v-model.trim="form.name" placeholder="请填写真实姓名" autocomplete="name">
              <span class="err-msg">请填写至少 2 个字的联系人姓名</span>
            </div>
            <div class="field" :class="{'is-err': errors.phone}">
              <label>手机号</label>
              <input type="tel" inputmode="numeric" maxlength="11" v-model.trim="form.phone"
                     placeholder="11 位手机号" autocomplete="tel">
              <span class="err-msg">请填写有效的 11 位手机号</span>
            </div>
            <div class="field">
              <label>服务类型</label>
              <select v-model="form.service">
                <option v-for="s in services" :key="s.key" :value="s.key">{{ s.name }}</option>
              </select>
            </div>
            <div class="field">
              <label>宠物类型</label>
              <select v-model="form.petType">
                <option value="犬">犬</option><option value="猫">猫</option><option value="其他">其他</option>
              </select>
            </div>
            <div class="field" :class="{'is-err': errors.breed}">
              <label>品种</label>
              <input type="text" v-model.trim="form.breed" placeholder="例如：金毛 / 英短">
              <span class="err-msg">请填写宠物品种</span>
            </div>
            <div class="field" :class="{'is-err': errors.weight}">
              <label>体重（公斤）</label>
              <input type="number" min="0.5" max="90" step="0.5" v-model="form.weight" placeholder="例如：12">
              <span class="err-msg">请填写 0.5 - 90 之间的体重</span>
            </div>
            <div class="field">
              <label>出发 / 所在城市</label>
              <select v-model="form.from"><option v-for="c in cities" :key="c" :value="c">{{ c }}</option></select>
            </div>
            <div class="field">
              <label>目的城市 / 寄养城市</label>
              <select v-model="form.to"><option v-for="c in cities" :key="c" :value="c">{{ c }}</option></select>
            </div>
            <div class="field" :class="{'is-err': errors.date}">
              <label>接宠日期</label>
              <input type="date" v-model="form.date">
              <span class="err-msg">请选择今天或之后的日期</span>
            </div>
            <div class="field">
              <label>疫苗情况</label>
              <select v-model="form.vaccine">
                <option>已完成全部疫苗</option><option>部分完成</option><option>未接种 / 不确定</option>
              </select>
            </div>
            <div class="field col-2">
              <label>补充说明（性格、忌口、既往病史等）</label>
              <textarea v-model.trim="form.note" placeholder="例如：怕生，需要单独房间；对鸡肉过敏；每天需要遛两次。"></textarea>
            </div>
          </div>
          <div class="form-actions">
            <button class="btn btn--primary" type="submit" :disabled="loading">
              {{ loading ? '提交中…' : '提交预约' }}
            </button>
            <button class="btn btn--line" type="button" @click="reset">重置</button>
            <span class="hint">
              <template v-if="user">已按账号「{{ user.nickname || user.username }}」填入联系人信息，提交后可在记录里删除。</template>
              <template v-else>未登录：点击「提交预约」会先跳转登录，登录后自动回到本页并保留已填内容。</template>
            </span>
          </div>
        </form>

        <div class="success" v-else>
          <span class="success-ico">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 13 4.5 4.5L19 7"/></svg>
          </span>
          <h2>预约已提交</h2>
          <p>调度中心会在 2 小时内致电 {{ maskPhone(created.phone) }} 与您核实信息。</p>
          <span class="order-no">{{ created.id }}</span>
          <ul class="sum-list">
            <li><span>联系人</span><b>{{ created.owner }}</b></li>
            <li><span>服务类型</span><b>{{ created.service }}</b></li>
            <li><span>宠物</span><b>{{ form.petType }} · {{ created.pet }} · {{ created.weight }}kg</b></li>
            <li><span>行程</span><b>{{ created.from }} → {{ created.to }}</b></li>
            <li><span>接宠日期</span><b>{{ created.date }}</b></li>
            <li><span>疫苗情况</span><b>{{ form.vaccine }}</b></li>
            <li><span>补充说明</span><b>{{ form.note || '无' }}</b></li>
          </ul>
          <div class="form-actions">
            <router-link class="btn btn--primary" :to="'/record/' + created.id">查看托付记录</router-link>
            <button class="btn btn--line" type="button" @click="again">再下一单</button>
          </div>
        </div>

        <p class="hint" style="margin-top:18px" v-if="!apiOk">
          提示：当前未连接后端，单号由页面本地生成，只用于演示流程。
        </p>
      </div>
    </section>
  </div>`,
  mounted: function () {
    if (this.user) {
      this.form.name = this.user.nickname || this.user.username || '';
      this.form.phone = this.user.phone || '';
      /* 未登录时提交被拦下，登录回来后把草稿填回去 */
      try {
        var draft = sessionStorage.getItem('pt_order_draft');
        if (draft) {
          Object.assign(this.form, JSON.parse(draft));
          sessionStorage.removeItem('pt_order_draft');
          PT.toast('已恢复登录前填写的预约信息');
        }
      } catch (e) { /* 隐私模式等场景忽略 */ }
    }
  },
  methods: {
    maskPhone: PT.maskPhone,
    validate: function () {
      this.errors = {
        name: !PT.valid.name(this.form.name),
        phone: !PT.valid.phone(this.form.phone),
        breed: !PT.valid.breed(this.form.breed),
        weight: !PT.valid.weight(this.form.weight),
        date: !PT.valid.date(this.form.date)
      };
      var self = this;
      var bad = Object.keys(this.errors).some(function (k) { return self.errors[k]; });
      return !bad;
    },
    reset: function () {
      this.form = {
        name: this.user ? (this.user.nickname || this.user.username || '') : '',
        phone: this.user ? (this.user.phone || '') : '',
        service: 'ride', petType: '犬', breed: '', weight: '',
        from: '广州', to: '长沙', date: PT.todayStr(), vaccine: '已完成全部疫苗', note: ''
      };
      this.errors = {};
    },
    again: function () {
      this.submitted = false;
      this.created = null;
      this.reset();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    },
    submit: function () {
      var self = this;
      if (!PT.auth.user) {
        try { sessionStorage.setItem('pt_order_draft', JSON.stringify(this.form)); } catch (e) {}
      }
      if (!PT.requireLogin(this, '/order', '提交预约')) return;
      if (!this.validate()) { PT.toast('请检查标红的必填项'); return; }
      var svc = SERVICES.filter(function (s) { return s.key === self.form.service; })[0] || SERVICES[0];
      var payload = {
        owner: this.form.name,
        phone: this.form.phone,
        service: this.form.service,
        pet_type: this.form.petType,
        breed: this.form.breed,
        weight: Number(this.form.weight),
        from_city: this.form.from,
        to_city: this.form.to,
        date: this.form.date,
        vaccine: this.form.vaccine,
        note: this.form.note
      };

      var finish = function (record, viaApi) {
        self.apiMode = !!viaApi;
        self.created = record;
        self.submitted = true;
        PT.store.records.unshift(record);
        PT.toast('预约已提交，单号 ' + record.id);
        self.$nextTick(function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
      };

      if (!PT.API.available) {
        var seq = String(PT.store.records.length + 113).padStart(4, '0');
        finish({
          id: 'PT' + this.form.date.replace(/-/g, '').slice(2) + seq,
          pet: this.form.breed, weight: Number(this.form.weight),
          from: this.form.from, to: this.form.to,
          serviceKey: this.form.service,
          service: svc.name, date: this.form.date, status: '已预约',
          price: 0, owner: this.form.name, phone: this.form.phone,
          vaccine: this.form.vaccine, note: this.form.note || '无', nextStatus: ['已接宠']
        }, false);
        return;
      }

      this.loading = true;
      PT.API.createOrder(payload).then(function (res) {
        finish(PT.serverOrderToRecord(res), true);
      }).catch(function (err) {
        PT.toast(err.message || '提交失败，请稍后再试');
      }).then(function () {
        self.loading = false;
      });
    }
  }
};
