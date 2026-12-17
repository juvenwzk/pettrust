/* =========================================================
   视图：联系我们（留言表单 → /api/message）
   ========================================================= */
var ContactView = {
  data: function () {
    return {
      form: { name: '', phone: '', content: '' },
      errors: {},
      sent: false,
      loading: false,
      faq: [
        { q: '宠物在途出现应激反应怎么办？', a: '随车配备应激喷剂与药品，司机每 2 小时拍照回传；出现持续呕吐或呼吸异常会立即就近送医并同步电话通知主人。' },
        { q: '可以中途改变目的地吗？', a: '可以，但需在到达原目的地前 4 小时联系调度；里程差额按实际新增公里数补收，不收取改单费。' },
        { q: '寄养期间能视频看宠物吗？', a: '优选与豪华家庭支持每日一次视频通话，标准家庭提供每日照片。所有家庭都会上传当天的进食与排泄记录。' }
      ]
    };
  },
  computed: {
    icons: function () { return ICONS; }
  },
  template: `
  <div>
    <pt-page-head title="联系我们"
      sub="电话、微信、邮件、门店都可以。急事请直接打电话，值班调度 7×24 小时在线。"
      :crumb="[{label:'首页', to:'/'}, {label:'联系我们'}]"></pt-page-head>

    <section class="section">
      <div class="container">
        <div class="contact-grid">
          <div class="contact-card" v-reveal>
            <span class="svc-ico" v-html="icons.phone"></span>
            <h3>400-826-1919</h3>
            <p>客服热线 · 7×24 小时<br>调度专线 020-8899 1616</p>
          </div>
          <div class="contact-card" v-reveal>
            <span class="svc-ico" v-html="icons.paw"></span>
            <h3>PetTrust2018</h3>
            <p>官方微信客服<br>工作日 9:00 - 21:00 人工回复</p>
          </div>
          <div class="contact-card" v-reveal>
            <span class="svc-ico" v-html="icons.shield"></span>
            <h3>service@pettrust.cn</h3>
            <p>合作与理赔专用邮箱<br>两个工作日内回复</p>
          </div>
          <div class="contact-card" v-reveal>
            <span class="svc-ico" v-html="icons.home"></span>
            <h3>广州天河旗舰店</h3>
            <p>天河区体育东路 108 号 2 层<br>10:00 - 20:00（含周末）</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section--soft">
      <div class="container split">
        <div v-reveal>
          <h2 style="margin-bottom:12px">留言给我们</h2>
          <p class="hint" style="margin-bottom:20px">留下联系方式与想咨询的问题，客服会在 2 小时内回电。演示版留言会真实写入后端数据库。</p>
          <form class="panel panel--flat" v-if="!sent" novalidate @submit.prevent="submit">
            <div class="field" :class="{'is-err': errors.name}">
              <label>称呼</label>
              <input type="text" v-model.trim="form.name" placeholder="怎么称呼您">
              <span class="err-msg">请填写至少 2 个字的称呼</span>
            </div>
            <div class="field" :class="{'is-err': errors.phone}" style="margin-top:16px">
              <label>手机号</label>
              <input type="tel" inputmode="numeric" maxlength="11" v-model.trim="form.phone" placeholder="便于回电的手机号">
              <span class="err-msg">请填写有效的 11 位手机号</span>
            </div>
            <div class="field" :class="{'is-err': errors.content}" style="margin-top:16px">
              <label>留言内容</label>
              <textarea v-model.trim="form.content" placeholder="例如：三只猫，需要上门喂养 5 天，天河区。"></textarea>
              <span class="err-msg">留言内容请填写 5 个字以上</span>
            </div>
            <div class="form-actions" style="margin-top:18px">
              <button class="btn btn--primary" type="submit" :disabled="loading">
                {{ loading ? '提交中…' : '提交留言' }}
              </button>
            </div>
          </form>
          <div class="panel panel--flat" v-else>
            <h3 style="margin-bottom:10px">留言已提交</h3>
            <p class="hint">我们会通过 {{ form.phone }} 与您联系，请留意来电。</p>
            <div class="form-actions" style="margin-top:16px">
              <button class="btn btn--line" type="button" @click="again">再留一条</button>
            </div>
          </div>
        </div>

        <div v-reveal>
          <div class="map-box">
            <div class="map-pin">
              <span>宠信 PetTrust · 广州天河旗舰店</span>
              <b>体育东路 108 号 2 层</b>
            </div>
          </div>
          <h3 style="margin:22px 0 10px">常见问题</h3>
          <div class="faq">
            <div v-for="(f, i) in faq" :key="i">
              <b>{{ f.q }}</b>
              <p>{{ f.a }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>`,
  methods: {
    validate: function () {
      this.errors = {
        name: !PT.valid.name(this.form.name),
        phone: !PT.valid.phone(this.form.phone),
        content: !PT.valid.content(this.form.content)
      };
      var self = this;
      return !Object.keys(this.errors).some(function (k) { return self.errors[k]; });
    },
    again: function () {
      this.form = { name: '', phone: '', content: '' };
      this.errors = {};
      this.sent = false;
    },
    submit: function () {
      var self = this;
      if (!this.validate()) { PT.toast('请检查标红的必填项'); return; }
      if (!PT.API.available) {
        this.sent = true;
        PT.toast('留言已提交（本地演示，未写入后端）');
        return;
      }
      this.loading = true;
      PT.API.message(this.form).then(function () {
        self.sent = true;
        self.form = { name: '', phone: '', content: '' };
        PT.toast('留言已提交，我们会尽快回复');
      }).catch(function (e) {
        PT.toast(e.message || '提交失败，请稍后再试');
      }).then(function () { self.loading = false; });
    }
  }
};
