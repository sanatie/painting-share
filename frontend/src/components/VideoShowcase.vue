<template>
  <div class="video-showcase">
    <!-- 标题栏 -->
    <div class="showcase-header">
      <div class="header-left">
        <div class="header-icon">
          <svg viewBox="0 0 24 24" fill="currentColor">
            <path d="M10 16.5l6-4.5-6-4.5v9zM12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8z"/>
          </svg>
        </div>
        <h3 class="showcase-title">展示视频</h3>
      </div>
      <div class="header-tabs">
        <span
          v-for="tab in tabs"
          :key="tab.key"
          class="tab-item"
          :class="{ active: currentTab === tab.key }"
          @click="currentTab = tab.key"
        >
          {{ tab.label }}
        </span>
      </div>
    </div>

    <!-- 主视频区域 -->
    <div class="main-video" @click="playVideo(mainVideo)">
      <div class="video-cover">
        <img :src="mainVideo.cover" :alt="mainVideo.title" />
        <div class="video-overlay">
          <div class="play-btn-large">
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M8 5v14l11-7z"/>
            </svg>
          </div>
          <div class="video-duration">{{ mainVideo.duration }}</div>
        </div>
        <div class="video-stats-overlay">
          <span class="stat-item">
            <el-icon><View /></el-icon>
            {{ formatNumber(mainVideo.views) }}
          </span>
          <span class="stat-item">
            <el-icon><ChatDotRound /></el-icon>
            {{ formatNumber(mainVideo.comments) }}
          </span>
        </div>
      </div>
      <div class="video-info">
        <h4 class="video-title">{{ mainVideo.title }}</h4>
        <div class="video-meta">
          <span class="author">
            <img :src="mainVideo.authorAvatar" class="author-avatar" />
            {{ mainVideo.author }}
          </span>
          <span class="time">{{ mainVideo.time }}</span>
        </div>
      </div>
    </div>

    <!-- 视频列表 -->
    <div class="video-list">
      <div
        v-for="video in filteredVideos"
        :key="video.id"
        class="video-item"
        @click="playVideo(video)"
      >
        <div class="item-cover">
          <img :src="video.cover" :alt="video.title" />
          <div class="item-duration">{{ video.duration }}</div>
          <div class="item-overlay">
            <div class="play-btn-small">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M8 5v14l11-7z"/>
              </svg>
            </div>
          </div>
        </div>
        <div class="item-info">
          <h5 class="item-title">{{ video.title }}</h5>
          <div class="item-meta">
            <span class="item-author">{{ video.author }}</span>
            <span class="item-views">
              <el-icon><View /></el-icon>
              {{ formatNumber(video.views) }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 查看更多 -->
    <div class="show-more" @click="showMore">
      <span>查看更多</span>
      <el-icon><ArrowRight /></el-icon>
    </div>

    <!-- 视频播放弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      width="800px"
      :show-close="true"
      class="video-dialog"
      destroy-on-close
    >
      <template #header>
        <span class="dialog-title">{{ currentVideo?.title }}</span>
      </template>
      <div class="video-player">
        <video
          v-if="currentVideo"
          ref="videoRef"
          :src="currentVideo.url"
          controls
          autoplay
          class="player-video"
        ></video>
      </div>
      <div class="video-detail">
        <div class="detail-author">
          <img :src="currentVideo?.authorAvatar" class="detail-avatar" />
          <span>{{ currentVideo?.author }}</span>
        </div>
        <p class="detail-desc">{{ currentVideo?.description }}</p>
        <div class="detail-stats">
          <span><el-icon><View /></el-icon> {{ formatNumber(currentVideo?.views || 0) }} 播放</span>
          <span><el-icon><ChatDotRound /></el-icon> {{ formatNumber(currentVideo?.comments || 0) }} 弹幕</span>
          <span><el-icon><Star /></el-icon> {{ formatNumber(currentVideo?.likes || 0) }} 点赞</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { View, ChatDotRound, ArrowRight, Star } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const tabs = [
  { key: 'all', label: '全部' },
  { key: 'tutorial', label: '教程' },
  { key: 'showcase', label: '展示' },
  { key: 'review', label: '评测' }
]

const currentTab = ref('all')
const dialogVisible = ref(false)
const currentVideo = ref(null)
const videoRef = ref(null)

// 演示视频数据
const videos = [
  {
    id: 1,
    title: '【涂装教程】从零开始制作 War Thunder 战机涂装',
    cover: 'https://images.unsplash.com/photo-1558618666-fcd25c85f82e?w=400&h=225&fit=crop',
    url: 'https://www.w3schools.com/html/mov_bbb.mp4',
    duration: '15:32',
    views: 12580,
    comments: 342,
    likes: 2156,
    author: '涂装大师',
    authorAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=master',
    time: '2天前',
    description: '本教程详细讲解如何在 War Thunder 中从零开始制作一款精美的战机涂装，包括贴图绘制、UV展开、导入游戏等完整流程。',
    category: 'tutorial'
  },
  {
    id: 2,
    title: 'Forza Horizon 5 顶级超跑涂装展示合集',
    cover: 'https://images.unsplash.com/photo-1544636331-e26879cd4d9b?w=400&h=225&fit=crop',
    url: 'https://www.w3schools.com/html/mov_bbb.mp4',
    duration: '08:45',
    views: 8930,
    comments: 156,
    likes: 1240,
    author: '赛车涂装师',
    authorAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=racer',
    time: '5天前',
    description: '精选 Forza Horizon 5 中最受欢迎的顶级超跑涂装作品，每一款都是艺术品！',
    category: 'showcase'
  },
  {
    id: 3,
    title: '【评测】2024年最佳涂装工具对比测试',
    cover: 'https://images.unsplash.com/photo-1611162617474-5b21e879e113?w=400&h=225&fit=crop',
    url: 'https://www.w3schools.com/html/mov_bbb.mp4',
    duration: '12:18',
    views: 5620,
    comments: 89,
    likes: 780,
    author: '游戏评测君',
    authorAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=reviewer',
    time: '1周前',
    description: '对比测试市面上主流的涂装制作工具，帮你找到最适合自己的那一款。',
    category: 'review'
  },
  {
    id: 4,
    title: '手把手教你制作霓虹赛博朋克风格涂装',
    cover: 'https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=400&h=225&fit=crop',
    url: 'https://www.w3schools.com/html/mov_bbb.mp4',
    duration: '20:05',
    views: 15230,
    comments: 456,
    likes: 3210,
    author: '霓虹工坊',
    authorAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=neon',
    time: '3天前',
    description: '赛博朋克风格涂装制作全攻略，从配色到细节处理，打造属于你的未来战车！',
    category: 'tutorial'
  },
  {
    id: 5,
    title: '二战经典战机历史涂装还原展示',
    cover: 'https://images.unsplash.com/photo-1589254065878-42c9da997008?w=400&h=225&fit=crop',
    url: 'https://www.w3schools.com/html/mov_bbb.mp4',
    duration: '06:30',
    views: 9870,
    comments: 234,
    likes: 1890,
    author: '历史涂装馆',
    authorAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=history',
    time: '1周前',
    description: '还原二战时期经典战机的历史涂装，每一款都有真实的历史背景故事。',
    category: 'showcase'
  },
  {
    id: 6,
    title: '【进阶技巧】涂装中的光影与质感表现',
    cover: 'https://images.unsplash.com/photo-1614728263952-84ea256f9679?w=400&h=225&fit=crop',
    url: 'https://www.w3schools.com/html/mov_bbb.mp4',
    duration: '18:22',
    views: 6780,
    comments: 178,
    likes: 1450,
    author: '光影魔术师',
    authorAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=light',
    time: '4天前',
    description: '深入讲解如何在涂装中表现真实的光影效果和材质质感，让你的作品更加逼真。',
    category: 'tutorial'
  }
]

const mainVideo = computed(() => videos[0])

const filteredVideos = computed(() => {
  if (currentTab.value === 'all') {
    return videos.slice(1)
  }
  return videos.filter(v => v.category === currentTab.value).slice(0, 5)
})

function formatNumber(num) {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toString()
}

function playVideo(video) {
  currentVideo.value = video
  dialogVisible.value = true
}

function showMore() {
  ElMessage.info('更多视频功能开发中...')
}
</script>

<style scoped>
.video-showcase {
  background: rgba(12, 24, 50, 0.8);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(100, 160, 220, 0.15);
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  color: #e0eaff;
}

/* 头部 */
.showcase-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(100, 160, 220, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-icon {
  width: 24px;
  height: 24px;
  color: #48dbfb;
}

.header-icon svg {
  width: 100%;
  height: 100%;
}

.showcase-title {
  font-size: 18px;
  font-weight: 700;
  color: #e8f4ff;
  margin: 0;
}

.header-tabs {
  display: flex;
  gap: 4px;
}

.tab-item {
  padding: 4px 12px;
  font-size: 13px;
  color: #7a9ab8;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.2s;
}

.tab-item:hover {
  color: #48dbfb;
  background: rgba(72, 219, 251, 0.08);
}

.tab-item.active {
  color: #48dbfb;
  background: rgba(72, 219, 251, 0.15);
}

/* 主视频 */
.main-video {
  cursor: pointer;
  margin-bottom: 16px;
  border-radius: 12px;
  overflow: hidden;
  transition: transform 0.2s;
}

.main-video:hover {
  transform: translateY(-2px);
}

.video-cover {
  position: relative;
  width: 100%;
  aspect-ratio: 16/9;
  overflow: hidden;
  border-radius: 12px;
}

.video-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}

.main-video:hover .video-cover img {
  transform: scale(1.05);
}

.video-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
  opacity: 0;
  transition: opacity 0.3s;
}

.main-video:hover .video-overlay {
  opacity: 1;
}

.play-btn-large {
  width: 60px;
  height: 60px;
  background: rgba(139, 92, 246, 0.9);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  transition: transform 0.2s;
}

.play-btn-large:hover {
  transform: scale(1.1);
}

.play-btn-large svg {
  width: 30px;
  height: 30px;
  margin-left: 4px;
}

.video-duration {
  position: absolute;
  bottom: 8px;
  right: 8px;
  padding: 2px 8px;
  background: rgba(0, 0, 0, 0.7);
  border-radius: 4px;
  font-size: 12px;
  color: #fff;
}

.video-stats-overlay {
  position: absolute;
  bottom: 8px;
  left: 8px;
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.9);
}

.video-stats-overlay .stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.video-info {
  padding: 12px 4px 4px;
}

.video-title {
  font-size: 15px;
  font-weight: 600;
  color: #e8f4ff;
  margin: 0 0 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.video-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  color: #7a9ab8;
}

.author {
  display: flex;
  align-items: center;
  gap: 6px;
}

.author-avatar {
  width: 20px;
  height: 20px;
  border-radius: 50%;
}

/* 视频列表 */
.video-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.video-item {
  display: flex;
  gap: 12px;
  cursor: pointer;
  padding: 8px;
  border-radius: 10px;
  transition: all 0.2s;
}

.video-item:hover {
  background: rgba(100, 160, 220, 0.08);
}

.item-cover {
  position: relative;
  width: 120px;
  height: 68px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
}

.item-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.item-duration {
  position: absolute;
  bottom: 4px;
  right: 4px;
  padding: 1px 6px;
  background: rgba(0, 0, 0, 0.7);
  border-radius: 3px;
  font-size: 11px;
  color: #fff;
}

.item-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.4);
  opacity: 0;
  transition: opacity 0.2s;
}

.video-item:hover .item-overlay {
  opacity: 1;
}

.play-btn-small {
  width: 32px;
  height: 32px;
  background: rgba(139, 92, 246, 0.9);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.play-btn-small svg {
  width: 16px;
  height: 16px;
  margin-left: 2px;
}

.item-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 2px 0;
}

.item-title {
  font-size: 14px;
  font-weight: 500;
  color: #e0eaff;
  margin: 0;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
  color: #5a7a98;
}

.item-views {
  display: flex;
  align-items: center;
  gap: 3px;
}

/* 查看更多 */
.show-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  margin-top: 16px;
  padding: 10px;
  font-size: 14px;
  color: #7a9ab8;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.2s;
  border-top: 1px solid rgba(100, 160, 220, 0.1);
}

.show-more:hover {
  color: #48dbfb;
  background: rgba(72, 219, 251, 0.05);
}

/* 弹窗 */
:deep(.video-dialog .el-dialog) {
  background: rgba(12, 24, 50, 0.95);
  -webkit-backdrop-filter: blur(20px);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(100, 160, 220, 0.2);
  border-radius: 16px;
}

:deep(.video-dialog .el-dialog__header) {
  border-bottom: 1px solid rgba(100, 160, 220, 0.1);
  padding: 16px 24px;
  margin: 0;
}

:deep(.video-dialog .el-dialog__title) {
  color: #e8f4ff;
  font-size: 16px;
  font-weight: 600;
}

:deep(.video-dialog .el-dialog__body) {
  padding: 0;
}

:deep(.video-dialog .el-dialog__headerbtn .el-dialog__close) {
  color: #7a9ab8;
}

:deep(.video-dialog .el-dialog__headerbtn:hover .el-dialog__close) {
  color: #48dbfb;
}

.video-player {
  width: 100%;
  aspect-ratio: 16/9;
  background: #000;
}

.player-video {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.video-detail {
  padding: 20px 24px;
}

.detail-author {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
  font-size: 15px;
  color: #e0eaff;
  font-weight: 500;
}

.detail-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
}

.detail-desc {
  font-size: 14px;
  color: #a0c0e0;
  line-height: 1.6;
  margin: 0 0 16px;
}

.detail-stats {
  display: flex;
  gap: 20px;
  font-size: 14px;
  color: #7a9ab8;
}

.detail-stats span {
  display: flex;
  align-items: center;
  gap: 6px;
}
</style>
