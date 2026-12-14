<template>
  <span class="status-badge" :class="cls">{{ label }}</span>
</template>

<script>
/**
 * 订单状态徽章组件（docs/03 组件清单）
 * 全 8 态样式映射一次做齐（含 M4/M5 使用的 servicing/pending_review/disputed），
 * 状态机扩展时组件零改动
 * 视觉沿用参考站「右上角实心状态胶囊」的写法：实心底色 + 白色文字
 */
const STATUS_META = {
  pending: { label: '待接单', cls: 'st-pending' },
  accepted: { label: '已接单', cls: 'st-accepted' },
  servicing: { label: '服务中', cls: 'st-servicing' },
  pending_review: { label: '待评价', cls: 'st-review' },
  completed: { label: '已完结', cls: 'st-completed' },
  canceled: { label: '已取消', cls: 'st-canceled' },
  disputed: { label: '争议中', cls: 'st-disputed' },
  defaulted: { label: '已违约', cls: 'st-defaulted' },
};

export default {
  name: 'StatusBadge',
  props: {
    status: { type: String, required: true },
  },
  computed: {
    meta() {
      return STATUS_META[this.status] || { label: this.status, cls: 'st-canceled' };
    },
    label() {
      return this.meta.label;
    },
    cls() {
      return this.meta.cls;
    },
  },
};
</script>

<style scoped>
.status-badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 12px;
  border-radius: var(--r-pill);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  line-height: 18px;
  letter-spacing: 0.2px;
  white-space: nowrap;
}
.st-pending   { background: #e6a23c; }   /* 琥珀：待处理 */
.st-accepted  { background: #2a9d8f; }   /* 品牌青绿：已接单 */
.st-servicing { background: #3d8bd4; }   /* 蓝：进行中 */
.st-review    { background: #7c5cbf; }   /* 紫：待评价 */
.st-completed { background: #52a67b; }   /* 绿：终态-完结 */
.st-canceled  { background: #9aa5b1; }   /* 灰：终态-取消 */
.st-disputed  { background: #e76f51; }   /* 橙红：争议 */
.st-defaulted { background: #c0392b; }   /* 红：违约 */
</style>
