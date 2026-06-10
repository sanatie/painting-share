<template>
  <div class="settings-page">
    <div class="page-header">
      <h1>设置</h1>
    </div>

    <div class="settings-container">
      <!-- 个人资料 -->
      <div class="settings-card">
        <div class="card-title">
          <el-icon><User /></el-icon> 个人资料
        </div>
        <el-form :model="profileForm" label-width="80px" class="settings-form">
          <el-form-item label="用户名">
            <el-input :model-value="userStore.user?.username" disabled />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="profileForm.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item label="简介">
            <el-input v-model="profileForm.bio" type="textarea" :rows="3" placeholder="介绍一下自己..." />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveProfile" :loading="savingProfile">保存资料</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 修改密码 -->
      <div class="settings-card">
        <div class="card-title">
          <el-icon><Lock /></el-icon> 修改密码
        </div>
        <el-form :model="passwordForm" label-width="100px" class="settings-form">
          <el-form-item label="旧密码">
            <el-input v-model="passwordForm.old_password" type="password" show-password placeholder="请输入旧密码" />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="passwordForm.new_password" type="password" show-password placeholder="请输入新密码（至少6位）" />
          </el-form-item>
          <el-form-item label="确认新密码">
            <el-input v-model="passwordForm.confirm_password" type="password" show-password placeholder="请再次输入新密码" />
          </el-form-item>
          <el-form-item>
            <el-button type="danger" @click="savePassword" :loading="savingPassword">修改密码</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { userApi } from '@/api'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'

const userStore = useUserStore()

const profileForm = reactive({
  email: '',
  bio: ''
})
const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})
const savingProfile = ref(false)
const savingPassword = ref(false)

onMounted(() => {
  if (userStore.user) {
    profileForm.email = userStore.user.email || ''
    profileForm.bio = userStore.user.bio || ''
  }
})

const saveProfile = async () => {
  savingProfile.value = true
  try {
    await userApi.updateMe({ email: profileForm.email, bio: profileForm.bio })
    await userStore.fetchUserInfo()
    ElMessage.success('资料已保存')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally {
    savingProfile.value = false
  }
}

const savePassword = async () => {
  if (passwordForm.new_password.length < 6) {
    ElMessage.warning('新密码至少6位')
    return
  }
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    ElMessage.warning('两次新密码不一致')
    return
  }
  savingPassword.value = true
  try {
    await userApi.changePassword({
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password
    })
    ElMessage.success('密码修改成功，请重新登录')
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    passwordForm.confirm_password = ''
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '修改失败')
  } finally {
    savingPassword.value = false
  }
}
</script>

<style scoped>
.settings-page {
  max-width: 700px;
  margin: 0 auto;
  padding: 24px;
}
.page-header h1 {
  font-size: 36px;
  font-weight: 800;
  color: #fff;
  margin-bottom: 28px;
  text-align: center;
  text-shadow: 0 0 20px rgba(138, 43, 226, 0.5);
}
.settings-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.settings-card {
  background: rgba(26, 26, 46, 0.85);
  border: 2px solid #2a2a45;
  border-radius: 12px;
  padding: 24px;
  backdrop-filter: blur(10px);
}
.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 700;
  color: #c8b8ff;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #2a2a45;
}
.settings-form :deep(.el-form-item__label) {
  color: #8a9ab8;
}

/* 统一所有输入框背景色 */
.settings-form :deep(.el-input__wrapper) {
  background: #0f1420 !important;
  border: 1px solid #2a2a45;
  border-radius: 4px;
  box-shadow: none;
  padding: 1px 11px;
}

.settings-form :deep(.el-input__inner) {
  background: transparent !important;
  border: none !important;
  color: #c0d0e8;
  box-shadow: none;
}

.settings-form :deep(.el-textarea__inner) {
  background: #0f1420 !important;
  border: 1px solid #2a2a45;
  border-radius: 4px;
  color: #c0d0e8;
  box-shadow: none;
  resize: vertical;
}

/* hover 状态统一 */
.settings-form :deep(.el-input__wrapper:hover),
.settings-form :deep(.el-textarea__inner:hover) {
  border-color: #3a3a55;
  background: #0f1420 !important;
}

/* focus 状态统一 */
.settings-form :deep(.el-input__wrapper.is-focus),
.settings-form :deep(.el-input.is-focus .el-input__wrapper),
.settings-form :deep(.el-textarea__inner:focus) {
  border-color: #5a4a8a !important;
  box-shadow: 0 0 8px rgba(138, 86, 226, 0.15) !important;
  background: #0f1420 !important;
}

/* disabled 状态 */
.settings-form :deep(.el-input.is-disabled .el-input__wrapper),
.settings-form :deep(.el-input.is-disabled .el-input__inner) {
  background: #1a1f30 !important;
  color: #5a6a88;
  border-color: #2a2a45;
  box-shadow: none;
}

/* 自动填充覆盖 */
.settings-form :deep(.el-input__inner:-webkit-autofill),
.settings-form :deep(.el-input__wrapper input:-webkit-autofill) {
  -webkit-box-shadow: 0 0 0 1000px #0f1420 inset !important;
  -webkit-text-fill-color: #c0d0e8 !important;
}

/* placeholder 颜色 */
.settings-form :deep(.el-input__inner::placeholder),
.settings-form :deep(.el-textarea__inner::placeholder) {
  color: #4a5a78;
}

/* 密码眼睛图标区域 */
.settings-form :deep(.el-input__suffix) {
  color: #5a6a88;
}

.settings-form :deep(.el-input__suffix-inner) {
  color: #5a6a88;
}
</style>