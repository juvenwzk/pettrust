<template>
  <div class="page-head">
    <div class="container">
      <div class="crumb">
        <template v-for="(c, i) in crumb" :key="i">
          <router-link :to="c.to" v-if="c.to">{{ c.label }}</router-link>
          <span v-else>{{ c.label }}</span>
          <span v-if="i < crumb.length - 1"> / </span>
        </template>
      </div>
      <h1>{{ title }}</h1>
      <p v-if="sub">{{ sub }}</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'PtPageHead',
  props: {
    title: String,
    sub: String,
    crumb: { type: Array, default: () => [] }
  }
}
</script>