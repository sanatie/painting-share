
<template>
  <div class="home">
    <section class="hero">
      <PacmanBackground>
        <div class="hero-content">
          <h1 class="hero-title">
            <span class="title-main">涂装</span>
            <span class="title-sub">分享你的创作</span>
          </h1>
          <p class="hero-desc">
            发现、分享、交流优秀的涂装作品
          </p>
          <div class="hero-actions">
            <el-button
              type="primary"
              size="large"
              class="hero-btn-primary"
              @click="goToPaintings"
            >
              浏览作品
            </el-button>
            <el-button
              size="large"
              class="hero-btn-secondary"
              @click="goToCreate"
              v-if="isAuthenticated"
            >
              发布作品
            </el-button>
          </div>
        </div>
      </PacmanBackground>
    </section>

    <!-- 活动日历仪表盘 -->
    <section class="dashboard-section" v-if="isAuthenticated">
      <div class="section-header">
        <h2>我的活动</h2>
      </div>
      <ActivityCalendar />
    </section>

    <section class="featured-section">
      <div class="section-header">
        <h2>最新作品</h2>
        <router-link to="/paintings">查看全部 →</router-link>
      </div>

      <PaintingList :params="{ limit: 8 }" />
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import PaintingList from '@/components/PaintingList.vue'
import PacmanBackground from '@/components/PacmanBackground.vue'
import ActivityCalendar from '@/components/ActivityCalendar.vue'

const router = useRouter()
const userStore = useUserStore()

const isAuthenticated = computed(() => userStore.isAuthenticated)

const goToPaintings = () => {
  router.push('/paintings')
}

const goToCreate = () => {
  router.push('/create')
}
</script>

<style scoped>
.home {
  padding: 20px 0;
}

.hero {
  margin-bottom: 40px;
}

.hero-content {
  text-align: center;
  color: #ffffff;
}

.hero-title {
  margin-bottom: 16px;
  line-height: 1.2;
}

.title-main {
  display: block;
  font-size: 64px;
  font-weight: 800;
  letter-spacing: 4px;
  background: linear-gradient(135deg, #ffffff 0%, #e0e0e0 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 0 40px rgba(255, 255, 255, 0.1);
}

.title-sub {
  display: block;
  font-size: 36px;
  font-weight: 300;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 8px;
  letter-spacing: 2px;
}

.hero-desc {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.6);
  margin-bottom: 40px;
  max-width: 500px;
  line-height: 1.6;
}

.hero-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.hero-btn-primary {
  background: linear-gradient(135deg, #00d68f 0%, #00b894 100%);
  border: none;
  color: #0a0a0a;
  font-weight: 600;
  padding: 12px 32px;
  font-size: 16px;
  transition: all 0.3s ease;
}

.hero-btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 214, 143, 0.4);
  background: linear-gradient(135deg, #00e89d 0%, #00c9a0 100%);
}

.hero-btn-secondary {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: #ffffff;
  font-weight: 500;
  padding: 12px 32px;
  font-size: 16px;
  transition: all 0.3s ease;
}

.hero-btn-secondary:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.5);
  transform: translateY(-2px);
}

.dashboard-section {
  padding: 0 20px 40px;
  max-width: 1200px;
  margin: 0 auto;
}

.dashboard-section .section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.dashboard-section .section-header h2 {
  font-size: 24px;
  color: #e8f4ff;
}

.featured-section {
  margin-top: 40px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.section-header h2 {
  font-size: 28px;
  font-weight: bold;
  color: #1dd1a1;
  text-shadow: 0 0 8px rgba(29, 209, 161, 0.5);
  letter-spacing: 2px;
}

.section-header a {
  display: inline-block;
  color: #1dd1a1;
  text-decoration: none;
  font-size: 14px;
  font-weight: 700;
  padding: 8px 20px;
  border: 1px solid rgba(29, 209, 161, 0.4);
  border-radius: 8px;
  background: rgba(29, 209, 161, 0.08);
  transition: all 0.3s ease;
  letter-spacing: 1px;
}

.section-header a:hover {
  background: rgba(29, 209, 161, 0.2);
  border-color: rgba(29, 209, 161, 0.7);
  box-shadow: 0 0 12px rgba(29, 209, 161, 0.3);
  text-decoration: none;
}
</style>
