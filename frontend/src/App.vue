<template>
  <pt-header></pt-header>
  <main id="main">
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" :key="$route.fullPath"></component>
      </transition>
    </router-view>
  </main>
  <pt-footer></pt-footer>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()
onMounted(() => {
  appStore.bootstrap()
})
</script>