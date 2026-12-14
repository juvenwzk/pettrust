<template>
  <div class="page">
    <div class="container">
      <div class="list-head">
        <div>
          <h1 class="page-title">宠托师工作台</h1>
          <p class="page-sub">接单管理 · 打卡留证 · 客户沉淀，专业宠托师从这里开始</p>
        </div>
        <router-link class="btn btn-primary" to="/sitter/orders">去处理订单</router-link>
      </div>

      <div class="dash-grid">
        <div class="card stat-card">
          <div class="stat-icon" style="background: #fdf3e7; color: #c97b3d">🔔</div>
          <p class="stat-label">待接单</p>
          <p class="stat-value">{{ pendingCount }}</p>
          <router-link to="/sitter/orders" class="stat-link">去订单管理处理 →</router-link>
        </div>
        <div class="card stat-card">
          <div class="stat-icon" style="background: #eef4ec; color: #4f7a5c">📸</div>
          <p class="stat-label">待打卡订单</p>
          <p class="stat-value">{{ acceptedCount }}</p>
          <p class="stat-hint">接单后请准时上门并完成打卡</p>
        </div>
        <div class="card stat-card">
          <div class="stat-icon" style="background: #f1ebfc; color: #7c5cbf">⭐</div>
          <p class="stat-label">综合评分</p>
          <p class="stat-value">-</p>
          <p class="stat-hint">完成订单后由宠主评价</p>
        </div>
      </div>

      <div class="card welcome-card">
        <h3 class="section-title">本次登录信息</h3>
        <div class="welcome-row">
          <span class="welcome-item">手机号　{{ user.phone }}</span>
          <span class="welcome-item">角色　<span class="badge badge-amber">宠托师</span></span>
        </div>
        <p class="hint">接单流程：待接单 → 接单 → 上门打卡 → 服务完结 → 双向评价。</p>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../../api';
import { currentUser } from '../../store/auth';

export default {
  name: 'SitterDashboard',
  data() {
    return { user: currentUser() || {}, pendingCount: 0, acceptedCount: 0 };
  },
  mounted() {
    // 工作台统计：待接单 / 已接单数量（失败静默，保留 0 占位）
    api.get('/orders', { params: { status: 'pending', pageSize: 1 } })
      .then((d) => { this.pendingCount = d.pagination.total; }).catch(() => {});
    api.get('/orders', { params: { status: 'accepted', pageSize: 1 } })
      .then((d) => { this.acceptedCount = d.pagination.total; }).catch(() => {});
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

