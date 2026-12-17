/* =========================================================
   视图：登录（表单页 + 正则校验）
   ========================================================= */
var LoginView = {
  data: function () {
    return { form: { username: '', password: '' }, errors: {}, loading: false, showPwd: false };
  },
  template: `
  <div>
    <pt-page-head title="登录"
      sub="登录后可删除自己名下（手机号一致）的订单、推进订单状态。演示账号：kangcode / pt123456。"
      :crumb="[{label:'首页', to:'/'}, {label:'登录'}]"></pt-page-head>

    <section class="section">
      <div class="container auth-wrap">
        <form class="panel auth-card" novalidate @submit.prevent="submit">
          <h2>账号登录</h2>
          <p class="hint">还没有账号？<router-link class="link" :to="{path:'/register', query:{redirect: redirect}}">去注册</router-link></p>

          <div class="field" :class="{'is-err': errors.username}" style="margin-top:22px">
            <label>用户名</label>
            <input type="text" v-model.trim="form.username" placeholder="6-20 位字母、数字或下划线"
                   autocomplete="username">
            <span class="err-msg">用户名需为 6-20 位字母、数字、下划线</span>
          </div>

          <div class="field" :class="{'is-err': errors.password}" style="margin-top:16px">
            <label>密码</label>
            <div class="pwd-wrap">
              <input :type="showPwd ? 'text' : 'password'" v-model="form.password"
                     placeholder="6-20 位，可含 . _ @ -" autocomplete="current-password">
              <button class="pwd-eye" type="button" @click="showPwd = !showPwd">
                {{ showPwd ? '隐藏' : '显示' }}
              </button>
            </div>
            <span class="err-msg">密码需为 6-20 位字母、数字或 . _ @ -</span>
          </div>

          <div class="form-actions" style="margin-top:24px">
            <button class="btn btn--primary btn--block" type="submit" :disabled="loading">
              {{ loading ? '登录中…' : '登录' }}
            </button>
          </div>
          <p class="hint" style="margin-top:14px">
            账号数据保存在本地 SQLite（backend/petturst.db），密码以加盐 SHA-256 存储。
          </p>
        </form>
      </div>
    </section>
  </div>`,
  computed: {
    redirect: function () { return this.$route.query.redirect || '/records'; }
  },
  mounted: function () {
    if (PT.API.user) PT.toast('您已登录：' + (PT.API.user.nickname || PT.API.user.username));
  },
  methods: {
    validate: function () {
      this.errors = {
        username: !/^[A-Za-z0-9_]{6,20}$/.test(this.form.username),
        password: !PT.valid.password(this.form.password)
      };
      return !this.errors.username && !this.errors.password;
    },
    submit: function () {
      var self = this;
      if (!this.validate()) { PT.toast('请检查用户名与密码格式'); return; }
      if (!PT.API.available) { PT.toast('后端未启动，登录不可用；请先运行 一键启动.bat'); return; }
      this.loading = true;
      PT.API.login(this.form).then(function (res) {
        PT.API.setAuth(res.token, res.user);
        PT.toast('登录成功，欢迎回来');
        self.$router.replace(self.redirect);
      }).catch(function (e) {
        PT.toast(e.message || '登录失败');
      }).then(function () { self.loading = false; });
    }
  }
};
