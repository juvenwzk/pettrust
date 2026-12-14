<template>
  <div class="page">
    <div class="container">
      <div class="list-head">
        <div>
          <h1 class="page-title">宠主工作台</h1>
          <p class="page-sub">为爱宠预约有据可查的上门喂养服务</p>
        </div>
        <router-link class="btn btn-primary" to="/sitters">＋ 发起预约</router-link>
      </div>

      <div class="dash-grid">
        <div class="card stat-card">
          <div class="stat-icon" style="background: #fff0dc; color: #b4501a">🐾</div>
          <p class="stat-label">我的宠物</p>
          <p class="stat-value">{{ petCount }}</p>
          <router-link to="/owner/pets" class="stat-link">{{ petCount ? '管理宠物档案 →' : '去添加宠物 →' }}</router-link>
        </div>
        <div class="card stat-card">
          <div class="stat-icon" style="background: #e8f2fb; color: #3d8bd4">📦</div>
          <p class="stat-label">进行中订单</p>
          <p class="stat-value">{{ activeCount }}</p>
          <router-link to="/owner/orders" class="stat-link">查看我的订单 →</router-link>
        </div>
        <div class="card stat-card">
          <div class="stat-icon" style="background: #f1ebfc; color: #7c5cbf">⭐</div>
          <p class="stat-label">待评价订单</p>
          <p class="stat-value">0</p>
          <p class="stat-hint">服务完结后在此评价宠托师</p>
        </div>
      </div>

      <div class="card welcome-card">
        <h3 class="section-title">本次登录信息</h3>
        <div class="welcome-row">
          <span class="welcome-item">手机号　{{ user.phone }}</span>
          <span class="welcome-item">角色　<span class="badge">宠主</span></span>
        </div>
        <p class="hint">在「我的宠物」完善档案后，即可挑选宠托师并预约上门服务。</p>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../../api';
import { currentUser } from '../../store/auth';

export default {
  name: 'OwnerDashboard',
  data() {
    return { user: currentUser() || {}, petCount: 0, activeCount: 0 };
  },
  mounted() {
    // 工作台统计：宠物数 + 进行中订单数（pending+accepted，失败静默）
    api.get('/pets').then((pets) => { this.petCount = pets.length; }).catch(() => {});
    api.get('/orders', { params: { status: 'pending', pageSize: 1 } })
      .then((d) => { this.activeCount += d.pagination.total; }).catch(() => {});
    api.get('/orders', { params: { status: 'accepted', pageSize: 1 } })
      .then((d) => { this.activeCount += d.pagination.total; }).catch(() => {});
  },
};
</script>

<style scoped>
.dash-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}
.stat-card { padding: 24px; }
.stat-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  margin-bottom: 16px;
  border-radius: 12px;
  font-size: 20px;
}
.stat-label { margin: 0; color: var(--pt-text-light); font-size: 13px; }
.stat-value {
  margin: 2px 0 8px;
  color: var(--pt-ink);
  font-size: 34px;
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -0.5px;
}
.stat-link { color: var(--pt-primary); font-size: 13px; font-weight: 500; }
.stat-link:hover { color: var(--pt-primary-dark); }
.stat-hint { margin: 0; color: var(--pt-text-light); font-size: 12px; }

.welcome-card { padding: 26px 28px; }
.welcome-row { display: flex; gap: 32px; flex-wrap: wrap; margin-bottom: 14px; }
.welcome-item { font-size: 14px; color: var(--pt-text); }
.hint { margin: 0; padding-top: 14px; border-top: 1px dashed var(--pt-border); color: var(--pt-text-light); font-size: 13px; }
</style>

