<template>
  <div class="favorites-page">
    <div class="page-header">
      <h1>我的收藏</h1>
      <div class="filter-bar">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="filter-pill"
          :class="{ active: activeTab === tab.key }"
          @click="activeTab = tab.key"
        >
          <span class="pill-label">{{ tab.label }}</span>
          <span class="pill-count">{{ tab.count }}</span>
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading-wrap">
      <el-icon class="is-loading"><Loading /></el-icon> 加载中...
    </div>

    <el-empty v-else-if="!items.length" description="暂无收藏" />

    <div v-else class="items-grid">
      <div v-for="item in items" :key="item.id" class="tape-card" @click="goDetail(item)">
        <!-- 磁带外壳 -->
        <div class="tape-shell">
          <!-- 顶部标签区 -->
          <div class="tape-label">
            <div class="label-stripe label-stripe-1"></div>
            <div class="label-stripe label-stripe-2"></div>
            <div class="label-stripe label-stripe-3"></div>
            <span class="label-type">{{ item.target_type === 'painting' ? '🖼 PAINTING' : '📼 VIDEO' }}</span>
          </div>

          <!-- 磁带窗口 - 封面图 -->
          <div class="tape-window">
            <div class="window-bezel">
              <img :src="item.image_url || item.cover_url" :alt="item.title" />
              <!-- 扫描线效果 -->
              <div class="scanlines"></div>
            </div>
          </div>

          <!-- 磁带卷轴孔 -->
          <div class="tape-reels">
            <div class="reel reel-left">
              <div class="reel-ring"></div>
              <div class="reel-dot"></div>
            </div>
            <div class="reel-separator"></div>
            <div class="reel reel-right">
              <div class="reel-ring"></div>
              <div class="reel-dot"></div>
            </div>
          </div>

          <!-- 底部标签 - 标题 -->
          <div class="tape-title-area">
            <div class="title-scroll">
              <span class="title-text">{{ item.title }}</span>
            </div>
            <div class="title-author">by {{ item.owner_name }}</div>
          </div>
        </div>

        <!-- 磁带底部操作栏 -->
        <div class="tape-footer">
          <span class="views-count"><el-icon><View /></el-icon> {{ item.view_count }}</span>
          <button class="eject-btn" @click.stop="removeFav(item)" title="取消收藏">
            <svg viewBox="0 0 24 24" class="eject-icon">
              <path d="M5 14h14v2H5zM12 3l-7 9h14z" fill="currentColor"/>
            </svg>
            <span>取出</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { favoriteApi } from '@/api'
import { ElMessage } from 'element-plus'
import { View, Loading } from '@element-plus/icons-vue'

const router = useRouter()
const activeTab = ref('all')
const items = ref([])
const loading = ref(false)
const counts = ref({ total: 0, paintings: 0, videos: 0 })

const tabs = computed(() => [
  { key: 'all', label: '全部', count: counts.value.total },
  { key: 'painting', label: '作品', count: counts.value.paintings },
  { key: 'video', label: '视频', count: counts.value.videos },
])

const fetchData = async () => {
  loading.value = true
  try {
    const type = activeTab.value === 'all' ? undefined : activeTab.value
    const [listRes, countRes] = await Promise.all([
      favoriteApi.getList(type),
      favoriteApi.getCount()
    ])
    items.value = listRes || []
    counts.value = countRes || { total: 0, paintings: 0, videos: 0 }
  } catch {
    ElMessage.error('加载收藏失败')
  } finally {
    loading.value = false
  }
}

const removeFav = async (item) => {
  try {
    await favoriteApi.remove(item.target_type, item.target_id)
    ElMessage.success('收藏已取出')
    await fetchData()
  } catch {}
}

const goDetail = (item) => {
  if (item.target_type === 'painting') {
    router.push(`/paintings/${item.target_id}`)
  } else {
    router.push(`/videos/${item.target_id}`)
  }
}

watch(activeTab, fetchData)
onMounted(fetchData)
</script>

<style scoped>
/* ====== 像素字体 ====== */
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');

.favorites-page {
  max-width: 1100px;
  margin: 0 auto;
  padding: 24px;
}

.page-header {
  text-align: center;
  margin-bottom: 36px;
}

.page-header h1 {
  font-size: 36px;
  font-weight: 800;
  color: #fff;
  margin-bottom: 20px;
  text-shadow: 0 0 20px rgba(138, 43, 226, 0.5), 0 2px 4px rgba(0,0,0,0.5);
}

/* ====== 筛选胶囊按钮栏 ====== */
.filter-bar {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

.filter-pill {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 24px;
  background: rgba(26, 26, 46, 0.8);
  border: 2px solid #3a3a5a;
  border-radius: 30px;
  color: #8a8aaa;
  font-family: 'Press Start 2P', monospace;
  font-size: 17px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
  position: relative;
  top: 0;
  backdrop-filter: blur(10px);
  box-shadow:
    0 3px 0 rgba(0, 0, 0, 0.3),
    0 4px 12px rgba(0, 0, 0, 0.2);
  user-select: none;
}

.filter-pill::before {
  content: '';
  position: absolute;
  inset: -3px;
  border-radius: 33px;
  background: linear-gradient(135deg, rgba(138, 86, 226, 0), rgba(29, 209, 161, 0));
  z-index: -1;
  transition: all 0.25s;
}

.filter-pill:hover {
  border-color: #5a5a7a;
  color: #c0c0e0;
  transform: translateY(-2px);
  box-shadow:
    0 5px 0 rgba(0, 0, 0, 0.3),
    0 8px 20px rgba(138, 43, 226, 0.15);
}

.filter-pill:active {
  top: 2px;
  box-shadow: 0 1px 0 rgba(0, 0, 0, 0.3);
}

/* 激活状态 */
.filter-pill.active {
  background: rgba(42, 31, 74, 0.9);
  border-color: #8b5cf6;
  color: #fff;
  box-shadow:
    0 3px 0 rgba(107, 70, 193, 0.4),
    0 0 20px rgba(139, 92, 246, 0.3),
    0 4px 12px rgba(0, 0, 0, 0.2);
  transform: translateY(-1px);
}

.filter-pill.active::before {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.3), rgba(29, 209, 161, 0.2));
  filter: blur(4px);
  inset: -4px;
  border-radius: 34px;
}

.pill-label {
  letter-spacing: 1px;
}

.pill-count {
  background: rgba(0, 0, 0, 0.3);
  color: #1dd1a1;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 9px;
  min-width: 20px;
  text-align: center;
}

.filter-pill.active .pill-count {
  background: rgba(139, 92, 246, 0.3);
  color: #fff;
  box-shadow: 0 0 8px rgba(139, 92, 246, 0.3);
}

.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 28px;
  padding: 10px 0;
}

/* ====== 磁带卡片 ====== */
.tape-card {
  cursor: pointer;
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), filter 0.25s;
  filter: drop-shadow(0 6px 16px rgba(0,0,0,0.5));
  position: relative;
}

.tape-card:hover {
  transform: translateY(-6px) scale(1.03);
  filter: drop-shadow(0 12px 28px rgba(138, 43, 226, 0.35));
}

/* 磁带外壳 */
.tape-shell {
  background: linear-gradient(180deg, #2a2a3a 0%, #1a1a2e 30%, #1a1a2e 85%, #2d1f4a 100%);
  border: 3px solid #3a3a5a;
  border-radius: 6px;
  padding: 0;
  position: relative;
  overflow: hidden;
  clip-path: polygon(
    0% 6px, 6px 0%, calc(100% - 6px) 0%, 100% 6px,
    100% calc(100% - 6px), calc(100% - 6px) 100%,
    6px 100%, 0% calc(100% - 6px)
  );
  image-rendering: pixelated;
}

.tape-shell::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(255,255,255,0.008) 2px,
    rgba(255,255,255,0.008) 4px
  );
  pointer-events: none;
  z-index: 5;
}

.tape-shell::after {
  content: '';
  position: absolute;
  top: 2px; left: 2px; right: 2px; bottom: 2px;
  border: 1px solid rgba(138, 86, 226, 0.2);
  border-radius: 3px;
  pointer-events: none;
  z-index: 4;
}

/* 顶部标签 - 彩色条纹区 */
.tape-label {
  position: relative;
  padding: 8px 12px;
  background: linear-gradient(90deg, #1a1a2e 0%, #2a1f4a 50%, #1a1a2e 100%);
  border-bottom: 2px solid #3a3a5a;
  display: flex;
  align-items: center;
  gap: 8px;
  overflow: hidden;
  z-index: 2;
}

.label-stripe {
  position: absolute;
  right: 0;
  width: 40%;
  height: 100%;
  opacity: 0.12;
}

.label-stripe-1 { background: #ff6b9d; clip-path: polygon(60% 0, 100% 0, 100% 100%, 50% 100%); }
.label-stripe-2 { background: #1dd1a1; clip-path: polygon(75% 0, 100% 0, 100% 100%, 70% 100%); }
.label-stripe-3 { background: #8b5cf6; clip-path: polygon(90% 0, 100% 0, 100% 100%, 85% 100%); }

.label-type {
  font-family: 'Press Start 2P', monospace;
  font-size: 9px;
  color: #1dd1a1;
  text-shadow: 0 0 8px rgba(29, 209, 161, 0.4);
  letter-spacing: 1px;
  position: relative;
  z-index: 1;
}

/* 磁带窗口 - 封面图 */
.tape-window {
  padding: 10px 12px;
  display: flex;
  justify-content: center;
  z-index: 2;
  position: relative;
}

.window-bezel {
  width: 100%;
  height: 170px;
  border-radius: 4px;
  overflow: hidden;
  border: 3px solid #2d2d45;
  background: #0d0d1a;
  position: relative;
  box-shadow:
    inset 0 0 0 2px rgba(138, 86, 226, 0.15),
    inset 0 0 20px rgba(0, 0, 0, 0.5);
}

.window-bezel img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  image-rendering: auto;
}

.scanlines {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0, 0, 0, 0.12) 2px,
    rgba(0, 0, 0, 0.12) 4px
  );
  pointer-events: none;
}

.tape-window::before {
  content: '';
  position: absolute;
  top: 8px;
  left: 50%;
  transform: translateX(-50%);
  width: 40px;
  height: 6px;
  background: rgba(138, 86, 226, 0.2);
  border-radius: 2px;
  z-index: 3;
}

/* 磁带卷轴 */
.tape-reels {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  padding: 6px 0 10px;
  z-index: 2;
  position: relative;
}

.reel {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3a3a5a, #2a2a45);
  border: 2px solid #4a4a6a;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  box-shadow: inset 0 0 6px rgba(0,0,0,0.4);
}

.reel-ring {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  border: 1.5px solid rgba(138, 86, 226, 0.3);
  position: absolute;
}

.reel-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: rgba(138, 86, 226, 0.5);
}

.reel-separator {
  width: 16px;
  height: 2px;
  background: linear-gradient(90deg, transparent, rgba(138, 86, 226, 0.2), transparent);
}

/* 底部标题区 */
.tape-title-area {
  padding: 6px 12px 10px;
  border-top: 2px solid #3a3a5a;
  background: linear-gradient(180deg, rgba(26, 26, 46, 0.9), #1a1a2e);
  z-index: 2;
  position: relative;
}

.title-scroll {
  overflow: hidden;
  white-space: nowrap;
  margin-bottom: 4px;
}

.title-text {
  font-size: 14px;
  font-weight: 700;
  color: #e0d8ff;
  text-shadow: 0 0 6px rgba(138, 86, 226, 0.3);
}

.title-author {
  font-size: 11px;
  color: #7a6aaa;
  font-weight: 500;
}

/* 磁带底部操作栏 */
.tape-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
  background: linear-gradient(180deg, #1a1a2e, #2d1f4a);
  border-top: 2px solid #3a3a5a;
  border-radius: 0 0 4px 4px;
}

.views-count {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #00e5ff;
  font-family: 'Press Start 2P', monospace;
}

.views-count .el-icon {
  font-size: 14px;
}

.eject-btn {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 5px 12px;
  background: linear-gradient(180deg, #e74c3c, #c0392b);
  border: 2px solid #a93226;
  border-radius: 4px;
  color: #fff;
  font-size: 11px;
  font-family: 'Press Start 2P', monospace;
  cursor: pointer;
  transition: all 0.15s;
  box-shadow:
    0 3px 0 #8b1f1f,
    0 4px 8px rgba(231, 76, 60, 0.3);
  position: relative;
  top: 0;
}

.eject-btn:hover {
  background: linear-gradient(180deg, #ff5c4a, #e74c3c);
  box-shadow:
    0 3px 0 #8b1f1f,
    0 6px 14px rgba(231, 76, 60, 0.5);
}

.eject-btn:active {
  top: 2px;
  box-shadow:
    0 1px 0 #8b1f1f,
    0 2px 6px rgba(231, 76, 60, 0.3);
}

.eject-icon {
  width: 14px;
  height: 14px;
}

/* 悬停时卷轴旋转 */
.tape-card:hover .reel-left .reel-ring {
  animation: spinReel 2s linear infinite;
}

.tape-card:hover .reel-right .reel-ring {
  animation: spinReel 2s linear infinite reverse;
}

@keyframes spinReel {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.loading-wrap {
  text-align: center;
  padding: 60px 0;
  color: #999;
}
</style>