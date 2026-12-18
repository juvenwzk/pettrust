<template>
  <tr>
    <td><code>{{ rec.id }}</code></td>
    <td><span>{{ rec.pet }} · {{ rec.weight }}kg</span></td>
    <td><span>{{ rec.service }}</span></td>
    <td><span>{{ rec.from }} → {{ rec.to }}</span></td>
    <td><span>{{ rec.date }}</span></td>
    <td><pt-status :status="rec.status"></pt-status></td>
    <td>
      <div class="row-actions">
        <router-link class="link" :to="'/record/' + rec.id">详情</router-link>
        <a v-if="deletable" class="link link--danger" href="javascript:;"
           @click="$emit('delete', rec)">删除</a>
      </div>
    </td>
  </tr>
</template>

<script>
export default {
  name: 'PtRecordRow',
  props: {
    rec: { type: Object, required: true },
    deletable: Boolean
  },
  emits: ['delete']
}
</script>