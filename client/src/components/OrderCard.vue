<template>
  <article class="card card--hover order-card" @click="$emit('open', order)">
    <div class="order-top">
      <span class="order-code">{{ order.code }}</span>
      <StatusBadge :status="order.status" />
    </div>

    <div class="order-main">
      <div class="order-pet">
        <span class="pet-emoji">{{ petEmoji }}</span>
        <span class="pet-name">{{ order.pet_name }}</span>
        <span class="pet-breed" v-if="order.pet_breed">· {{ order.pet_breed }}</span>
      </div>
      <p class="order-when">📅 {{ order.service_date }} {{ slotLabel }}</p>
    </div>

    <div class="order-foot">
      <span class="order-party">{{ partyLabel }}：{{ order.sitter_nickname || order.owner_name }}</span>
      <span class="order-price"><span class="price">¥{{ order.price }}</span></span>
    </div>
  </article>
</template>

<script>
/**
 * 订单卡片组件（docs/03 组件清单）
 * 宠主/宠托师两个视角复用：partyLabel 按传入 role 显示对方昵称
 */
import StatusBadge from './StatusBadge.vue';

const SLOT_LABELS = { morning: '上午', afternoon: '下午', evening: '晚间' };
const PET_EMOJI = { cat: '🐱', dog: '🐶', other: '🐰' };

export default {
  name: 'OrderCard',
  components: { StatusBadge },
  props: {
    order: { type: Object, required: true },
    role: { type: String, default: 'owner' }, // owner 视角显示宠托师，反之亦然
  },
  computed: {
    slotLabel() {
      return SLOT_LABELS[this.order.time_slot] || this.order.time_slot;
    },
    petEmoji() {
      return PET_EMOJI[this.order.pet_species] || '🐾';
    },
    partyLabel() {
      return this.role === 'owner' ? '宠托师' : '宠主';
    },
  },
};
</script>

<style scoped>
.order-card {
  display: flex;
  flex-direction: column;
  padding: 20px 22px;
}

.order-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}
.order-code {
  font-family: Consolas, 'SF Mono', monospace;
  font-size: 12px;
  letter-spacing: 0.3px;
  color: var(--pt-text-light);
}

.order-main { margin-bottom: 16px; }
.order-pet {
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 6px;
}
.pet-emoji { font-size: 18px; line-height: 1; }
.pet-name { font-size: 18px; font-weight: 600; color: var(--pt-ink); }
.pet-breed { font-size: 13px; color: var(--pt-text-light); }
.order-when { margin: 0; font-size: 13px; color: var(--pt-text-light); }

.order-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px dashed var(--pt-border);
}
.order-party {
  font-size: 13px;
  color: var(--pt-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.order-price { flex-shrink: 0; }
.order-price .price { font-size: 18px; }

@media (max-width: 767px) {
  .order-card { padding: 16px; }
  .pet-name { font-size: 16px; }
}
</style>
