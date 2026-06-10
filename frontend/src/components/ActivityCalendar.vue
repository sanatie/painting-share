<template>
  <div class="activity-calendar">
    <!-- 统计概览 -->
    <div class="stats-overview">
      <div class="stat-item">
        <div class="stat-value">{{ stats.total_checkins }}</div>
        <div class="stat-label">累计签到</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.total_logins }}</div>
        <div class="stat-label">登录次数</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.total_publishes }}</div>
        <div class="stat-label">发布作品</div>
      </div>
      <div class="stat-item streak">
        <div class="stat-value">{{ stats.streak_days }}</div>
        <div class="stat-label">连续签到</div>
      </div>
    </div>

    <!-- 签到按钮 -->
    <div class="checkin-area" v-if="isAuthenticated">
      <el-button
        :type="todayChecked ? 'default' : 'primary'"
        :disabled="todayChecked || checking"
        @click="handleCheckin"
        class="checkin-btn"
        aria-label="签到"
      >
        <el-icon><Calendar /></el-icon>
        {{ todayChecked ? '今日已签到' : '每日签到' }}
      </el-button>
    </div>

    <!-- 图例 -->
    <div class="legend">
      <span class="legend-text">少</span>
      <span
        v-for="level in 5"
        :key="level"
        class="legend-cell"
        :style="{ backgroundColor: getColor(level - 1) }"
      ></span>
      <span class="legend-text">多</span>
    </div>

    <!-- 月份标签 -->
    <div class="month-labels">
      <span
        v-for="(month, idx) in monthLabels"
        :key="idx"
        class="month-label"
        :style="{ left: month.position + 'px' }"
      >
        {{ month.label }}
      </span>
    </div>

    <!-- 星期标签 + 热力图网格 -->
    <div class="calendar-grid">
      <div class="weekday-labels">
        <span v-for="day in weekdays" :key="day" class="weekday-label">{{ day }}</span>
      </div>
      <div class="heatmap-grid">
        <div
          v-for="(cell, idx) in gridCells"
          :key="idx"
          class="heatmap-cell"
          :style="{ backgroundColor: getCellColor(cell) }"
          :title="getCellTooltip(cell)"
        ></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import axios from 'axios'
import { activityApi } from '@/api'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const isAuthenticated = computed(() => userStore.isAuthenticated)

// 创建不触发401跳转的请求实例
const quietRequest = axios.create({
  baseURL: '/api',
  timeout: 10000
})
quietRequest.interceptors.request.use((config) => {
  const token = userStore.token
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
quietRequest.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // 静默处理所有错误
    return Promise.reject(error)
  }
)

const stats = ref({
  total_checkins: 0,
  total_logins: 0,
  total_publishes: 0,
  streak_days: 0,
  days: []
})

const todayChecked = ref(false)
const checking = ref(false)

const weekdays = ['一', '', '三', '', '五', '', '日']

// 颜色等级（浅蓝到深蓝渐变）
function getColor(level) {
  const colors = [
    'rgba(100, 160, 220, 0.08)',  // 0 - 空
    'rgba(100, 160, 220, 0.25)',  // 1
    'rgba(100, 160, 220, 0.45)',  // 2
    'rgba(100, 160, 220, 0.65)',  // 3
    'rgba(100, 160, 220, 0.85)',  // 4 - 最深
  ]
  return colors[Math.min(level, 4)]
}

function getCellColor(cell) {
  if (!cell) return getColor(0)
  return getColor(cell.total)
}

function getCellTooltip(cell) {
  if (!cell) return ''
  const parts = []
  if (cell.checkin) parts.push(`签到 ${cell.checkin} 次`)
  if (cell.login) parts.push(`登录 ${cell.login} 次`)
  if (cell.publish) parts.push(`发布 ${cell.publish} 次`)
  return parts.length ? `${cell.date}: ${parts.join('，')}` : `${cell.date}: 无活动`
}

// 构建网格数据（GitHub 风格：每列7天，从左到右按周排列）
const gridCells = computed(() => {
  const days = stats.value.days
  if (!days.length) return []

  // 计算起始周的偏移
  const firstDay = new Date(days[0].date)
  let startOffset = firstDay.getDay() - 1 // 周一=0
  if (startOffset < 0) startOffset = 6

  // 填充前面的空白
  const cells = []
  for (let i = 0; i < startOffset; i++) {
    cells.push(null)
  }

  // 添加日期数据
  days.forEach(day => {
    cells.push(day)
  })

  return cells
})

// 月份标签
const monthLabels = computed(() => {
  const days = stats.value.days
  if (!days.length) return []

  const labels = []
  let lastMonth = ''

  days.forEach((day, idx) => {
    const month = day.date.substring(0, 7) // YYYY-MM
    const monthNames = ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月']
    const monthNum = parseInt(month.split('-')[1])
    const label = monthNames[monthNum - 1]

    if (month !== lastMonth) {
      labels.push({
        label: label,
        position: idx * 13 // 每个格子13px宽
      })
      lastMonth = month
    }
  })

  return labels
})

async function fetchStats() {
  try {
    const res = await quietRequest.get('/activities/stats?days=365')
    stats.value = res
  } catch (error) {
    stats.value = { total_checkins: 0, total_logins: 0, total_publishes: 0, streak_days: 0, days: [] }
  }
}

async function fetchCheckinStatus() {
  try {
    const res = await quietRequest.get('/activities/checkin-status')
    todayChecked.value = res.today_checked
  } catch (error) {
    // 静默处理
  }
}

async function handleCheckin() {
  if (todayChecked.value) return
  checking.value = true
  try {
    const res = await activityApi.checkin()
    todayChecked.value = true
    ElMessage.success(res.message)
    await fetchStats()
  } catch (error) {
    ElMessage.error('签到失败')
  } finally {
    checking.value = false
  }
}

onMounted(() => {
  fetchStats()
  if (isAuthenticated.value) {
    fetchCheckinStatus()
  }
})

watch(isAuthenticated, (val) => {
  if (val) {
    fetchCheckinStatus()
    fetchStats()
  }
})
</script>

<style scoped>
.activity-calendar {
  padding: 24px;
  background: rgba(15, 30, 60, 0.75);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(100, 160, 220, 0.2);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  color: #e0eaff;
  margin-bottom: 24px;
  overflow-x: auto;
}

.stats-overview {
  display: flex;
  gap: 24px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.stat-item {
  text-align: center;
  min-width: 80px;
}

.stat-item.streak .stat-value {
  color: #48dbfb;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #8FA3D4;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #7a9ab8;
  margin-top: 4px;
}

.checkin-area {
  margin-bottom: 20px;
}

.checkin-btn {
  font-size: 15px;
  padding: 10px 28px;
  border-radius: 8px;
}

.legend {
  display: flex;
  align-items: center;
  gap: 3px;
  margin-bottom: 8px;
  font-size: 12px;
  color: #7a9ab8;
}

.legend-text {
  margin: 0 4px;
}

.legend-cell {
  width: 12px;
  height: 12px;
  border-radius: 2px;
  display: inline-block;
}

.month-labels {
  position: relative;
  height: 20px;
  margin-bottom: 4px;
}

.month-label {
  position: absolute;
  font-size: 11px;
  color: #7a9ab8;
  white-space: nowrap;
}

.calendar-grid {
  display: flex;
  gap: 0;
}

.weekday-labels {
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin-right: 6px;
}

.weekday-label {
  height: 13px;
  line-height: 13px;
  font-size: 10px;
  color: #5a7a98;
  text-align: right;
  width: 20px;
}

.heatmap-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 2px;
  max-width: 100%;
}

.heatmap-cell {
  width: 12px;
  height: 12px;
  border-radius: 2px;
  background-color: rgba(100, 160, 220, 0.08);
  transition: all 0.15s ease;
  cursor: default;
}

.heatmap-cell:hover {
  outline: 2px solid rgba(100, 160, 220, 0.6);
  outline-offset: 1px;
}
</style>
