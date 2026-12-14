<template>
  <div class="page auth-page">
    <div class="container narrow">
      <div class="card auth-card">
        <div class="auth-head">
          <span class="auth-logo">宠</span>
          <h2 class="auth-title">注册宠信</h2>
          <p class="auth-sub">选择你的角色，开始建立信任</p>
        </div>

        <div v-if="error" class="alert alert-danger">{{ error }}</div>

        <form @submit.prevent="submit">
          <div class="form-item">
            <label>我的角色</label>
            <div class="role-picker">
              <div
                v-for="opt in roleOptions"
                :key="opt.value"
                class="role-option"
                :class="{ active: form.role === opt.value }"
                @click="form.role = opt.value"
              >
                <div class="role-emoji">{{ opt.emoji }}</div>
                <div class="role-name">{{ opt.label }}</div>
                <div class="role-desc">{{ opt.desc }}</div>
                <span class="role-check" v-if="form.role === opt.value">✓</span>
              </div>
            </div>
          </div>

          <div class="form-item">
            <label for="reg-nickname">昵称</label>
            <input id="reg-nickname" v-model.trim="form.nickname" type="text" placeholder="至少 2 个字符" />
            <div class="form-error">{{ errors.nickname }}</div>
          </div>

          <div class="form-item">
            <label for="reg-phone">手机号</label>
            <input id="reg-phone" v-model.trim="form.phone" type="tel" maxlength="11" placeholder="用于登录" />
            <div class="form-error">{{ errors.phone }}</div>
          </div>

          <div class="form-item">
            <label for="reg-password">密码</label>
            <input id="reg-password" v-model="form.password" type="password" placeholder="至少 6 位" />
            <div class="form-error">{{ errors.password }}</div>
          </div>

          <button class="btn btn-primary btn-block btn-lg" type="submit" :disabled="loading">
            {{ loading ? '注册中…' : '注 册' }}
          </button>
        </form>

        <p class="auth-switch">已有账号？<router-link to="/login">直接登录</router-link></p>
      </div>
    </div>
  </div>
</template>

<script>
import $ from 'jquery';
import api from '../api';
import { saveSession, dashboardPath } from '../store/auth';

const PHONE_RE = /^1[3-9]\d{9}$/;

export default {
  name: 'RegisterView',
  data() {
    return {
      roleOptions: [
        { value: 'owner', label: '我是宠主', emoji: '🐱', desc: '为爱宠预约上门喂养' },
        { value: 'sitter', label: '我是宠托师', emoji: '🧑‍🍼', desc: '接单管理，专业留证' },
      ],
      form: { role: 'owner', nickname: '', phone: '', password: '' },
      errors: { nickname: '', phone: '', password: '' },
      error: '',
      loading: false,
    };
  },
  mounted() {
    // jQuery：失焦即时校验（与后端校验规则一致，双端同源）
    $('#reg-nickname').on('blur', () => {
      const v = this.form.nickname;
      this.errors.nickname = v.length >= 2 ? '' : '昵称至少 2 个字符';
    });
    $('#reg-phone').on('blur', () => {
      const v = this.form.phone;
      this.errors.phone = PHONE_RE.test(v) ? '' : '手机号格式不正确';
    });
    $('#reg-password').on('input', () => {
      const v = this.form.password;
      this.errors.password = v.length === 0 ? '' : v.length >= 6 ? '' : '密码至少 6 位';
    });
  },
  beforeDestroy() {
    // 组件销毁时解绑 jQuery 事件，防止重复绑定
    $('#reg-nickname, #reg-phone, #reg-password').off('blur input');
  },
  methods: {
    validate() {
      let valid = true;
      this.errors.nickname = this.form.nickname.length >= 2 ? '' : '昵称至少 2 个字符';
      this.errors.phone = PHONE_RE.test(this.form.phone) ? '' : '手机号格式不正确';
      this.errors.password = this.form.password.length >= 6 ? '' : '密码至少 6 位';
      if (this.errors.nickname || this.errors.phone || this.errors.password) valid = false;
      return valid;
    },
    async submit() {
      if (!this.validate()) return;
      this.loading = true;
      this.error = '';
      try {
        const data = await api.post('/auth/register', this.form);
        saveSession(data.token, data.user);
        this.$router.push(dashboardPath(data.user.role));
      } catch (e) {
        this.error = e.message || '注册失败，请稍后再试';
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
  padding-top: 56px;
}
.narrow { width: 100%; max-width: 500px; }
.auth-card { padding: 40px 36px 32px; }
.auth-head { text-align: center; margin-bottom: 26px; }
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
.auth-sub { margin: 0; color: var(--pt-text-light); font-size: 14px; }

/* ---- 角色选择 ---- */
.role-picker { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.role-option {
  position: relative;
  padding: 18px 12px 16px;
  border: 1.5px solid var(--pt-border-strong);
  border-radius: var(--r-lg);
  background: #fff;
  text-align: center;
  cursor: pointer;
  transition: all var(--t-fast);
}
.role-option:hover { border-color: #b9d9d4; background: var(--pt-primary-50); }
.role-option.active {
  border-color: var(--pt-primary);
  background: var(--pt-primary-50);
  box-shadow: 0 0 0 3px rgba(42, 157, 143, 0.12);
}
.role-emoji { font-size: 30px; line-height: 1.2; }
.role-name { margin-top: 6px; color: var(--pt-ink); font-size: 15px; font-weight: 600; }
.role-desc { margin-top: 2px; color: var(--pt-text-light); font-size: 12px; line-height: 1.5; }
.role-check {
  position: absolute;
  top: 8px;
  right: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: var(--pt-primary);
  color: #fff;
  font-size: 11px;
  font-weight: 700;
}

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
  .auth-page { padding-top: 28px; }
  .auth-card { padding: 28px 20px 24px; }
  .auth-title { font-size: 22px; }
  .role-option { padding: 14px 8px; }
  .role-emoji { font-size: 24px; }
}
</style>

