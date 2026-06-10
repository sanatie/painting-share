<template>
  <div class="login-page">
    <!-- 动态粒子背景 -->
    <canvas ref="bgCanvas" class="bg-canvas"></canvas>

    <div class="login-card" :class="{ 'card-visible': cardVisible }">
      <!-- 顶部装饰光效 -->
      <div class="card-glow"></div>

      <div class="login-header">
        <div class="logo-icon">
          <svg viewBox="0 0 48 48" fill="none">
            <circle cx="24" cy="24" r="22" stroke="url(#logoGrad)" stroke-width="2" opacity="0.6"/>
            <path d="M16 32 L24 16 L32 32" stroke="url(#logoGrad)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
            <line x1="18" y1="27" x2="30" y2="27" stroke="url(#logoGrad)" stroke-width="2" stroke-linecap="round"/>
            <defs>
              <linearGradient id="logoGrad" x1="0" y1="0" x2="48" y2="48">
                <stop offset="0%" stop-color="#48dbfb"/>
                <stop offset="100%" stop-color="#6F87C7"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <h2 class="login-title">涂装分享</h2>
        <p class="login-subtitle">登录你的账号</p>
      </div>

      <el-form
        ref="formRef"
        :model="loginForm"
        :rules="rules"
        class="login-form"
      >
        <div class="form-item" :class="{ focused: focusedField === 'username', filled: loginForm.username }">
          <label class="form-label">用户名</label>
          <div class="input-wrapper">
            <el-icon class="input-icon"><User /></el-icon>
            <input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              @focus="focusedField = 'username'"
              @blur="focusedField = ''"
              @keyup.enter="$refs.passwordInput?.focus()"
            />
          </div>
        </div>

        <div class="form-item" :class="{ focused: focusedField === 'password', filled: loginForm.password }">
          <label class="form-label">密码</label>
          <div class="input-wrapper">
            <el-icon class="input-icon"><Lock /></el-icon>
            <input
              ref="passwordInput"
              v-model="loginForm.password"
              :type="showPassword ? 'text' : 'password'"
              placeholder="请输入密码"
              @focus="focusedField = 'password'"
              @blur="focusedField = ''"
              @keyup.enter="$refs.captchaInput?.focus()"
            />
            <el-icon class="toggle-password" @click="showPassword = !showPassword">
              <View v-if="showPassword" />
              <Hide v-else />
            </el-icon>
          </div>
        </div>

        <div class="form-item" :class="{ focused: focusedField === 'captcha', filled: loginForm.captcha }">
          <label class="form-label">验证码</label>
          <div class="captcha-row">
            <div class="input-wrapper captcha-input-wrapper">
              <input
                ref="captchaInput"
                v-model="loginForm.captcha"
                placeholder="请输入验证码"
                @focus="focusedField = 'captcha'"
                @blur="focusedField = ''"
                @keyup.enter="handleLogin"
              />
            </div>
            <div class="captcha-canvas-wrapper" @click="refreshCaptcha">
              <canvas ref="captchaCanvas" class="captcha-canvas" width="120" height="44"></canvas>
              <div class="captcha-overlay">
                <el-icon><Refresh /></el-icon>
              </div>
            </div>
          </div>
        </div>

        <button
          type="button"
          class="login-btn"
          :class="{ loading: loading }"
          @click="handleLogin"
        >
          <span v-if="!loading" class="btn-content">
            <span class="btn-icon">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M8 5v14l11-7z"/>
              </svg>
            </span>
            <span class="btn-text">登 录</span>
          </span>
          <span v-else class="btn-loading">
            <span class="spinner"></span>
            登录中...
          </span>
        </button>
      </el-form>

      <div class="login-footer">
        <span>还没有账号？</span>
        <router-link to="/register" class="register-link">立即注册</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { activityApi, achievementApi } from '@/api'
import { ElMessage } from 'element-plus'
import { User, Lock, View, Hide, Refresh } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)
const captchaCanvas = ref(null)
const captchaAnswer = ref('')
const bgCanvas = ref(null)
const cardVisible = ref(false)
const focusedField = ref('')
const showPassword = ref(false)
const passwordInput = ref(null)
const captchaInput = ref(null)

let bgAnimId = null

const loginForm = reactive({
  username: '',
  password: '',
  captcha: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度在3到50个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6个字符', trigger: 'blur' }
  ],
  captcha: [
    { required: true, message: '请输入验证码', trigger: 'blur' }
  ]
}

// ====== 动态粒子背景 ======
function initBgAnimation() {
  const canvas = bgCanvas.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  let width = canvas.width = window.innerWidth
  let height = canvas.height = window.innerHeight

  const particles = []
  const count = Math.floor((width * height) / 8000)

  for (let i = 0; i < count; i++) {
    particles.push({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.3,
      vy: (Math.random() - 0.5) * 0.3,
      radius: Math.random() * 2 + 0.5,
      alpha: Math.random() * 0.5 + 0.1,
      color: ['#48dbfb', '#6F87C7', '#8FA3D4', '#1dd1a1'][Math.floor(Math.random() * 4)]
    })
  }

  function animate() {
    ctx.clearRect(0, 0, width, height)

    // 绘制粒子
    particles.forEach(p => {
      p.x += p.vx
      p.y += p.vy

      if (p.x < 0) p.x = width
      if (p.x > width) p.x = 0
      if (p.y < 0) p.y = height
      if (p.y > height) p.y = 0

      ctx.beginPath()
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2)
      ctx.fillStyle = p.color
      ctx.globalAlpha = p.alpha
      ctx.fill()
    })

    // 绘制连线
    ctx.globalAlpha = 1
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x
        const dy = particles[i].y - particles[j].y
        const dist = Math.sqrt(dx * dx + dy * dy)

        if (dist < 120) {
          ctx.beginPath()
          ctx.moveTo(particles[i].x, particles[i].y)
          ctx.lineTo(particles[j].x, particles[j].y)
          ctx.strokeStyle = `rgba(100, 160, 220, ${0.08 * (1 - dist / 120)})`
          ctx.lineWidth = 0.5
          ctx.stroke()
        }
      }
    }

    bgAnimId = requestAnimationFrame(animate)
  }

  animate()

  window.addEventListener('resize', () => {
    width = canvas.width = window.innerWidth
    height = canvas.height = window.innerHeight
  })
}

// ====== 验证码 ======
function generateCaptcha() {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789'
  let code = ''

  for (let i = 0; i < 4; i++) {
    code += chars.charAt(Math.floor(Math.random() * chars.length))
  }

  captchaAnswer.value = code.toLowerCase()
  return code
}

function drawCaptcha() {
  const canvas = captchaCanvas.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  const width = canvas.width
  const height = canvas.height
  const code = generateCaptcha()

  // 背景渐变
  const grad = ctx.createLinearGradient(0, 0, width, height)
  grad.addColorStop(0, '#0f1e3a')
  grad.addColorStop(1, '#1a2d50')
  ctx.fillStyle = grad
  ctx.fillRect(0, 0, width, height)

  // 干扰线
  for (let i = 0; i < 4; i++) {
    ctx.beginPath()
    ctx.moveTo(Math.random() * width, Math.random() * height)
    ctx.lineTo(Math.random() * width, Math.random() * height)
    ctx.strokeStyle = `rgba(${Math.random() * 100 + 100}, ${Math.random() * 100 + 100}, ${Math.random() * 255}, 0.4)`
    ctx.lineWidth = 1
    ctx.stroke()
  }

  // 干扰点
  for (let i = 0; i < 30; i++) {
    ctx.beginPath()
    ctx.arc(Math.random() * width, Math.random() * height, 1, 0, Math.PI * 2)
    ctx.fillStyle = `rgba(${Math.random() * 255}, ${Math.random() * 255}, ${Math.random() * 255}, 0.4)`
    ctx.fill()
  }

  // 绘制文字
  const colors = ['#48dbfb', '#8FA3D4', '#1dd1a1', '#feca57', '#c4d0f0']

  for (let i = 0; i < code.length; i++) {
    ctx.save()

    const x = 15 + i * 25
    const y = 30 + Math.random() * 6 - 3
    const angle = (Math.random() - 0.5) * 0.4

    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.font = `bold ${20 + Math.random() * 4}px monospace`
    ctx.fillStyle = colors[Math.floor(Math.random() * colors.length)]
    ctx.fillText(code[i], 0, 0)

    ctx.restore()
  }
}

function refreshCaptcha() {
  drawCaptcha()
}

const handleLogin = async () => {
  if (!formRef.value) return

  // 手动验证
  if (!loginForm.username || loginForm.username.length < 3) {
    ElMessage.error('请输入有效的用户名')
    return
  }

  if (!loginForm.password || loginForm.password.length < 6) {
    ElMessage.error('密码长度不能少于6个字符')
    return
  }

  if (!loginForm.captcha) {
    ElMessage.error('请输入验证码')
    return
  }

  if (loginForm.captcha.toLowerCase() !== captchaAnswer.value) {
    ElMessage.error('验证码错误')
    refreshCaptcha()
    loginForm.captcha = ''
    return
  }

  loading.value = true

  try {
    const result = await userStore.login(loginForm)

    if (result.success) {
      ElMessage.success('登录成功，欢迎回来！')

      // 登录成功后记录登录，并检查成就
      try {
        await activityApi.recordLogin()

        const achievementRes = await achievementApi.check()

        if (achievementRes?.unlocked?.length) {
          achievementRes.unlocked.forEach(item => {
            ElMessage.success(`解锁成就：${item.achievement_name}`)
          })
        }
      } catch (error) {
        console.warn('登录成就检查失败', error)
      }

      const redirect = route.query.redirect || '/'
      router.push(redirect)
    } else {
      ElMessage.error('登录失败，请检查用户名和密码')
      refreshCaptcha()
      loginForm.captcha = ''
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  drawCaptcha()
  initBgAnimation()

  // 卡片入场动画延迟
  setTimeout(() => {
    cardVisible.value = true
  }, 100)
})

onBeforeUnmount(() => {
  if (bgAnimId) {
    cancelAnimationFrame(bgAnimId)
  }
})
</script>

<style scoped>
.login-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 60px);
  padding: 20px;
  position: relative;
  overflow: hidden;
}

.bg-canvas {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
}

.login-card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 420px;
  padding: 40px 36px 32px;
  background: rgba(12, 24, 50, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(100, 160, 220, 0.15);
  border-radius: 20px;
  box-shadow:
    0 20px 60px rgba(0, 0, 0, 0.4),
    0 0 80px rgba(79, 135, 199, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.05);
  opacity: 0;
  transform: translateY(30px) scale(0.96);
  transition: all 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}

.login-card.card-visible {
  opacity: 1;
  transform: translateY(0) scale(1);
}

.card-glow {
  position: absolute;
  top: -1px;
  left: 20%;
  right: 20%;
  height: 2px;
  background: linear-gradient(90deg, transparent, #A78BFA, #8B5CF6, transparent);
  border-radius: 50%;
  filter: blur(2px);
  opacity: 0.8;
}

/* 头部 */
.login-header {
  text-align: center;
  margin-bottom: 36px;
}

.logo-icon {
  width: 56px;
  height: 56px;
  margin: 0 auto 16px;
  animation: logoFloat 3s ease-in-out infinite;
}

.logo-icon svg {
  width: 100%;
  height: 100%;
}

@keyframes logoFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-6px); }
}

.login-title {
  font-size: 26px;
  font-weight: 700;
  background: linear-gradient(135deg, #48dbfb, #6F87C7, #8FA3D4);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 3px;
  margin-bottom: 6px;
}

.login-subtitle {
  font-size: 14px;
  color: #5a7a98;
  letter-spacing: 1px;
}

/* 表单 */
.login-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-item {
  position: relative;
}

.form-label {
  display: block;
  font-size: 13px;
  color: #7a9ab8;
  margin-bottom: 8px;
  transition: color 0.3s;
}

.form-item.focused .form-label {
  color: #A78BFA;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  background: rgba(15, 30, 60, 0.6);
  border: 1px solid rgba(139, 92, 246, 0.15);
  border-radius: 10px;
  padding: 0 14px;
  transition: all 0.3s ease;
  overflow: hidden;
}

.input-wrapper::before {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  width: 0;
  height: 2px;
  background: linear-gradient(90deg, #8B5CF6, #A78BFA);
  transition: all 0.3s ease;
  transform: translateX(-50%);
}

.form-item.focused .input-wrapper {
  border-color: rgba(139, 92, 246, 0.5);
  box-shadow: 0 0 20px rgba(139, 92, 246, 0.12);
  background: rgba(15, 30, 60, 0.8);
}

.form-item.focused .input-wrapper::before {
  width: 100%;
}

.input-icon {
  color: #5a7a98;
  font-size: 16px;
  transition: color 0.3s;
  flex-shrink: 0;
}

.form-item.focused .input-icon {
  color: #A78BFA;
}

.input-wrapper input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  padding: 12px 10px;
  font-size: 15px;
  color: #e0eaff;
  font-family: inherit;
  caret-color: #A78BFA;
  -webkit-text-fill-color: #e0eaff;
}

/* 覆盖浏览器自动填充的浅色背景 */
.input-wrapper input:-webkit-autofill,
.input-wrapper input:-webkit-autofill:hover,
.input-wrapper input:-webkit-autofill:focus,
.input-wrapper input:-webkit-autofill:active {
  -webkit-box-shadow: 0 0 0 1000px rgba(15, 30, 60, 0.95) inset !important;
  -webkit-text-fill-color: #e0eaff !important;
  transition: background-color 5000s ease-in-out 0s;
}

.input-wrapper input::placeholder {
  color: #4a6a88;
  opacity: 1;
}

.toggle-password {
  cursor: pointer;
  color: #5a7a98;
  font-size: 16px;
  transition: color 0.2s;
  flex-shrink: 0;
}

.toggle-password:hover {
  color: #A78BFA;
}

/* 验证码 */
.captcha-row {
  display: flex;
  gap: 12px;
  align-items: stretch;
}

.captcha-input-wrapper {
  flex: 1;
}

.captcha-canvas-wrapper {
  position: relative;
  cursor: pointer;
  flex-shrink: 0;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid rgba(139, 92, 246, 0.25);
  transition: all 0.3s;
}

.captcha-canvas-wrapper:hover {
  border-color: rgba(167, 139, 250, 0.6);
}

.captcha-canvas {
  display: block;
  height: 44px;
  image-rendering: pixelated;
}

.captcha-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.4);
  opacity: 0;
  transition: opacity 0.3s;
  color: #A78BFA;
  font-size: 18px;
}

.captcha-canvas-wrapper:hover .captcha-overlay {
  opacity: 1;
}

/* 登录按钮 - 紫色渐变游戏风格 */
.login-btn {
  position: relative;
  width: 100%;
  padding: 0;
  border: none;
  border-radius: 8px;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 6px;
  color: #fff;
  background: linear-gradient(180deg, #8B5CF6 0%, #7C3AED 50%, #6D28D9 100%);
  cursor: pointer;
  overflow: hidden;
  transition: all 0.2s ease;
  margin-top: 8px;
  font-family: inherit;
  height: 52px;
  box-shadow:
    0 4px 15px rgba(139, 92, 246, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.2),
    inset 0 -2px 0 rgba(0, 0, 0, 0.2);
}

.login-btn:hover {
  background: linear-gradient(180deg, #A78BFA 0%, #8B5CF6 50%, #7C3AED 100%);
  box-shadow:
    0 6px 25px rgba(139, 92, 246, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.3),
    inset 0 -2px 0 rgba(0, 0, 0, 0.2);
  transform: translateY(-2px);
}

.login-btn:active {
  transform: translateY(1px);
  box-shadow:
    0 2px 8px rgba(139, 92, 246, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.1),
    inset 0 -1px 0 rgba(0, 0, 0, 0.3);
}

.login-btn.loading {
  pointer-events: none;
  opacity: 0.85;
}

.btn-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  position: relative;
  z-index: 1;
}

.btn-icon {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-icon svg {
  width: 100%;
  height: 100%;
  fill: #fff;
  filter: drop-shadow(0 1px 2px rgba(0,0,0,0.3));
}

.btn-text {
  position: relative;
  z-index: 1;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
}

.btn-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  position: relative;
  z-index: 1;
}

.spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 底部 */
.login-footer {
  text-align: center;
  margin-top: 24px;
  font-size: 14px;
  color: #5a7a98;
}

.register-link {
  color: #A78BFA;
  text-decoration: none;
  margin-left: 6px;
  font-weight: 500;
  transition: color 0.2s;
}

.register-link:hover {
  color: #8B5CF6;
  text-decoration: underline;
}
</style>