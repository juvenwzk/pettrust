<template>
  <div>
    <pt-page-head title="登录"
      sub="普通用户登录后可管理自己的托付订单；调度管理员登录后进入后台推进订单状态、处理客户留言。"
      :crumb="[{ label: '首页', to: '/' }, { label: '登录' }]"></pt-page-head>

    <section class="section">
      <div class="container auth-wrap">
        <form class="panel auth-card" novalidate @submit.prevent="submit">
          <h2>账号登录</h2>
          <p class="hint">还没有账号？<router-link class="link" :to="{ path: '/register', query: { redirect: redirect } }">去注册</router-link></p>

          <div class="field" :class="{ 'is-err': errors.username }" style="margin-top:22px">
            <label>用户名</label>
            <input type="text" v-model.trim="form.username" placeholder="3-20 位字母、数字或下划线"
                   autocomplete="username">
            <span class="err-msg">用户名需为 3-20 位字母、数字、下划线</span>
          </div>

          <div class="field" :class="{ 'is-err': errors.password }" style="margin-top:16px">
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
            演示账号：普通用户 <b>kangcode / pt123456</b>，调度管理员 <b>admin / pt123456</b>。
            账号数据保存在 MySQL（pettrust_db），密码使用 BCrypt 加盐哈希存储，登录状态 7 天有效。
          </p>
        </form>
      </div>
    </section>
  </div>
</template>

<script>
import { useAuthStore } from '@/stores/auth'
import { valid } from '@/utils/format'
import { toast } from '@/utils/toast'

export default {
  name: 'LoginView',
  setup() {
    return { auth: useAuthStore() }
  },
  data() {
    return { form: { username: '', password: '' }, errors: {}, loading: false, showPwd: false }
  },
  computed: {
    redirect() {
      return this.$route.query.redirect || '/records'
    }
  },
  mounted() {
    if (this.auth.user) {
      toast('您已登录：' + (this.auth.user.nickname || this.auth.user.username))
    }
  },
  methods: {
    validate() {
      this.errors = {
        username: !/^[A-Za-z0-9_]{3,20}$/.test(this.form.username),
        password: !valid.password(this.form.password)
      }
      return !this.errors.username && !this.errors.password
    },
    async submit() {
      if (!this.validate()) {
        toast('请检查用户名与密码格式')
        return
      }
      this.loading = true
      try {
        await this.auth.login(this.form)
        toast('登录成功，欢迎回来')
        const target = this.$route.query.redirect || (this.auth.isAdmin ? '/admin' : '/records')
        this.$router.replace(target)
      } catch (e) {
        toast(e.message || '登录失败')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>