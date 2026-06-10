

import { defineStore } from 'pinia'
import { ref } from 'vue'
import { paintingApi, likeApi } from '@/api'
import { ElMessage } from 'element-plus'

export const usePaintingStore = defineStore('painting', () => {
  const paintings = ref([])
  const currentPainting = ref(null)
  const myPaintings = ref([])
  const loading = ref(false)

  async function fetchPaintings(params = {}) {
    loading.value = true
    try {
      const res = await paintingApi.getList(params)
      paintings.value = res
      return res
    } catch (error) {
      ElMessage.error('获取作品列表失败')
      return []
    } finally {
      loading.value = false
    }
  }

  async function fetchPaintingById(id) {
    loading.value = true
    try {
      const res = await paintingApi.getById(id)
      currentPainting.value = res
      return res
    } catch (error) {
      ElMessage.error('获取作品详情失败')
      return null
    } finally {
      loading.value = false
    }
  }

  async function createPainting(data) {
    try {
      const res = await paintingApi.create(data)
      ElMessage.success('作品发布成功')
      return { success: true, data: res }
    } catch (error) {
      return { success: false, error }
    }
  }

  async function updatePainting(id, data) {
    try {
      const res = await paintingApi.update(id, data)
      ElMessage.success('作品更新成功')

      if (currentPainting.value?.id === id) {
        currentPainting.value = res
      }

      const index = myPaintings.value.findIndex(p => p.id === id)
      if (index !== -1) {
        myPaintings.value[index] = res
      }

      return { success: true, data: res }
    } catch (error) {
      return { success: false, error }
    }
  }

  async function deletePainting(id) {
    try {
      await paintingApi.delete(id)
      ElMessage.success('作品删除成功')

      paintings.value = paintings.value.filter(p => p.id !== id)
      myPaintings.value = myPaintings.value.filter(p => p.id !== id)

      return { success: true }
    } catch (error) {
      return { success: false, error }
    }
  }

  async function fetchMyPaintings() {
    loading.value = true
    try {
      const res = await paintingApi.getMyPaintings()
      myPaintings.value = res
      return res
    } catch (error) {
      ElMessage.error('获取我的作品失败')
      return []
    } finally {
      loading.value = false
    }
  }


  async function fetchLikeStats(paintingId) {
    try {
      const stats = await likeApi.getStats(paintingId)
      return stats
    } catch (error) {
      console.error('获取点赞统计失败:', error)
      return { awesome_count: 0, normal_count: 0, total_count: 0 }
    }
  }

  async function toggleLike(paintingId, likeType) {
    try {
      const res = await likeApi.create(paintingId, { like_type: likeType })
      ElMessage.success(likeType === 'awesome' ? '夯爆了！🔥' : '已点赞 👍')
      return { success: true, data: res }
    } catch (error) {
      if (error.response?.status === 400) {
        ElMessage.warning('已经点赞过该作品')
      } else {
        ElMessage.error('操作失败')
      }
      return { success: false, error }
    }
  }

  async function cancelLike(paintingId) {
    try {
      await likeApi.delete(paintingId)
      ElMessage.info('已取消点赞')
      return { success: true }
    } catch (error) {
      ElMessage.error('取消失败')
      return { success: false, error }
    }
  }

  async function checkUserLiked(paintingId) {
    try {
      const res = await likeApi.checkLiked(paintingId)
      return res
    } catch (error) {
      console.error('检查点赞状态失败:', error)
      return { liked: false, like_type: null }
    }
  }

  function clearCurrentPainting() {
    currentPainting.value = null
  }

  return {
    paintings,
    currentPainting,
    myPaintings,
    loading,
    fetchPaintings,
    fetchPaintingById,
    createPainting,
    updatePainting,
    deletePainting,
    fetchMyPaintings,
    clearCurrentPainting,
    fetchLikeStats,
    toggleLike,
    cancelLike,
    checkUserLiked
  }
})
