<template>
  <div class="achievements-page">
    <div class="page-header">
      <h2>我的成就</h2>
      <p>已解锁 {{ unlockedCount }} / {{ totalCount }} 个成就</p>
    </div>

    <div class="stats-card">
      <div class="stat-item">
        <div class="stat-value">{{ stats.login_days || 0 }}</div>
        <div class="stat-label">登录天数</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.publish_count || 0 }}</div>
        <div class="stat-label">发布次数</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.favorite_count || 0 }}</div>
        <div class="stat-label">收藏数量</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.video_view_count || 0 }}</div>
        <div class="stat-label">视频观看量</div>
      </div>
    </div>

    <div class="category-tabs">
      <button
        v-for="item in categories"
        :key="item.value"
        :class="['tab-btn', { active: activeCategory === item.value }]"
        @click="activeCategory = item.value"
      >
        {{ item.label }}
      </button>
    </div>

    <div v-loading="loading" class="achievement-grid">
      <div
        v-for="item in filteredAchievements"
        :key="item.achievement_id"
        :class="['achievement-card', { unlocked: item.is_unlocked, locked: !item.is_unlocked }]"
      >
        <div class="achievement-icon">
          {{ getIcon(item.icon) }}
        </div>

        <div class="achievement-info">
          <h3>{{ item.achievement_name }}</h3>
          <p>{{ item.achievement_desc }}</p>

          <div class="progress-row">
            <span>{{ item.progress }} / {{ item.threshold }}</span>
            <span>{{ item.is_unlocked ? '已解锁' : '未解锁' }}</span>
          </div>

          <div class="progress-bar">
            <div
              class="progress-fill"
              :style="{ width: getProgressPercent(item) + '%' }"
            ></div>
          </div>
        </div>

        <div v-if="item.is_unlocked" class="unlock-badge">
          UNLOCKED
        </div>
      </div>
    </div>

    <el-empty
      v-if="!loading && filteredAchievements.length === 0"
      description="暂无成就"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { achievementApi } from '@/api'

const loading = ref(false)
const achievements = ref([])
const stats = ref({})
const unlockedCount = ref(0)
const totalCount = ref(0)
const activeCategory = ref('all')

const categories = [
  { label: '全部', value: 'all' },
  { label: '登录', value: 'login' },
  { label: '发布', value: 'publish' },
  { label: '收藏', value: 'favorite' },
  { label: '观看', value: 'view' }
]

const filteredAchievements = computed(() => {
  if (activeCategory.value === 'all') {
    return achievements.value
  }

  return achievements.value.filter(item => item.category === activeCategory.value)
})

const getProgressPercent = (item) => {
  if (!item.threshold) {
    return 0
  }

  return Math.min(100, Math.round((item.progress / item.threshold) * 100))
}

const getIcon = (icon) => {
  const iconMap = {
    sunrise: '🌅',
    clock: '⏰',
    star: '⭐',
    medal: '🏅',
    brush: '🖌️',
    palette: '🎨',
    magic: '✨',
    crown: '👑',
    trophy: '🏆',
    gem: '💎',
    eye: '👁️',
    fire: '🔥',
    flame: '🔥',
    rocket: '🚀',
    lightning: '⚡'
  }

  return iconMap[icon] || '🏆'
}

const fetchAchievements = async () => {
  loading.value = true

  try {
    await achievementApi.check()

    const res = await achievementApi.getAll()

    achievements.value = res?.achievements || []
    stats.value = res?.stats || {}
    unlockedCount.value = res?.unlocked_count || 0
    totalCount.value = res?.total_count || 0
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '成就加载失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchAchievements()
})
</script>

<style scoped>
.achievements-page {
  max-width: 1100px;
  margin: 0 auto;
  padding: 24px;
}

.page-header {
  margin-bottom: 24px;
  padding: 28px;
  border-radius: 20px;
  background: linear-gradient(135deg, rgba(20, 30, 55, 0.95), rgba(12, 20, 38, 0.95));
  border: 1px solid rgba(100, 150, 255, 0.15);
  text-align: center;
}

.page-header h2 {
  margin: 0 0 8px;
  font-size: 30px;
  color: #e8f4ff;
  letter-spacing: 2px;
}

.page-header p {
  margin: 0;
  color: rgba(180, 205, 235, 0.75);
}

.stats-card {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-item {
  padding: 20px;
  border-radius: 16px;
  text-align: center;
  background: linear-gradient(160deg, #1a1f2e 0%, #252a3e 50%, #1a1f2e 100%);
  border: 1px solid rgba(100, 150, 255, 0.12);
}

.stat-value {
  font-size: 30px;
  font-weight: 800;
  color: #8b5cf6;
  margin-bottom: 6px;
}

.stat-label {
  font-size: 13px;
  color: rgba(180, 205, 235, 0.7);
}

.category-tabs {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.tab-btn {
  padding: 10px 18px;
  border-radius: 999px;
  border: 1px solid rgba(100, 160, 220, 0.18);
  background: rgba(12, 24, 50, 0.7);
  color: #a0c0e0;
  cursor: pointer;
  transition: all 0.2s ease;
}

.tab-btn:hover,
.tab-btn.active {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  color: #fff;
  border-color: transparent;
  box-shadow: 0 6px 18px rgba(139, 92, 246, 0.28);
}

.achievement-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.achievement-card {
  position: relative;
  display: flex;
  gap: 16px;
  min-height: 136px;
  padding: 20px;
  border-radius: 18px;
  overflow: hidden;
  background: linear-gradient(160deg, #1a1f2e 0%, #252a3e 50%, #1a1f2e 100%);
  border: 1px solid rgba(100, 150, 255, 0.12);
  transition: all 0.25s ease;
}

.achievement-card.unlocked {
  border-color: rgba(232, 185, 35, 0.45);
  box-shadow: 0 0 24px rgba(232, 185, 35, 0.08);
}

.achievement-card.locked {
  opacity: 0.62;
  filter: grayscale(0.45);
}

.achievement-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32);
}

.achievement-icon {
  width: 58px;
  height: 58px;
  flex: 0 0 58px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30px;
  background: rgba(139, 92, 246, 0.12);
  border: 1px solid rgba(139, 92, 246, 0.25);
}

.achievement-card.unlocked .achievement-icon {
  background: rgba(232, 185, 35, 0.14);
  border-color: rgba(232, 185, 35, 0.35);
}

.achievement-info {
  flex: 1;
  min-width: 0;
}

.achievement-info h3 {
  margin: 0 0 8px;
  font-size: 18px;
  color: #e8f4ff;
}

.achievement-info p {
  margin: 0 0 14px;
  color: rgba(180, 205, 235, 0.7);
  font-size: 13px;
}

.progress-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  color: rgba(180, 205, 235, 0.72);
  font-size: 12px;
}

.progress-bar {
  height: 8px;
  border-radius: 999px;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.08);
}

.progress-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #8b5cf6, #48dbfb);
  transition: width 0.3s ease;
}

.achievement-card.unlocked .progress-fill {
  background: linear-gradient(90deg, #e8b923, #48dbfb);
}

.unlock-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 8px;
  font-size: 10px;
  font-weight: 800;
  border-radius: 999px;
  color: #1a1a1a;
  background: linear-gradient(135deg, #e8b923, #feca57);
  letter-spacing: 1px;
}

@media (max-width: 768px) {
  .stats-card {
    grid-template-columns: repeat(2, 1fr);
  }

  .achievement-grid {
    grid-template-columns: 1fr;
  }
}
</style>