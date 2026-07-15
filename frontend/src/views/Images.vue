<template>
  <div class="images-container">
    <Header/>
    <el-container>
      <el-main>
        <div class="upload-section">
          <el-upload
            class="upload-demo"
            drag
            :auto-upload="false"
            :on-change="handleFileChange"
            :multiple="true"
            accept="image/*"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持jpg、jpeg、png、gif、bmp、webp、tiff格式，最大50MB
              </div>
            </template>
          </el-upload>
          <el-button type="primary" @click="handleUpload" :disabled="!selectedFiles.length" :loading="uploading">
            上传图片
          </el-button>
        </div>

        <div class="images-list">
          <h3>我的图片</h3>
          <el-row :gutter="20">
            <el-col :span="6" v-for="image in images" :key="image.id">
              <el-card class="image-card">
                <div class="image-preview">
                  <el-tabs v-model="image.activeTab">
                    <el-tab-pane label="原图" name="original">
                      <img v-if="image.originalPreviewUrl" :src="image.originalPreviewUrl" class="preview-img">
                      <div v-else class="placeholder">图片加载中...</div>
                    </el-tab-pane>
                    <el-tab-pane label="处理后" name="processed" v-if="image.status === 'completed' && image.processed_filename">
                      <img v-if="image.processedPreviewUrl" :src="image.processedPreviewUrl" class="preview-img">
                      <div v-else class="placeholder">处理后图片加载中...</div>
                    </el-tab-pane>
                  </el-tabs>
                </div>
                <div class="image-info">
                  <p>{{ image.original_filename }}</p>
                  <p>状态: {{ image.status }}</p>
                  <div class="button-group">
                    <el-button size="small" @click="handleDownload(image, 'original')">下载原图</el-button>
                    <el-button size="small" type="success" @click="handleDownload(image, 'processed')" v-if="image.status === 'completed' && image.processed_filename">下载处理后</el-button>
                    <el-button size="small" type="danger" @click="handleDelete(image)">删除</el-button>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import Header from '@/components/header.vue'
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { uploadImage, batchUploadImages, getUserImages, downloadImage, deleteImage, downloadProcessedImage } from '@/api/images'

export default {
  name: 'Images',
  components: { UploadFilled, Header },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const authStore = useAuthStore()

    const user = computed(() => authStore.user)
    const activeMenu = computed(() => route.path)
    const selectedFiles = ref([])
    const images = ref([])
    const uploading = ref(false)
    const pollingTasks = ref([])

    const handleSelect = (index) => {
      router.push(index)
    }

    const handleLogout = () => {
      authStore.clearAuth()
      router.push('/login')
    }

    const handleFileChange = (file) => {
      if (!selectedFiles.value.find(f => f.name === file.name)) {
        selectedFiles.value.push(file.raw)
      }
    }

    const handleUpload = async () => {
      uploading.value = true
      try {
        let response
        if (selectedFiles.value.length === 1) {
          const userId = authStore.user?.id
          response = await uploadImage(selectedFiles.value[0], userId)
          if (response.task_id) {
            startPollingTask(response.task_id)
          }
        } else {
          response = await batchUploadImages(selectedFiles.value)
          if (response.task_id) {
            startPollingTask(response.task_id)
          }
        }
        ElMessage.success('上传成功')
        selectedFiles.value = []
        await loadImages()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '上传失败')
      } finally {
        uploading.value = false
      }
    }

    const startPollingTask = (taskId) => {
      const interval = setInterval(async () => {
        try {
          const res = await getTaskStatus(taskId)
          if (res.status === 'SUCCESS' || res.status === 'FAILURE') {
            clearInterval(interval)
            pollingTasks.value = pollingTasks.value.filter(t => t !== interval)
            await loadImages()
          }
        } catch (error) {
          console.error('轮询任务状态失败:', error)
        }
      }, 2000)
      pollingTasks.value.push(interval)
    }

    const loadImages = async () => {
    try {
      // 先释放之前创建的对象URL，防止内存泄漏
      for (const img of images.value) {
        if (img.originalPreviewUrl) {
          URL.revokeObjectURL(img.originalPreviewUrl)
        }
        if (img.processedPreviewUrl) {
          URL.revokeObjectURL(img.processedPreviewUrl)
        }
      }
      
      const userId = authStore.user?.id
      const res = await getUserImages(userId)
      images.value = res.images
      for (const img of images.value) {
        img.activeTab = 'original'
        img.originalPreviewUrl = await getImagePreviewUrl(img.id, 'original')
        if (img.status === 'completed' && img.processed_filename) {
          img.processedPreviewUrl = await getImagePreviewUrl(img.id, 'processed')
        }
      }
    } catch (error) {
      ElMessage.error('加载图片失败')
    }
  }

    const getImagePreviewUrl = async (imageId, type = 'original') => {
      try {
        const token = localStorage.getItem('token')
        const endpoint = type === 'original' 
          ? `/api/v1/images/${imageId}/download`
          : `/api/v1/images/${imageId}/download-processed`
        const response = await fetch(endpoint, {
          headers: { Authorization: `Bearer ${token}` }
        })
        if (!response.ok) throw new Error('Failed to load image')
        const blob = await response.blob()
        return URL.createObjectURL(blob)
      } catch (error) {
        console.error('Image load error:', error)
        return null
      }
    }

    const handleDownload = async (image, type = 'original') => {
      try {
        let blob
        let filename
        if (type === 'original') {
          blob = await downloadImage(image.id)
          filename = image.original_filename
        } else {
          blob = await downloadProcessedImage(image.id)
          filename = image.processed_filename
        }
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = filename
        a.click()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        ElMessage.error('下载失败')
        console.log(error)
      }
    }

    const handleDelete = async (image) => {
    try {
      await ElMessageBox.confirm('确定要删除这张图片吗?', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      
      // 在删除前释放预览URL占用的内存
      if (image.originalPreviewUrl) {
        URL.revokeObjectURL(image.originalPreviewUrl)
      }
      if (image.processedPreviewUrl) {
        URL.revokeObjectURL(image.processedPreviewUrl)
      }
      
      await deleteImage(image.id)
      ElMessage.success('删除成功')
      await loadImages()
    } catch (error) {
      if (error !== 'cancel') {
        ElMessage.error('删除失败')
      }
    }
  }

    onMounted(() => {
      loadImages()
    })

    return {
      user,
      activeMenu,
      selectedFiles,
      images,
      uploading,
      handleSelect,
      handleLogout,
      handleFileChange,
      handleUpload,
      handleDownload,
      handleDelete,
      getImagePreviewUrl,
    }
  }
}
</script>

<style scoped>
.images-container {
  min-height: 100vh;
}

.el-header {
  background-color: #545c64;
  color: #fff;
  display: flex;
  align-items: center;
  padding: 0;
}

.header-content {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.header-content h1 {
  font-size: 20px;
  margin: 0;
}

.el-menu {
  flex: 1;
  margin: 0 20px;
  border: none;
  background-color: transparent;
}

.el-menu-item {
  color: #fff;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.upload-section {
  margin-bottom: 30px;
}

.upload-demo {
  margin-bottom: 20px;
}

.images-list h3 {
  margin-bottom: 20px;
}

.image-card {
  margin-bottom: 20px;
}

.image-preview {
  height: 150px;
  background-color: #f5f7fa;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 10px;
}

.image-info p {
  margin: 5px 0;
  font-size: 14px;
}

.button-group {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.preview-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 4px;
}

:deep(.el-tabs__header) {
  margin: 0 0 10px 0;
}

:deep(.el-tabs__content) {
  height: 130px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>