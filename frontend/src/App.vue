<!-- ... existing code ... -->
<template>
  <div id="app">
    <PixelBackground />
    <Navbar />
    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <CustomerService v-if="isAuthenticated" />
  </div>
</template>

<script setup>
import Navbar from '@/components/Navbar.vue'
import CustomerService from '@/components/CustomerService.vue'
import PixelBackground from '@/components/PixelBackground.vue'
import { computed } from 'vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const isAuthenticated = computed(() => userStore.isAuthenticated)
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Zpix', 'Microsoft YaHei', '微软雅黑', sans-serif;
  -webkit-font-smoothing: none;
  -moz-osx-font-smoothing: unset;
  background-color: #0a0a1a;
}

#app {
  min-height: 100vh;
}

.main-content {
  padding-top: 64px;
  max-width: 1200px;
  margin: 0 auto;
  padding-left: 20px;
  padding-right: 20px;
  position: relative;
  z-index: 1;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
