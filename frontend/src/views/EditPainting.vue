
<template>
  <div class="edit-painting">
    <el-card class="form-card">
      <h2 class="form-title">编辑作品</h2>

      <div v-if="loading" style="text-align: center; padding: 40px;">
        <LoadingSpinner />
      </div>

      <el-form
        v-else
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
              更换图片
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
            :loading="submitting"
          >
            保存修改
          </el-button>
          <el-button @click="goBack">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { usePaintingStore } from '@/stores/painting'
import { useUserStore } from '@/stores/user'
import { paintingApi } from '@/api'
import { validatePaintingForm } from '@/utils/validate'
import { ElMessage } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'

const router = useRouter()
const route = useRoute()
const paintingStore = usePaintingStore()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(true)
const submitting = ref(false)
const fileList = ref([])
const imagePreviewUrl = ref('')
const selectedFile = ref(null)
const originalImageUrl = ref('')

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
  ]
}

onMounted(async () => {
  const id = parseInt(route.params.id)
  const painting = await paintingStore.fetchPaintingById(id)

  if (!painting) {
    ElMessage.error('作品不存在')
    router.push('/my-paintings')
    return
  }

  // 检查是否为作品作者
  if (painting.owner_id !== userStore.user?.id) {
    ElMessage.error('无权编辑此作品')
    router.push('/my-paintings')
    return
  }

  // 填充表单
  paintingForm.title = painting.title || ''
  paintingForm.category = painting.category || '其他'
  paintingForm.description = painting.description || ''
  paintingForm.tags = Array.isArray(painting.tags) ? painting.tags.join(', ') : (painting.tags || '')
  paintingForm.is_public = painting.is_public !== false
  paintingForm.netdisk_url = painting.netdisk_url || ''
  paintingForm.netdisk_key = painting.netdisk_key || ''

  // 设置当前图片预览
  originalImageUrl.value = painting.image_url || ''
  imagePreviewUrl.value = painting.image_url || ''

  loading.value = false
})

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
}

const handleImageRemove = () => {
  selectedFile.value = null
  imagePreviewUrl.value = originalImageUrl.value
  fileList.value = []
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    const validation = validatePaintingForm({
      ...paintingForm,
      image_url: 'placeholder'
    })
    if (!validation.valid) {
      ElMessage.error(Object.values(validation.errors)[0])
      return
    }

    submitting.value = true
    try {
      const id = parseInt(route.params.id)

      let result
      if (selectedFile.value) {
        // 上传了新图片，使用 multipart/form-data
        const formData = new FormData()
        formData.append('image', selectedFile.value)
        formData.append('title', paintingForm.title)
        formData.append('category', paintingForm.category)
        formData.append('description', paintingForm.description)
        formData.append('tags', paintingForm.tags)
        formData.append('is_public', paintingForm.is_public)
        formData.append('netdisk_url', paintingForm.netdisk_url)
        formData.append('netdisk_key', paintingForm.netdisk_key)
        result = await paintingApi.updateWithImage(id, formData)
      } else {
        // 没有更换图片，使用 JSON
        result = await paintingStore.updatePainting(id, {
          ...paintingForm,
          image_url: originalImageUrl.value
        })
      }

      if (result && (result.success || result.id)) {
        ElMessage.success('作品更新成功')
        router.push(`/paintings/${id}`)
      } else {
        ElMessage.error('更新失败，请稍后重试')
      }
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '更新失败')
    } finally {
      submitting.value = false
    }
  })
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.edit-painting {
  padding: 20px 0;
}

.form-card {
  max-width: 800px;
  margin: 0 auto;
  padding: 30px;
}

.form-title {
  font-size: 28px;
  color: #303133;
  margin-bottom: 30px;
  text-align: center;
}

.image-uploader {
  display: flex;
  flex-direction: column;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.image-preview {
  margin-top: 16px;
  max-width: 300px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #e4e7ed;
}

.image-preview img {
  width: 100%;
  display: block;
}
</style>
