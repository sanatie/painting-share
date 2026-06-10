<template>
  <div class="profile-page">
    <!-- 顶部用户信息卡 -->
    <div class="profile-header-card">
      <div class="profile-header-bg">
        <div class="avatar-section">
          <div class="avatar-ring">
            <el-avatar :size="80" :src="profileForm.avatar_url" class="profile-avatar">
              {{ profileForm.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
          </div>
          <div class="user-info">
            <h2 class="username">{{ profileForm.username }}</h2>
            <div class="user-level">
              <span class="level-badge">LV.{{ currentLevel }}</span>
              <span class="level-text">{{ levelTitle }}</span>
            </div>
          </div>
        </div>
        <!-- 经验条 -->
        <div class="exp-bar-section">
          <div class="exp-text">
            <span>{{ currentLevelExp }} / {{ EXP_PER_LEVEL }}</span>
            <span>等级 {{ currentLevel }} {{ currentLevel >= 5 ? '(已满级)' : '' }}</span>
          </div>
          <div class="exp-bar">
            <div class="exp-fill" :style="{ width: (currentLevelExp / EXP_PER_LEVEL) * 100 + '%' }"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- 功能网格 -->
    <div class="feature-grid">
      <div class="feature-item" @click="showEditProfile = true">
        <div class="feature-icon">
          <el-icon><User /></el-icon>
        </div>
        <span class="feature-label">编辑资料</span>
      </div>
      <div class="feature-item" @click="$router.push('/my-works')">
        <div class="feature-icon">
          <el-icon><Picture /></el-icon>
        </div>
        <span class="feature-label">我的作品</span>
        <span v-if="myPaintings.length > 0" class="feature-badge">{{ myPaintings.length }}</span>
      </div>
      <div class="feature-item" @click="$router.push('/videos')">
        <div class="feature-icon">
          <el-icon><VideoCamera /></el-icon>
        </div>
        <span class="feature-label">视频观看</span>
      </div>
      <div class="feature-item" @click="$router.push('/favorites')">
        <div class="feature-icon">
          <el-icon><Star /></el-icon>
        </div>
        <span class="feature-label">收藏</span>
      </div>
      <div class="feature-item" @click="$router.push('/messages')">
        <div class="feature-icon">
          <el-icon><Message /></el-icon>
        </div>
        <span class="feature-label">消息</span>
        <span v-if="messageCount > 0" class="feature-badge">{{ messageCount }}</span>
      </div>
      <div class="feature-item" @click="$router.push('/settings')">
        <div class="feature-icon">
          <el-icon><Setting /></el-icon>
        </div>
        <span class="feature-label">设置</span>
      </div>

      <div class="feature-item" @click="$router.push('/achievements')">
        <div class="feature-icon">
            <el-icon><Trophy /></el-icon>
        </div>
        <span class="feature-label">成就</span>
      </div>

      <div class="feature-item" @click="handleLogout">
        <div class="feature-icon">
          <el-icon><SwitchButton /></el-icon>
        </div>
        <span class="feature-label">退出</span>
      </div>
    </div>

    <!-- 数据统计 -->
    <div class="stats-section">
      <h3 class="section-title">数据统计</h3>
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-value">{{ myPaintings.length }}</div>
          <div class="stat-label">作品</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ totalViews }}</div>
          <div class="stat-label">浏览</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ memberDays }}</div>
          <div class="stat-label">天数</div>
        </div>
      </div>
    </div>

    <!-- 编辑资料弹窗 -->
    <el-dialog
      v-model="showEditProfile"
      title="编辑资料"
      width="500px"
      class="profile-dialog"
    >
      <el-form
        ref="formRef"
        :model="profileForm"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="头像">
          <div class="avatar-upload-area">
            <el-avatar :size="80" :src="profileForm.avatar_url">
              {{ profileForm.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
            <div class="avatar-actions">
              <el-upload
                :auto-upload="false"
                :show-file-list="false"
                accept=".jpg,.jpeg,.png,.gif,.webp"
                :on-change="handleAvatarChange"
              >
                <el-button type="primary" size="small">选择头像</el-button>
              </el-upload>
              <span class="avatar-tip">支持 JPG、PNG、GIF、WEBP，不超过 2MB</span>
            </div>
          </div>
        </el-form-item>

        <el-form-item label="用户名">
          <el-input v-model="profileForm.username" disabled />
        </el-form-item>

        <el-form-item label="邮箱" prop="email">
          <el-input v-model="profileForm.email" placeholder="请输入邮箱" />
        </el-form-item>

        <el-form-item label="简介">
          <el-input
            v-model="profileForm.bio"
            type="textarea"
            :rows="3"
            placeholder="介绍一下自己吧..."
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditProfile = false">取消</el-button>
        <el-button type="primary" @click="handleUpdate" :loading="loading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { usePaintingStore } from '@/stores/painting'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { validateEmail } from '@/utils/validate'
import request from '@/api/request'
import { notificationApi } from '@/api'
import {
  User, Picture, VideoCamera, Star,
  Message, Setting, Trophy, SwitchButton
} from '@element-plus/icons-vue'

const userStore = useUserStore()
const paintingStore = usePaintingStore()
const router = useRouter()

const formRef = ref(null)
const loading = ref(false)
const showEditProfile = ref(false)
const unreadMsgCount = ref(0)

// 消息数量
const messageCount = computed(() => unreadMsgCount.value)

const profileForm = reactive({
  username: '',
  email: '',
  avatar_url: '',
  bio: ''
})

const rules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { validator: (rule, value, callback) => {
      if (!validateEmail(value)) {
        callback(new Error('请输入正确的邮箱格式'))
      } else {
        callback()
      }
    }, trigger: 'blur' }
  ]
}

// 等级系统：共5级，每级1000经验
// 经验来源：登录1天+100，发布作品/视频审核通过+500
const EXP_PER_LEVEL = 1000
const MAX_LEVEL = 5

const myPaintings = computed(() => paintingStore.myPaintings)

// 计算总经验值
const totalExp = computed(() => {
  const days = memberDays.value
  const paintings = myPaintings.value.length
  // 登录天数经验 + 作品经验（每个作品500）
  return days * 100 + paintings * 500
})

// 计算当前等级（1-5）
const currentLevel = computed(() => {
  const level = Math.floor(totalExp.value / EXP_PER_LEVEL) + 1
  return Math.min(level, MAX_LEVEL)
})

// 计算当前等级经验进度
const currentLevelExp = computed(() => {
  return totalExp.value % EXP_PER_LEVEL
})

// 计算升级所需经验
const expToNextLevel = computed(() => {
  if (currentLevel.value >= MAX_LEVEL) return EXP_PER_LEVEL
  return EXP_PER_LEVEL
})

// 等级称号
const levelTitle = computed(() => {
  const titles = {
    1: '涂装猎人',
    2: '涂装进阶',
    3: '涂装专家',
    4: '涂装高手',
    5: '涂装巨匠'
  }
  return titles[currentLevel.value] || '涂装猎人'
})

// 计算总浏览量
const totalViews = computed(() => {
  return myPaintings.value.reduce((sum, p) => sum + (p.view_count || 0), 0)
})

const memberDays = computed(() => {
  if (!userStore.user?.created_at) return 0
  const created = new Date(userStore.user.created_at)
  const now = new Date()
  return Math.floor((now - created) / (1000 * 60 * 60 * 24))
})

onMounted(async () => {
  if (userStore.user) {
    profileForm.username = userStore.user.username
    profileForm.email = userStore.user.email
    profileForm.avatar_url = userStore.user.avatar_url || ''
    profileForm.bio = userStore.user.bio || ''
  }
  await paintingStore.fetchMyPaintings()
  await fetchUnreadCount()
})

const fetchUnreadCount = async () => {
  try {
    const res = await notificationApi.getUnreadCount()
    unreadMsgCount.value = res?.count || 0
  } catch {}
}

const handleUpdate = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      const result = await userStore.updateUserInfo({
        email: profileForm.email,
        avatar_url: profileForm.avatar_url,
        bio: profileForm.bio
      })
      if (result.success) {
        ElMessage.success('个人信息更新成功')
        showEditProfile.value = false
      } else {
        ElMessage.error('更新失败，请稍后重试')
      }
    } finally {
      loading.value = false
    }
  })
}

const handleAvatarChange = async (uploadFile) => {
  const file = uploadFile.raw
  if (!file) return
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    ElMessage.error('仅支持 JPG、PNG、GIF、WEBP 格式')
    return
  }
  if (file.size > 2 * 1024 * 1024) {
    ElMessage.error('头像文件大小不能超过 2MB')
    return
  }
  const formData = new FormData()
  formData.append('file', file)
  try {
    const response = await request.post('/users/avatar', formData)
    if (response && response.avatar_url) {
      profileForm.avatar_url = response.avatar_url
      userStore.user.avatar_url = response.avatar_url
      ElMessage.success('头像上传成功')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '头像上传失败')
  }
}

const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    userStore.logout()
    router.push('/')
    ElMessage.success('已退出登录')
  })
}
</script>

<style scoped>
.profile-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

/* 顶部用户信息卡 */
.profile-header-card {
  background: linear-gradient(180deg, #1a1f2e 0%, #141829 100%);
  border-radius: 20px;
  padding: 24px;
  margin-bottom: 20px;
  border: 1px solid rgba(100, 150, 255, 0.1);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
}

.profile-header-bg {
  position: relative;
}

.avatar-section {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.avatar-ring {
  position: relative;
}

.avatar-ring::before {
  content: '';
  position: absolute;
  top: -4px;
  left: -4px;
  right: -4px;
  bottom: -4px;
  border-radius: 50%;
  background: linear-gradient(135deg, #E8B923 0%, #2D9CDB 50%, #E8B923 100%);
  z-index: 0;
}

.profile-avatar {
  position: relative;
  z-index: 1;
  border: 3px solid #1a1f2e;
}

.user-info {
  flex: 1;
}

.username {
  font-size: 24px;
  font-weight: 700;
  color: #ffffff;
  margin: 0 0 8px;
}

.user-level {
  display: flex;
  align-items: center;
  gap: 10px;
}

.level-badge {
  padding: 2px 10px;
  background: linear-gradient(135deg, #E8B923 0%, #d4a017 100%);
  color: #1a1a1a;
  font-size: 12px;
  font-weight: 700;
  border-radius: 12px;
}

.level-text {
  font-size: 14px;
  color: rgba(200, 210, 230, 0.8);
}

/* 经验条 */
.exp-bar-section {
  background: rgba(0, 0, 0, 0.3);
  border-radius: 12px;
  padding: 12px 16px;
}

.exp-text {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: rgba(200, 210, 230, 0.8);
  margin-bottom: 8px;
}

.exp-bar {
  height: 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  overflow: hidden;
}

.exp-fill {
  height: 100%;
  background: linear-gradient(90deg, #E8B923 0%, #2D9CDB 100%);
  border-radius: 4px;
  transition: width 0.5s ease;
}

/* 功能网格 */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 20px 12px;
  background: linear-gradient(160deg, #1a1f2e 0%, #252a3e 50%, #1a1f2e 100%);
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(100, 150, 255, 0.1);
  position: relative;
}

.feature-item:hover {
  transform: translateY(-4px);
  border-color: rgba(100, 150, 255, 0.2);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
}

.feature-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: rgba(100, 150, 255, 0.1);
  border: 2px solid rgba(100, 150, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: #6b9eff;
}

.feature-label {
  font-size: 13px;
  color: rgba(200, 210, 230, 0.9);
}

.feature-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 18px;
  height: 18px;
  background: #ff4757;
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 数据统计 */
.stats-section {
  background: linear-gradient(160deg, #1a1f2e 0%, #252a3e 50%, #1a1f2e 100%);
  border-radius: 16px;
  padding: 20px;
  border: 1px solid rgba(100, 150, 255, 0.1);
}

.section-title {
  font-size: 16px;
  font-weight: 700;
  color: #ffffff;
  margin: 0 0 16px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.stat-item {
  text-align: center;
  padding: 16px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 12px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #6b9eff;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 13px;
  color: rgba(150, 180, 220, 0.6);
}

/* 弹窗样式 */
:deep(.profile-dialog .el-dialog) {
  background: linear-gradient(180deg, #1a1f2e 0%, #141829 100%);
  border: 1px solid rgba(100, 150, 255, 0.15);
  border-radius: 16px;
}

:deep(.profile-dialog .el-dialog__title) {
  color: #ffffff;
  font-weight: 700;
}

:deep(.profile-dialog .el-dialog__body) {
  color: rgba(200, 210, 230, 0.9);
}

:deep(.profile-dialog .el-form-item__label) {
  color: rgba(150, 180, 220, 0.8);
}

:deep(.profile-dialog .el-input__wrapper) {
  background: rgba(30, 40, 60, 0.8);
  border: 1px solid rgba(100, 150, 255, 0.15);
}

:deep(.profile-dialog .el-input__inner) {
  color: #e0e6f0;
}

:deep(.profile-dialog .el-textarea__inner) {
  background: rgba(30, 40, 60, 0.8);
  border: 1px solid rgba(100, 150, 255, 0.15);
  color: #e0e6f0;
}

:deep(.profile-dialog .el-input__count) {
  color: rgba(150, 180, 220, 0.75) !important;
  background: rgba(30, 40, 60, 0.95) !important;
  border-radius: 4px;
  padding: 0 4px;
}

:deep(.profile-dialog .el-textarea .el-input__count) {
  right: 8px;
  bottom: 6px;
}

.avatar-upload-area {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar-actions {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.avatar-tip {
  font-size: 12px;
  color: rgba(150, 180, 220, 0.5);
}
</style>
