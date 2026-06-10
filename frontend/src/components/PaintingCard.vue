
<template>
  <div class="game-card" @click="goToDetail">
    <!-- 卡牌主体 -->
    <div class="card-inner">
      <!-- 彩虹边框光效 -->
      <div class="card-border-glow"></div>

      <!-- 左上角：编号 -->
      <div class="card-id-badge">
        <span class="id-text">{{ painting.id || '??' }}</span>
      </div>

      <!-- 右上角：属性值 -->
      <div class="card-attr-corner">
        <div class="attr-hex">
          <span class="attr-num">{{ formatNumber(painting.view_count) }}</span>
        </div>
      </div>

      <!-- 收藏按钮 -->
      <button class="card-fav-btn" :class="{ favorited: isFav }" @click.stop="toggleFav" :title="isFav ? '取消收藏' : '收藏'">
        <svg viewBox="0 0 24 24" class="fav-icon" v-if="isFav">
          <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="currentColor"/>
        </svg>
        <svg viewBox="0 0 24 24" class="fav-icon" v-else>
          <path d="M16.5 3c-1.74 0-3.41.81-4.5 2.09C10.91 3.81 9.24 3 7.5 3 4.42 3 2 5.42 2 8.5c0 3.78 3.4 6.86 8.55 11.54L12 21.35l1.45-1.32C18.6 15.36 22 12.28 22 8.5 22 5.42 19.58 3 16.5 3zm-4.4 15.55l-.1.1-.1-.1C7.14 14.24 4 11.39 4 8.5 4 6.5 5.5 5 7.5 5c1.54 0 3.04.99 3.57 2.36h1.87C13.46 5.99 14.96 5 16.5 5c2 0 3.5 1.5 3.5 3.5 0 2.89-3.14 5.74-7.9 10.05z" fill="currentColor"/>
        </svg>
      </button>

      <!-- 卡牌图片区 -->
      <div class="card-art-area">
        <img
          v-if="hasImage && !imageError"
          :src="painting.image_url"
          :alt="painting.title"
          @error="handleImageError"
          class="card-art"
        />
        <div v-else class="card-art-placeholder">
          <div class="placeholder-pixel-art">
            <span class="px-block px-b1"></span>
            <span class="px-block px-b2"></span>
            <span class="px-block px-b3"></span>
            <span class="px-block px-b4"></span>
            <span class="px-block px-b5"></span>
            <span class="px-block px-b6"></span>
            <span class="px-block px-b7"></span>
            <span class="px-block px-b8"></span>
          </div>
        </div>
        <!-- 底部渐变遮罩 -->
        <div class="art-bottom-fade"></div>
      </div>

      <!-- 卡牌信息区 -->
      <div class="card-info-area">
        <!-- 技能描述 -->
        <div class="card-skill-box">
          <p class="skill-text">{{ truncateText(painting.description, 60) }}</p>
        </div>

        <!-- 底部：名称 + 费用 + 属性 -->
        <div class="card-bottom-bar">
          <!-- 左下：防御/生命 -->
          <div class="stat-shield">
            <span class="shield-icon">◆</span>
            <span class="shield-val">{{ formatNumber(painting.likes_count || 0) }}</span>
          </div>

          <!-- 中间：名称 -->
          <div class="card-name-area">
            <div class="cost-dots">
              <span class="cost-dot" v-for="n in costDots" :key="n"></span>
            </div>
            <span class="card-title">{{ truncateText(painting.title, 12) }}</span>
          </div>

          <!-- 右下：攻击 -->
          <div class="stat-sword">
            <span class="sword-icon">⚔</span>
            <span class="sword-val">{{ getCategoryPower(painting.category) }}</span>
          </div>
        </div>
      </div>

      <!-- 像素装饰角标 -->
      <div class="pixel-corner pixel-tl"></div>
      <div class="pixel-corner pixel-tr"></div>
      <div class="pixel-corner pixel-bl"></div>
      <div class="pixel-corner pixel-br"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { formatDate, formatNumber, truncateText } from '@/utils/format'
import { favoriteApi } from '@/api'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const props = defineProps({
  painting: {
    type: Object,
    required: true
  }
})

const imageError = ref(false)

const hasImage = computed(() => {
  const url = props.painting.image_url
  return url && typeof url === 'string' && url.trim().length > 0
})

// 根据分类生成费用点数（1-5）
const costDots = computed(() => {
  const cat = props.painting.category || ''
  if (cat.includes('War')) return 4
  if (cat.includes('Forza')) return 3
  return 2
})

// 根据分类生成攻击力
function getCategoryPower(category) {
  if (!category) return '3'
  if (category.includes('War')) return '5'
  if (category.includes('Forza')) return '4'
  return '3'
}

const handleImageError = () => {
  imageError.value = true
}

const goToDetail = () => {
  router.push(`/paintings/${props.painting.id}`)
}

// ===== 收藏功能 =====
const isFav = ref(false)

const checkFav = async () => {
  if (!userStore.isAuthenticated) return
  try {
    const res = await favoriteApi.check('painting', props.painting.id)
    isFav.value = res.favorited
  } catch {}
}

const toggleFav = async () => {
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }
  try {
    if (isFav.value) {
      await favoriteApi.remove('painting', props.painting.id)
      isFav.value = false
      ElMessage.success('已取消收藏')
    } else {
      await favoriteApi.add('painting', props.painting.id)
      isFav.value = true
      ElMessage.success('收藏成功')
    }
  } catch (e) {
    const msg = e?.response?.data?.detail
    if (msg === '已收藏' || msg === '未收藏') {
      isFav.value = !isFav.value
    }
    ElMessage.error(msg || '操作失败')
  }
}

onMounted(() => {
  checkFav()
})
</script>

<style scoped>
.game-card {
  cursor: pointer;
  width: 100%;
  transition: transform 0.3s ease, filter 0.3s ease;
  position: relative;
}

.game-card:hover {
  transform: translateY(-6px) scale(1.03);
  filter: brightness(1.05);
}

/* ===== 卡牌主体 ===== */
.card-inner {
  position: relative;
  border-radius: 10px;
  overflow: hidden;
  background: linear-gradient(160deg, #0d1b2a 0%, #1b2838 50%, #0a1628 100%);
  box-shadow:
    0 2px 8px rgba(0, 0, 0, 0.5),
    0 8px 24px rgba(0, 0, 0, 0.3);
  aspect-ratio: 3 / 4;
  display: flex;
  flex-direction: column;
}

/* ===== 彩虹边框光效 ===== */
.card-border-glow {
  position: absolute;
  inset: 0;
  border-radius: 10px;
  border: 2px solid transparent;
  background: linear-gradient(var(--card-angle, 0deg), #ff6b9d, #c44dff, #6c5ce7, #00d2ff, #01ffc3, #ff6b9d) border-box;
  -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  z-index: 3;
  pointer-events: none;
  opacity: 0.7;
  transition: opacity 0.3s ease;
}

.game-card:hover .card-border-glow {
  opacity: 1;
  animation: borderRotate 3s linear infinite;
}

@keyframes borderRotate {
  0% { --card-angle: 0deg; }
  100% { --card-angle: 360deg; }
}

@property --card-angle {
  syntax: '<angle>';
  initial-value: 0deg;
  inherits: false;
}

/* ===== 左上角编号 ===== */
.card-id-badge {
  position: absolute;
  top: 8px;
  left: 8px;
  width: 30px;
  height: 30px;
  background: linear-gradient(135deg, #e74c3c, #c0392b);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 4;
  box-shadow: 0 2px 6px rgba(231, 76, 60, 0.5);
  border: 2px solid rgba(255, 255, 255, 0.2);
}

.id-text {
  font-family: var(--font-pixel);
  font-size: 14px;
  font-weight: bold;
  color: #fff;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

/* ===== 右上角属性 ===== */
.card-attr-corner {
  position: absolute;
  top: 8px;
  right: 8px;
  z-index: 4;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.attr-hex {
  width: 28px;
  height: 28px;
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 4px rgba(109, 40, 217, 0.5);
}

.attr-num {
  font-family: var(--font-pixel);
  font-size: 12px;
  color: #fff;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

/* ===== 收藏按钮 ===== */
.card-fav-btn {
  position: absolute;
  top: 8px;
  right: 48px;
  width: 36px;
  height: 36px;
  z-index: 10;
  background: rgba(0, 0, 0, 0.65);
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  backdrop-filter: blur(6px);
  transition: all 0.25s ease;
  opacity: 1;
}

.card-fav-btn:hover {
  border-color: rgba(255, 107, 157, 0.8);
  background: rgba(231, 76, 60, 0.3);
  box-shadow: 0 0 16px rgba(255, 107, 157, 0.4);
  transform: scale(1.1);
}

.card-fav-btn.favorited {
  border-color: #ff6b9d;
  background: rgba(255, 107, 157, 0.25);
  box-shadow: 0 0 14px rgba(255, 107, 157, 0.35);
  animation: favPulse 2s ease-in-out infinite;
}

.card-fav-btn.favorited .fav-icon {
  color: #ff6b9d;
  filter: drop-shadow(0 0 6px rgba(255, 107, 157, 0.6));
}

@keyframes favPulse {
  0%, 100% { box-shadow: 0 0 14px rgba(255, 107, 157, 0.35); }
  50% { box-shadow: 0 0 24px rgba(255, 107, 157, 0.6); }
}

.fav-icon {
  width: 20px;
  height: 20px;
  color: rgba(255, 255, 255, 0.6);
  transition: all 0.25s ease;
}

.card-fav-btn:hover .fav-icon {
  color: #ff6b9d;
  filter: drop-shadow(0 0 6px rgba(255, 107, 157, 0.6));
  transform: scale(1.15);
}

.card-fav-btn:active {
  transform: scale(0.9);
}

/* ===== 卡牌图片区 ===== */
.card-art-area {
  position: relative;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

.card-art {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.4s ease;
}

.game-card:hover .card-art {
  transform: scale(1.06);
}

/* 图片占位 - 像素风 */
.card-art-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(180deg, #0d1b2a 0%, #162032 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.placeholder-pixel-art {
  display: grid;
  grid-template-columns: repeat(4, 8px);
  grid-template-rows: repeat(2, 8px);
  gap: 2px;
}

.px-block {
  display: block;
  image-rendering: pixelated;
}

.px-b1 { background: #6c5ce7; }
.px-b2 { background: #a29bfe; }
.px-b3 { background: #00d2ff; }
.px-b4 { background: #01ffc3; }
.px-b5 { background: #ff6b9d; }
.px-b6 { background: #fdcb6e; }
.px-b7 { background: #6c5ce7; }
.px-b8 { background: #00d2ff; }

/* 底部渐变遮罩 */
.art-bottom-fade {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: linear-gradient(transparent, #0d1b2a);
  pointer-events: none;
}

/* ===== 卡牌信息区 ===== */
.card-info-area {
  padding: 0 10px 10px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  position: relative;
  z-index: 2;
}

/* 技能描述框 */
.card-skill-box {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 6px;
  padding: 8px 10px;
  min-height: 80px;
}

.skill-text {
  font-family: var(--font-pixel);
  font-size: 17px;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.6;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  letter-spacing: 0.5px;
  text-align: center;
}

/* ===== 底部栏 ===== */
.card-bottom-bar {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding-top: 4px;
}

/* 左下：防御盾 */
.stat-shield {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.shield-icon {
  font-size: 16px;
  color: #8b5cf6;
  filter: drop-shadow(0 0 4px rgba(139, 92, 246, 0.5));
  line-height: 1;
}

.shield-val {
  font-family: var(--font-pixel);
  font-size: 16px;
  font-weight: bold;
  color: #c4b5fd;
  text-shadow: 0 0 6px rgba(139, 92, 246, 0.4);
}

/* 中间：名称+费用 */
.card-name-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
}

.cost-dots {
  display: flex;
  gap: 4px;
}

.cost-dot {
  width: 8px;
  height: 8px;
  background: linear-gradient(135deg, #00d2ff, #01ffc3);
  border-radius: 50%;
  box-shadow: 0 0 4px rgba(0, 210, 255, 0.5);
  image-rendering: pixelated;
}

.card-title {
  font-family: var(--font-pixel);
  font-size: 32px;
  font-weight: bold;
  color: #e8f4ff;
  text-shadow: 0 0 8px rgba(232, 244, 255, 0.3);
  letter-spacing: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 200px;
  text-align: center;
}

/* 右下：攻击剑 */
.stat-sword {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.sword-icon {
  font-size: 16px;
  color: #e74c3c;
  filter: drop-shadow(0 0 4px rgba(231, 76, 60, 0.5));
  line-height: 1;
}

.sword-val {
  font-family: var(--font-pixel);
  font-size: 16px;
  font-weight: bold;
  color: #ffa8a8;
  text-shadow: 0 0 6px rgba(231, 76, 60, 0.4);
}

/* ===== 像素装饰角标 ===== */
.pixel-corner {
  position: absolute;
  width: 6px;
  height: 6px;
  z-index: 5;
  image-rendering: pixelated;
}

.pixel-tl {
  top: 0;
  left: 0;
  border-top: 2px solid rgba(0, 210, 255, 0.6);
  border-left: 2px solid rgba(0, 210, 255, 0.6);
}

.pixel-tr {
  top: 0;
  right: 0;
  border-top: 2px solid rgba(255, 107, 157, 0.6);
  border-right: 2px solid rgba(255, 107, 157, 0.6);
}

.pixel-bl {
  bottom: 0;
  left: 0;
  border-bottom: 2px solid rgba(1, 255, 195, 0.6);
  border-left: 2px solid rgba(1, 255, 195, 0.6);
}

.pixel-br {
  bottom: 0;
  right: 0;
  border-bottom: 2px solid rgba(139, 92, 246, 0.6);
  border-right: 2px solid rgba(139, 92, 246, 0.6);
}

/* ===== 悬停全息光效 ===== */
.card-inner::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 60%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.06),
    rgba(0, 210, 255, 0.1),
    rgba(139, 92, 246, 0.08),
    rgba(255, 255, 255, 0.06),
    transparent
  );
  z-index: 6;
  pointer-events: none;
  transition: left 0.5s ease;
}

.game-card:hover .card-inner::before {
  left: 150%;
}

/* ===== 像素扫描线纹理 ===== */
.card-inner::after {
  content: '';
  position: absolute;
  inset: 0;
  background:
    repeating-linear-gradient(
      0deg,
      transparent,
      transparent 3px,
      rgba(255, 255, 255, 0.015) 3px,
      rgba(255, 255, 255, 0.015) 4px
    );
  pointer-events: none;
  z-index: 5;
  opacity: 0;
  transition: opacity 0.3s ease;
  border-radius: 10px;
}

.game-card:hover .card-inner::after {
  opacity: 1;
}
</style>
