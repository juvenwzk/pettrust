<template>
  <article class="pet-card">
    <!-- 4:3 主图（借用参考站的宠物卡版式） -->
    <div class="pet-photo" :class="{ 'has-photo': !!pet.photo }">
      <img v-if="pet.photo" :src="pet.photo" :alt="pet.name" @error="onImgError" />
      <span v-else class="pet-emoji">{{ speciesEmoji }}</span>
      <span class="pet-status" :class="pet.sterilized ? 'ok' : 'info'">
        {{ pet.sterilized ? '已绝育' : '已建档' }}
      </span>
    </div>

    <div class="pet-body">
      <div class="pet-head">
        <h3 class="pet-name">{{ pet.name }}</h3>
        <span class="tag tag-primary">{{ speciesLabel }}</span>
      </div>

      <p class="pet-meta">
        <span>🎂 {{ pet.age !== null && pet.age !== undefined ? pet.age + ' 岁' : '年龄未填' }}</span>
        <span>🏷️ {{ pet.breed || '品种未填' }}</span>
        <span v-if="genderLabel">⚧ {{ genderLabel }}</span>
      </p>

      <div v-if="pet.health_notes || pet.feeding_taboo" class="pet-notes">
        <p v-if="pet.health_notes"><b>健康备注</b>{{ pet.health_notes }}</p>
        <p v-if="pet.feeding_taboo"><b>喂养禁忌</b>{{ pet.feeding_taboo }}</p>
      </div>
      <p v-else class="pet-empty-note">还没有填写健康备注与喂养禁忌</p>

      <div class="pet-actions">
        <button class="btn btn-outline btn-sm" @click="$emit('edit', pet)">编辑</button>
        <button class="btn btn-danger-outline btn-sm" @click="$emit('remove', pet)">删除</button>
      </div>
    </div>
  </article>
</template>

<script>
/**
 * 宠物卡片组件（docs/03 组件清单）
 * 展示档案摘要，编辑/删除通过事件冒泡给父页面处理
 */
const SPECIES = { cat: { label: '猫', emoji: '🐱' }, dog: { label: '狗', emoji: '🐶' }, other: { label: '其他', emoji: '🐰' } };
const GENDER = { male: '公', female: '母' };

export default {
  name: 'PetCard',
  props: {
    pet: { type: Object, required: true },
  },
  computed: {
    speciesLabel() {
      return (SPECIES[this.pet.species] || SPECIES.other).label;
    },
    speciesEmoji() {
      return (SPECIES[this.pet.species] || SPECIES.other).emoji;
    },
    genderLabel() {
      return GENDER[this.pet.gender] || '';
    },
  },
  methods: {
    onImgError(e) {
      // 图片 URL 失效时退回 emoji 占位
      e.target.style.display = 'none';
      e.target.parentElement.classList.remove('has-photo');
    },
  },
};
</script>

<style scoped>
.pet-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
  border-radius: var(--r-card);
  background: #fff;
  box-shadow: var(--sh-card);
  transition: transform var(--t-base), box-shadow var(--t-base);
}
.pet-card:hover { transform: translateY(-4px); box-shadow: var(--sh-hover); }

/* ---- 主图 4:3 ---- */
.pet-photo {
  position: relative;
  width: 100%;
  padding-top: 58%;
  background: linear-gradient(160deg, #fff6ea, #ffeeda);
  overflow: hidden;
}
.pet-photo::after {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 30% 120%, rgba(42, 157, 143, 0.1), transparent 60%);
}
.pet-photo img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--t-base);
}
.pet-card:hover .pet-photo img { transform: scale(1.05); }
.pet-emoji {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 56px;
}
.pet-status {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 1;
  padding: 4px 12px;
  border-radius: var(--r-pill);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
}
.pet-status.ok { background: #6d9a7c; }
.pet-status.info { background: #e08a3c; }

/* ---- 正文 ---- */
.pet-body {
  display: flex;
  flex: 1;
  flex-direction: column;
  padding: 18px 20px 20px;
}
.pet-head { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.pet-name {
  flex: 1;
  margin: 0;
  font-size: 19px;
  font-weight: 600;
  color: var(--pt-ink);
}
.pet-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: 0 0 14px;
  color: var(--pt-text-light);
  font-size: 13px;
}

.pet-notes {
  margin-bottom: 14px;
  padding: 10px 14px;
  border-radius: var(--r-md);
  background: var(--pt-fill);
}
.pet-notes p { margin: 3px 0; font-size: 13px; color: var(--pt-text); line-height: 1.55; }
.pet-notes b { margin-right: 8px; color: var(--pt-primary-dark); font-weight: 600; }
.pet-empty-note { margin: 0 0 14px; color: var(--pt-text-muted); font-size: 13px; }

.pet-actions {
  display: flex;
  gap: 10px;
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px dashed var(--pt-border);
}
.pet-actions .btn { flex: 1; }

@media (max-width: 767px) {
  .pet-body { padding: 14px 16px 16px; }
  .pet-name { font-size: 17px; }
  .pet-photo { padding-top: 72%; }
}
</style>

