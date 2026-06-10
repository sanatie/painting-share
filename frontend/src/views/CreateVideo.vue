<template>
  <div class="create-video">
    <el-card class="form-card">
      <h2 class="form-title">发布视频</h2>

      <el-form
        ref="formRef"
        :model="videoForm"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="视频标题" prop="title">
          <el-input
            v-model="videoForm.title"
            placeholder="请输入视频标题"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="视频分类" prop="category">
          <el-select v-model="videoForm.category" placeholder="请选择分类">
            <el-option label="教程" value="教程" />
            <el-option label="展示" value="展示" />
            <el-option label="评测" value="评测" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>

        <el-form-item label="视频文件" prop="video">
          <el-upload
            class="video-uploader"
            action="#"
            :auto-upload="false"
            :on-change="handleVideoChange"
            :on-remove="handleVideoRemove"
            :limit="1"
            :file-list="videoFileList"
            accept=".mp4,.mov,.avi,.mkv,.webm"
          >
            <el-button type="primary" aria-label="选择视频文件">
              <el-icon><VideoCamera /></el-icon>
              选择视频
            </el-button>
            <template #tip>
              <div class="upload-tip">
                支持格式：MP4、MOV、AVI、MKV、WEBM，单个文件不超过 500MB
              </div>
            </template>
          </el-upload>
          <div class="video-preview" v-if="videoPreviewUrl">
            <video :src="videoPreviewUrl" controls class="preview-player"></video>
          </div>
        </el-form-item>

        <el-form-item label="封面图片" prop="cover">
          <el-upload
            class="cover-uploader"
            action="#"
            :auto-upload="false"
            :on-change="handleCoverChange"
            :on-remove="handleCoverRemove"
            :limit="1"
            :file-list="coverFileList"
            accept=".jpg,.jpeg,.png,.gif,.webp"
          >
            <el-button aria-label="选择封面图片">
              <el-icon><Picture /></el-icon>
              选择封面
            </el-button>
            <template #tip>
              <div class="upload-tip">
                支持格式：JPG、PNG、GIF、WEBP，建议尺寸 1280x720，不超过 5MB
              </div>
            </template>
          </el-upload>
          <div class="cover-preview" v-if="coverPreviewUrl">
            <img :src="coverPreviewUrl" alt="封面预览" />
          </div>
        </el-form-item>

        <el-form-item label="视频时长" prop="duration">
          <el-input
            v-model="videoForm.duration"
            placeholder="如：15:32"
            style="width: 150px"
          />
        </el-form-item>

        <el-form-item label="视频描述" prop="description">
          <el-input
            v-model="videoForm.description"
            type="textarea"
            :rows="5"
            placeholder="介绍一下你的视频内容..."
            maxlength="2000"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="标签">
          <el-input
            v-model="videoForm.tags"
            placeholder="用逗号分隔多个标签，如：涂装教程, War Thunder, 战机"
          />
        </el-form-item>

        <el-form-item label="公开可见">
          <el-switch v-model="videoForm.is_public" />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleSubmit"
            :loading="loading"
          >
            发布视频
          </el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button @click="goBack">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { videoApi } from '@/api'
import { ElMessage } from 'element-plus'
import { VideoCamera, Picture } from '@element-plus/icons-vue'

const router = useRouter()

const formRef = ref(null)
const loading = ref(false)
const videoFileList = ref([])
const coverFileList = ref([])
const videoPreviewUrl = ref('')
const coverPreviewUrl = ref('')
const selectedVideoFile = ref(null)
const selectedCoverFile = ref(null)

const videoForm = reactive({
  title: '',
  category: '其他',
  description: '',
  tags: '',
  duration: '',
  is_public: true
})

const rules = {
  title: [
    { required: true, message: '请输入视频标题', trigger: 'blur' },
    { max: 200, message: '标题不能超过200个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择视频分类', trigger: 'change' }
  ],
  video: [
    {
      required: true,
      validator: (rule, value, callback) => {
        if (!selectedVideoFile.value) {
          callback(new Error('请上传视频文件'))
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
  ]
}

const handleVideoChange = (uploadFile) => {
  const file = uploadFile.raw
  if (!file) return

  // 验证文件类型
  const allowedTypes = ['video/mp4', 'video/quicktime', 'video/x-msvideo', 'video/x-matroska', 'video/webm']
  const allowedExts = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
  const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase()

  if (!allowedTypes.includes(file.type) && !allowedExts.includes(ext)) {
    ElMessage.error('不支持的文件格式，请上传 MP4、MOV、AVI、MKV 或 WEBM 格式的视频')
    videoFileList.value = []
    return
  }

  // 验证文件大小 (500MB)
  const maxSize = 500 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('视频文件大小不能超过 500MB')
    videoFileList.value = []
    return
  }

  selectedVideoFile.value = file
  videoPreviewUrl.value = URL.createObjectURL(file)

  // 尝试自动获取视频时长
  const video = document.createElement('video')
  video.preload = 'metadata'
  video.onloadedmetadata = () => {
    URL.revokeObjectURL(video.src)
    const duration = video.duration
    const minutes = Math.floor(duration / 60)
    const seconds = Math.floor(duration % 60)
    if (!videoForm.duration) {
      videoForm.duration = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`
    }
  }
  video.src = videoPreviewUrl.value

  // 触发表单验证
  formRef.value?.validateField('video')
}

const handleVideoRemove = () => {
  selectedVideoFile.value = null
  videoPreviewUrl.value = ''
  videoFileList.value = []
}

const handleCoverChange = (uploadFile) => {
  const file = uploadFile.raw
  if (!file) return

  // 验证文件类型
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    ElMessage.error('不支持的文件格式，请上传 JPG、PNG、GIF 或 WEBP 格式的图片')
    coverFileList.value = []
    return
  }

  // 验证文件大小 (5MB)
  const maxSize = 5 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('封面图片大小不能超过 5MB')
    coverFileList.value = []
    return
  }

  selectedCoverFile.value = file
  coverPreviewUrl.value = URL.createObjectURL(file)
}

const handleCoverRemove = () => {
  selectedCoverFile.value = null
  coverPreviewUrl.value = ''
  coverFileList.value = []
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    if (!selectedVideoFile.value) {
      ElMessage.error('请上传视频文件')
      return
    }

    loading.value = true
    try {
      const formData = new FormData()
      formData.append('video', selectedVideoFile.value)
      formData.append('title', videoForm.title)
      formData.append('category', videoForm.category)
      formData.append('description', videoForm.description)
      formData.append('tags', videoForm.tags)
      formData.append('duration', videoForm.duration)
      formData.append('is_public', videoForm.is_public)

      if (selectedCoverFile.value) {
        formData.append('cover', selectedCoverFile.value)
      }

      const res = await videoApi.upload(formData)

      if (res) {
        ElMessage.success('视频发布成功')
        router.push('/videos')
      } else {
        ElMessage.error('发布失败，请稍后重试')
      }
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '发布失败')
    } finally {
      loading.value = false
    }
  })
}

const handleReset = () => {
  formRef.value?.resetFields()
  handleVideoRemove()
  handleCoverRemove()
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.create-video {
  padding: 20px 0;
}

.form-card {
  max-width: 900px;
  margin: 0 auto;
  padding: 30px;
  background: rgba(12, 24, 50, 0.8);
  -webkit-backdrop-filter: blur(12px);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(100, 160, 220, 0.15);
  border-radius: 16px;
}

.form-title {
  font-size: 28px;
  color: #e8f4ff;
  margin-bottom: 30px;
  text-align: center;
  text-shadow: 0 0 12px rgba(29, 209, 161, 0.3);
}

:deep(.el-form-item__label) {
  color: #a0c0e0;
}

:deep(.el-input__wrapper),
:deep(.el-textarea__inner),
:deep(.el-select .el-input__wrapper) {
  background: rgba(12, 24, 50, 0.6);
  border: 1px solid rgba(100, 160, 220, 0.2);
  box-shadow: none;
}

:deep(.el-input__inner),
:deep(.el-textarea__inner) {
  color: #e0eaff;
}

:deep(.el-input__inner::placeholder),
:deep(.el-textarea__inner::placeholder) {
  color: #5a7a98;
}

:deep(.el-select__wrapper) {
  background: rgba(12, 24, 50, 0.6) !important;
  border: 1px solid rgba(100, 160, 220, 0.2) !important;
  box-shadow: none !important;
}

:deep(.el-select__wrapper .el-select__selected-item) {
  color: #e0eaff;
}

:deep(.el-select__wrapper .el-select__placeholder) {
  color: #5a7a98;
}

:deep(.el-input__count) {
  color: #5a7a98 !important;
  background: rgba(12, 24, 50, 0.95) !important;
  border-radius: 4px;
  padding: 0 4px;
}

:deep(.el-textarea .el-input__count) {
  right: 8px;
  bottom: 6px;
}

.video-uploader,
.cover-uploader {
  display: flex;
  flex-direction: column;
}

.upload-tip {
  font-size: 12px;
  color: #5a7a98;
  margin-top: 8px;
}

.video-preview {
  margin-top: 16px;
  max-width: 480px;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(100, 160, 220, 0.2);
}

.preview-player {
  width: 100%;
  display: block;
  background: #000;
}

.cover-preview {
  margin-top: 16px;
  max-width: 320px;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(100, 160, 220, 0.2);
}

.cover-preview img {
  width: 100%;
  display: block;
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  border: none;
}

:deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #7c3aed, #5b21b6);
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.4);
}

:deep(.el-switch.is-checked .el-switch__core) {
  background: #8b5cf6;
  border-color: #8b5cf6;
}
</style>
