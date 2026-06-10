
<template>
  <div class="create-painting">
    <el-card class="form-card">
      <h2 class="form-title">发布新作品</h2>

      <el-form
        ref="formRef"
        :model="paintingForm"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="作品标题" prop="title">
          <el-input
            v-model="paintingForm.title"
            placeholder="请输入作品标题"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="作品分类" prop="category">
          <el-select v-model="paintingForm.category" placeholder="请选择分类">
            <el-option label="War Thunder" value="War Thunder" />
            <el-option label="Forza Horizon" value="Forza Horizon" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>

        <el-form-item label="作品图片" prop="image">
          <el-upload
            class="image-uploader"
            action="#"
            :auto-upload="false"
            :on-change="handleImageChange"
            :on-remove="handleImageRemove"
            :limit="1"
            :file-list="fileList"
            accept=".jpg,.jpeg,.png,.gif,.webp"
          >
            <el-button type="primary" aria-label="上传图片">
              <el-icon><Upload /></el-icon>
              选择图片
            </el-button>
            <template #tip>
              <div class="upload-tip">
                支持格式：JPG、PNG、GIF、WEBP，单个文件不超过 5MB
              </div>
            </template>
          </el-upload>
          <div class="image-preview" v-if="imagePreviewUrl">
            <img :src="imagePreviewUrl" alt="预览" />
          </div>
        </el-form-item>

        <el-form-item label="作品描述" prop="description">
          <el-input
            v-model="paintingForm.description"
            type="textarea"
            :rows="5"
            placeholder="介绍一下你的作品吧..."
            maxlength="2000"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="标签">
          <el-input
            v-model="paintingForm.tags"
            placeholder="用逗号分隔多个标签,如:高达, MG, 红色"
          />
        </el-form-item>

        <el-divider />

        <el-form-item label="网盘地址">
          <el-input
            v-model="paintingForm.netdisk_url"
            placeholder="百度网盘、阿里云盘等分享链接（选填）"
          />
        </el-form-item>

        <el-form-item label="网盘密钥">
          <el-input
            v-model="paintingForm.netdisk_key"
            placeholder="提取码或访问密钥（选填）"
            maxlength="10"
            show-word-limit
          />
        </el-form-item>

        <el-divider />

        <el-form-item label="公开可见">
          <el-switch v-model="paintingForm.is_public" />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleSubmit"
            :loading="loading"
          >
            发布作品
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
import { paintingApi } from '@/api'
import { validatePaintingForm } from '@/utils/validate'
import { ElMessage } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'

const router = useRouter()

const formRef = ref(null)
const loading = ref(false)
const fileList = ref([])
const imagePreviewUrl = ref('')
const selectedFile = ref(null)

const paintingForm = reactive({
  title: '',
  category: '其他',
  description: '',
  tags: '',
  netdisk_url: '',
  netdisk_key: '',
  is_public: true
})

const rules = {
  title: [
    { required: true, message: '请输入作品标题', trigger: 'blur' },
    { max: 200, message: '标题不能超过200个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择作品分类', trigger: 'change' }
  ],
  image: [
    {
      required: true,
      validator: (rule, value, callback) => {
        if (!selectedFile.value) {
          callback(new Error('请上传作品图片'))
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
  ]
}

const handleImageChange = (uploadFile) => {
  const file = uploadFile.raw
  if (!file) return

  // 验证文件类型
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    ElMessage.error('不支持的文件格式，请上传 JPG、PNG、GIF 或 WEBP 格式的图片')
    fileList.value = []
    return
  }

  // 验证文件大小 (5MB)
  const maxSize = 5 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('图片大小不能超过 5MB')
    fileList.value = []
    return
  }

  selectedFile.value = file
  imagePreviewUrl.value = URL.createObjectURL(file)

  // 触发表单验证
  formRef.value?.validateField('image')
}

const handleImageRemove = () => {
  selectedFile.value = null
  imagePreviewUrl.value = ''
  fileList.value = []
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    if (!selectedFile.value) {
      ElMessage.error('请上传作品图片')
      return
    }

    const validation = validatePaintingForm({
      ...paintingForm,
      image_url: 'placeholder'
    })
    if (!validation.valid) {
      ElMessage.error(Object.values(validation.errors)[0])
      return
    }

    loading.value = true
    try {
      const formData = new FormData()
      formData.append('image', selectedFile.value)
      formData.append('title', paintingForm.title)
      formData.append('category', paintingForm.category)
      formData.append('description', paintingForm.description)
      formData.append('tags', paintingForm.tags)
      formData.append('is_public', paintingForm.is_public)
      formData.append('netdisk_url', paintingForm.netdisk_url)
      formData.append('netdisk_key', paintingForm.netdisk_key)

      const res = await paintingApi.createWithImage(formData)

      if (res) {
        ElMessage.success('作品发布成功')
        router.push('/my-paintings')
      } else {
        ElMessage.error('发布失败,请稍后重试')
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
  handleImageRemove()
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.create-painting {
  padding: 20px 0;
}

.form-card {
  max-width: 800px;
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
  color: #1a237e;
  background: transparent !important;
}

:deep(.el-divider) {
  border-color: rgba(100, 160, 220, 0.15);
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  border: none;
}

:deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #7c3aed, #5b21b6);
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.4);
}

:deep(.el-button:not(.el-button--primary)) {
  background: rgba(12, 24, 50, 0.6);
  border: 1px solid rgba(100, 160, 220, 0.2);
  color: #a0c0e0;
}

:deep(.el-button:not(.el-button--primary):hover) {
  border-color: rgba(100, 160, 220, 0.4);
  color: #48dbfb;
}

:deep(.el-switch.is-checked .el-switch__core) {
  background: #8b5cf6;
  border-color: #8b5cf6;
}

.image-uploader {
  display: flex;
  flex-direction: column;
}

.upload-tip {
  font-size: 12px;
  color: #5a7a98;
  margin-top: 8px;
}

.image-preview {
  margin-top: 16px;
  max-width: 300px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid rgba(100, 160, 220, 0.2);
}

.image-preview img {
  width: 100%;
  display: block;
}
</style>
