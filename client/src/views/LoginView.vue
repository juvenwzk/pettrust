<template>
  <div class="page auth-page">
    <div class="container narrow">
      <div class="card auth-card">
        <div class="auth-head">
          <span class="auth-logo">宠</span>
          <h2 class="auth-title">登录宠信</h2>
          <p class="auth-sub">宠主与宠托师使用同一入口，按角色进入各自工作台</p>
        </div>

        <div v-if="error" class="alert alert-danger">{{ error }}</div>

        <form @submit.prevent="submit">
          <div class="form-item">
            <label for="login-phone">手机号</label>
            <input id="login-phone" ref="phone" v-model="form.phone" type="tel" placeholder="请输入注册手机号" />
            <div class="form-error">{{ errors.phone }}</div>
          </div>
          <div class="form-item">
            <label for="login-password">密码</label>
            <input id="login-password" v-model="form.password" type="password" placeholder="请输入密码" />
            <div class="form-error">{{ errors.password }}</div>
          </div>

          <button class="btn btn-primary btn-block btn-lg" type="submit" :disabled="loading">
            {{ loading ? '登录中…' : '登 录' }}
          </button>
        </form>

        <p class="auth-switch">
          还没有账号？<router-link to="/register">免费注册</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api';
import { saveSession, dashboardPath } from '../store/auth';

export default {
  name: 'LoginView',
  data() {
    return {
      form: { phone: '', password: '' },
      errors: { phone: '', password: '' },
      error: '',
      loading: false,
    };
  },
  methods: {
    validate() {
      let valid = true;
      this.errors.phone = /^1[3-9]\d{9}$/.test(this.form.phone) ? '' : '请输入正确的手机号';
      this.errors.password = this.form.password.length >= 6 ? '' : '密码至少 6 位';
      if (this.errors.phone || this.errors.password) valid = false;
      return valid;
    },
    async submit() {
      if (!this.validate()) return;
      this.loading = true;
      this.error = '';
      try {
        const data = await api.post('/auth/login', this.form);
        saveSession(data.token, data.user);
        this.$router.push(this.$route.query.redirect || dashboardPath(data.user.role));
      } catch (e) {
        this.error = e.message || '登录失败，请稍后再试';
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.auth-page {
  display: flex;
  align-items: flex-start;
  justify-content: center;
  background: radial-gradient(circle at 50% 0%, #ffe8cb 0%, rgba(255,232,203,0) 46%), linear-gradient(180deg, #fff6e9 0%, var(--pt-bg) 360px);
  padding-top: 64px;
}
.narrow { width: 100%; max-width: 440px; }
.auth-card { padding: 40px 36px 32px; }
.auth-head { text-align: center; margin-bottom: 28px; }
.auth-logo {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  margin-bottom: 14px;
  border-radius: 14px;
  background: linear-gradient(135deg, #ffb45f 0%, #f47b2f 100%);
  color: #fff;
  font-size: 24px;
  font-weight: 700;
  box-shadow: 0 6px 16px rgba(42, 157, 143, 0.28);
}
.auth-title { margin: 0 0 8px; font-size: 26px; font-weight: 700; }
.auth-sub { margin: 0; color: var(--pt-text-light); font-size: 14px; line-height: 1.6; }
.auth-switch {
  margin: 22px 0 0;
  padding-top: 20px;
  border-top: 1px solid var(--pt-border);
  text-align: center;
  font-size: 14px;
  color: var(--pt-text-light);
}
.auth-switch a { font-weight: 500; }

@media (max-width: 767px) {
  .auth-page { padding-top: 32px; }
  .auth-card { padding: 28px 20px 24px; }
  .auth-title { font-size: 22px; }
}
</style>

