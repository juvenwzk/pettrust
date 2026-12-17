/* =========================================================
   视图：注册（表单页 + 逐项正则校验 + 密码一致性）
   ========================================================= */
var RegisterView = {
  data: function () {
    return {
      form: { username: '', nickname: '', phone: '', password: '', password2: '', agree: false },
      errors: {},
      loading: false,
      done: false
    };
  },
  computed: {
    redirect: function () { return this.$route.query.redirect || '/records'; }
  },
  template: `
  <div>
    <pt-page-head title="注册账号"
      sub="注册后即可管理自己名下的托付订单。所有字段都在前端做正则校验，后端再做一次同样的校验。"
      :crumb="[{label:'首页', to:'/'}, {label:'注册'}]"></pt-page-head>

    <section class="section">
      <div class="container auth-wrap">
        <form class="panel auth-card" v-if="!done" novalidate @submit.prevent="submit">
          <h2>创建账号</h2>
          <p class="hint">已有账号？<router-link class="link" :to="{path:'/login', query:{redirect: redirect}}">直接登录</router-link></p>

          <div class="form-grid" style="margin-top:22px">
            <div class="field" :class="{'is-err': errors.username}">
              <label>用户名</label>
              <input type="text" v-model.trim="form.username" placeholder="6-20 位字母、数字、下划线" autocomplete="username">
              <span class="err-msg">用户名为 6-20 位字母、数字或下划线</span>
            </div>
            <div class="field" :class="{'is-err': errors.nickname}">
              <label>昵称</label>
              <input type="text" v-model.trim="form.nickname" placeholder="显示在页面右上角">
              <span class="err-msg">昵称请填写 2-12 个字</span>
            </div>
            <div class="field" :class="{'is-err': errors.phone}">
              <label>手机号</label>
              <input type="tel" inputmode="numeric" maxlength="11" v-model.trim="form.phone" placeholder="11 位手机号" autocomplete="tel">
              <span class="err-msg">请填写有效的 11 位手机号</span>
            </div>
            <div class="field" :class="{'is-err': errors.password}">
              <label>密码</label>
              <input type="password" v-model="form.password" placeholder="6-20 位，可含 . _ @ -" autocomplete="new-password">
              <span class="err-msg">密码为 6-20 位字母、数字或 . _ @ -</span>
            </div>
            <div class="field" :class="{'is-err': errors.password2}">
              <label>确认密码</label>
              <input type="password" v-model="form.password2" placeholder="再输入一次" autocomplete="new-password">
              <span class="err-msg">两次输入的密码不一致</span>
            </div>
            <div class="field" :class="{'is-err': errors.agree}">
              <label>协议</label>
              <label class="check-line">
                <input type="checkbox" v-model="form.agree">
                <span>我已阅读并同意《托付服务协议》</span>
              </label>
              <span class="err-msg">请先勾选同意协议</span>
            </div>
          </div>

          <div class="form-actions" style="margin-top:22px">
            <button class="btn btn--primary" type="submit" :disabled="loading">
              {{ loading ? '提交中…' : '注册并登录' }}
            </button>
            <router-link class="btn btn--line" to="/login">已有账号</router-link>
          </div>
        </form>

        <div class="panel auth-card" v-else>
          <h2>注册成功</h2>
          <p class="hint" style="margin:12px 0 20px">账号「{{ form.username }}」已创建并自动登录，可以开始管理托付记录。</p>
          <div class="form-actions">
            <router-link class="btn btn--primary" :to="redirect">进入托付记录</router-link>
            <router-link class="btn btn--line" to="/order">先下一单</router-link>
          </div>
        </div>
      </div>
    </section>
  </div>`,
  methods: {
    validate: function () {
      var f = this.form;
      this.errors = {
        username: !/^[A-Za-z0-9_]{6,20}$/.test(f.username),
        nickname: f.nickname.length < 2 || f.nickname.length > 12,
        phone: !PT.valid.phone(f.phone),
        password: !PT.valid.password(f.password),
        password2: !f.password2 || f.password2 !== f.password,
        agree: !PT.valid.agree(f.agree)
      };
      var self = this;
      return !Object.keys(this.errors).some(function (k) { return self.errors[k]; });
    },
    submit: function () {
      var self = this;
      if (!this.validate()) { PT.toast('请检查标红的字段'); return; }
      if (!PT.API.available) { PT.toast('后端未启动，注册不可用；请先运行 一键启动.bat'); return; }
      this.loading = true;
      PT.API.register({
        username: this.form.username,
        nickname: this.form.nickname,
        phone: this.form.phone,
        password: this.form.password
      }).then(function (res) {
        PT.API.setAuth(res.token, res.user);
        self.done = true;
        PT.toast('注册成功，已自动登录');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }).catch(function (e) {
        PT.toast(e.message || '注册失败');
      }).then(function () { self.loading = false; });
    }
  }
};
