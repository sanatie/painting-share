
<template>
  <nav class="navbar">
    <div class="navbar-container">
      <div class="navbar-logo">
        <router-link to="/">
          <el-icon :size="28"><Picture /></el-icon>
          <span>涂装分享</span>
        </router-link>
      </div>

      <div class="navbar-menu">
        <router-link to="/paintings" class="menu-item">
          <el-icon><Grid /></el-icon>
          <span>作品广场</span>
        </router-link>

        <router-link to="/videos" class="menu-item">
          <el-icon><VideoPlay /></el-icon>
          <span>展示视频</span>
        </router-link>

        <template v-if="isAuthenticated">
          <router-link to="/create" class="menu-item">
            <el-icon><Plus /></el-icon>
            <span>发布作品</span>
          </router-link>

          <router-link to="/create-video" class="menu-item">
            <el-icon><VideoCamera /></el-icon>
            <span>发布视频</span>
          </router-link>

          <router-link to="/my-paintings" class="menu-item">
            <el-icon><Document /></el-icon>
            <span>我的作品</span>
          </router-link>

          <router-link to="/favorites" class="menu-item">
            <el-icon><StarFilled /></el-icon>
            <span>收藏</span>
          </router-link>

          <router-link to="/messages" class="menu-item badge-item">
            <el-icon><Bell /></el-icon>
            <span>消息</span>
            <span v-if="unreadMsgCount > 0" class="menu-badge">{{ unreadMsgCount > 99 ? '99+' : unreadMsgCount }}</span>
          </router-link>

          <el-dropdown @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="32" :src="user?.avatar_url">
                {{ user?.username?.charAt(0)?.toUpperCase() }}
              </el-avatar>
              <span class="username">{{ user?.username }}</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item command="messages">
                  <el-icon><Bell /></el-icon>
                  消息通知
                  <span v-if="unreadMsgCount > 0" class="dropdown-badge">{{ unreadMsgCount }}</span>
                </el-dropdown-item>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  设置
                </el-dropdown-item>
                <el-dropdown-item v-if="user?.role === 'admin' || user?.role === 'support'" command="review">
                  <el-icon><Management /></el-icon>
                  审核管理
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>

        <template v-else>
          <router-link to="/login" class="menu-item">
            <el-icon><User /></el-icon>
            <span>登录</span>
          </router-link>
          <router-link to="/register" class="menu-item primary">
            <el-icon><UserFilled /></el-icon>
            <span>注册</span>
          </router-link>
        </template>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { notificationApi } from '@/api'
import { ElMessage } from 'element-plus'
import { Picture, Grid, Plus, Document, User, UserFilled, SwitchButton, VideoPlay, VideoCamera, Management, StarFilled, Bell, Setting } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const user = computed(() => userStore.user)
const isAuthenticated = computed(() => userStore.isAuthenticated)
const unreadMsgCount = ref(0)

const fetchUnreadCount = async () => {
  if (!isAuthenticated.value) return
  try {
    const res = await notificationApi.getUnreadCount()
    unreadMsgCount.value = res?.count || 0
  } catch {}
}

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/')
  } else if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'messages') {
    router.push('/messages')
  } else if (command === 'settings') {
    router.push('/settings')
  } else if (command === 'review') {
    router.push('/admin/support')
  }
}

onMounted(() => { fetchUnreadCount() })
</script>

<style scoped>
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 64px;
  background: #0a0a1a;
  -webkit-backdrop-filter: blur(12px);
  backdrop-filter: blur(12px);
  border-bottom: 4px solid #2121DE;
  box-shadow:
    0 4px 0 #000,
    0 6px 0 rgba(33, 33, 222, 0.3),
    inset 0 -2px 0 rgba(255, 255, 255, 0.05);
  z-index: 1000;
  image-rendering: pixelated;
  font-family: 'Courier New', 'Consolas', monospace;
}

.navbar-container {
  max-width: 1200px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
}

/* === Logo 马赛克风格 === */
.navbar-logo a {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #87CEEB;
  font-size: 22px;
  font-weight: bold;
  text-decoration: none;
  text-shadow:
    3px 3px 0 #000,
    -1px -1px 0 #000,
    1px -1px 0 #000,
    -1px 1px 0 #000;
  letter-spacing: 3px;
  padding: 6px 12px;
  border: 3px solid #87CEEB;
  background: rgba(135, 206, 235, 0.08);
  box-shadow:
    3px 3px 0 #000,
    inset 2px 2px 0 rgba(255, 255, 255, 0.15);
  transition: all 0.1s steps(3);
}

.navbar-logo a:hover {
  background: rgba(135, 206, 235, 0.2);
  transform: translate(-1px, -1px);
  box-shadow:
    4px 4px 0 #000,
    inset 2px 2px 0 rgba(255, 255, 255, 0.2);
}

.navbar-logo :deep(.el-icon) {
  color: #87CEEB;
  filter: drop-shadow(2px 2px 0 #000);
}

/* === 菜单区域 === */
.navbar-menu {
  display: flex;
  align-items: center;
  gap: 6px;
}

/* === 马赛克方块按钮 === */
.menu-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  color: #c8c8d8;
  text-decoration: none;
  border: 3px solid #444;
  background: #1a1a2e;
  font-size: 13px;
  font-weight: bold;
  letter-spacing: 2px;
  text-transform: uppercase;
  box-shadow:
    3px 3px 0 #000,
    inset 1px 1px 0 rgba(255, 255, 255, 0.1);
  transition: all 0.08s steps(2);
  position: relative;
  image-rendering: pixelated;
}

.menu-item:hover {
  color: #FFF;
  border-color: #87CEEB;
  background: #2a2a4e;
  text-shadow: 2px 2px 0 #000;
  transform: translate(-1px, -1px);
  box-shadow:
    4px 4px 0 #000,
    inset 1px 1px 0 rgba(255, 255, 255, 0.15);
}

.menu-item:active {
  transform: translate(2px, 2px);
  box-shadow:
    1px 1px 0 #000,
    inset 1px 1px 0 rgba(0, 0, 0, 0.3);
}

/* === 主要按钮（注册） === */
.menu-item.primary {
  background: #87CEEB;
  color: #0a0a1a;
  border-color: #6bb8d9;
  box-shadow:
    3px 3px 0 #000,
    inset -2px -2px 0 rgba(0, 0, 0, 0.15),
    inset 2px 2px 0 rgba(255, 255, 255, 0.3);
}

.menu-item.primary:hover {
  background: #a8ddf0;
  border-color: #87CEEB;
  color: #0a0a1a;
  text-shadow: 1px 1px 0 rgba(255, 255, 255, 0.3);
  transform: translate(-1px, -1px);
  box-shadow:
    4px 4px 0 #000,
    inset -2px -2px 0 rgba(0, 0, 0, 0.15),
    inset 2px 2px 0 rgba(255, 255, 255, 0.4);
}

.menu-item.primary:active {
  background: #6bb8d9;
  transform: translate(2px, 2px);
  box-shadow:
    1px 1px 0 #000,
    inset 2px 2px 0 rgba(0, 0, 0, 0.2);
}

/* === 图标像素化 === */
.menu-item :deep(.el-icon) {
  font-size: 16px;
  filter: drop-shadow(1px 1px 0 #000);
}

/* === 用户信息区域 === */
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 6px 14px;
  border: 3px solid #444;
  background: #1a1a2e;
  box-shadow:
    3px 3px 0 #000,
    inset 1px 1px 0 rgba(255, 255, 255, 0.1);
  transition: all 0.08s steps(2);
}

.user-info:hover {
  border-color: #87CEEB;
  background: #2a2a4e;
  transform: translate(-1px, -1px);
  box-shadow:
    4px 4px 0 #000,
    inset 1px 1px 0 rgba(255, 255, 255, 0.15);
}

.user-info:active {
  transform: translate(2px, 2px);
  box-shadow:
    1px 1px 0 #000,
    inset 1px 1px 0 rgba(0, 0, 0, 0.3);
}

/* === 头像像素化 === */
.user-info :deep(.el-avatar) {
  border: 2px solid #87CEEB;
  box-shadow: 2px 2px 0 #000;
  image-rendering: pixelated;
  background: #2a2a4e;
}

.username {
  font-size: 13px;
  color: #c8c8d8;
  letter-spacing: 2px;
  font-weight: bold;
  text-shadow: 1px 1px 0 #000;
}

/* === 下拉菜单马赛克风格 === */
:deep(.el-dropdown-menu) {
  background: #0a0a1a !important;
  border: 3px solid #2121DE !important;
  box-shadow: 4px 4px 0 #000 !important;
  padding: 4px !important;
  image-rendering: pixelated;
}

:deep(.el-dropdown-menu__item) {
  color: #c8c8d8 !important;
  font-family: 'Courier New', 'Consolas', monospace !important;
  font-size: 13px !important;
  letter-spacing: 1px !important;
  padding: 8px 16px !important;
  border-bottom: 2px solid #1a1a2e !important;
}

:deep(.el-dropdown-menu__item:hover) {
  background: #2121DE !important;
  color: #87CEEB !important;
  text-shadow: 1px 1px 0 #000 !important;
}

:deep(.el-dropdown-menu__item--divided) {
  border-top: 3px solid #2121DE !important;
}


/* === 消息徽标 === */
.badge-item {
  position: relative;
}

.menu-badge {
  position: absolute;
  top: -6px;
  right: -6px;
  background: #e74c3c;
  color: #fff;
  font-size: 10px;
  font-weight: bold;
  min-width: 18px;
  height: 18px;
  line-height: 18px;
  text-align: center;
  border-radius: 9px;
  padding: 0 4px;
  border: 2px solid #000;
  box-shadow: 1px 1px 0 #000;
  letter-spacing: 0;
}

.dropdown-badge {
  display: inline-block;
  background: #e74c3c;
  color: #fff;
  font-size: 10px;
  min-width: 18px;
  height: 18px;
  line-height: 18px;
  text-align: center;
  border-radius: 9px;
  padding: 0 5px;
  margin-left: 6px;
  vertical-align: middle;
}

/* === 响应式 === */
@media (max-width: 900px) {
  .navbar-menu {
    gap: 4px;
  }
  .menu-item {
    padding: 6px 8px;
    font-size: 11px;
    letter-spacing: 1px;
  }
  .menu-item span {
    display: none;
  }
  .navbar-logo a {
    font-size: 16px;
    letter-spacing: 1px;
    padding: 4px 8px;
  }
}
</style>
