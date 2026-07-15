<template>
  <div class="idphoto-container">
    <Header />
    <el-container>
      <el-main>
        <h2 class="page-title">证件照制作</h2>
        
        <div class="content-wrapper">
          <!-- 左侧：上传和设置区域 -->
          <div class="left-section">
            <!-- 图片上传区域 -->
            <div class="upload-section">
              <el-upload
                class="avatar-uploader"
                :show-file-list="false"
                :on-change="handleFileChange"
                :before-upload="beforeUpload"
                accept="image/*"
                drag
              >
                <img v-if="originalImage" :src="originalImage" class="avatar" />
                <div v-else class="el-upload-dragger">
                  <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                  <div class="el-upload__text">
                    拖拽图片到此处或 <em>点击上传</em>
                  </div>
                  <div class="el-upload__tip">
                    支持 jpg、png 格式，文件大小不超过 10MB
                  </div>
                </div>
              </el-upload>
            </div>

            <!-- 证件照尺寸选择 -->
            <el-card class="settings-card">
              <template #header>
                <div class="card-header">
                  <span>证件照尺寸</span>
                </div>
              </template>
              <el-select v-model="selectedSize" placeholder="选择尺寸" @change="handleSizeChange" style="width: 100%; margin-bottom: 15px;">
                <el-option v-for="size in sizeOptions" :key="size.label" :label="size.label" :value="size.label" />
              </el-select>
              
              <div class="custom-size">
                <el-input-number v-model="customWidth" :min="100" :max="2000" label="宽度" />
                <span style="margin: 0 10px;">×</span>
                <el-input-number v-model="customHeight" :min="100" :max="2000" label="高度" />
                <span style="margin-left: 10px; color: #999;">px</span>
              </div>
            </el-card>

            <!-- 背景色选择 -->
            <el-card class="settings-card">
              <template #header>
                <div class="card-header">
                  <span>背景颜色</span>
                </div>
              </template>
              <div class="color-options">
                <div
                  v-for="color in colorOptions"
                  :key="color.value"
                  class="color-option"
                  :class="{ active: selectedColor === color.value }"
                  :style="{ backgroundColor: `#${color.value}` }"
                  @click="selectedColor = color.value"
                >
                  <span class="color-label">{{ color.label }}</span>
                </div>
              </div>
              <div class="custom-color">
                <span>自定义颜色：</span>
                <el-color-picker v-model="customColor" @change="handleCustomColorChange" />
              </div>
            </el-card>

            <!-- 美颜设置 -->
            <el-card class="settings-card">
              <template #header>
                <div class="card-header">
                  <span>美颜设置</span>
                </div>
              </template>
              <div class="beauty-settings">
                <div class="setting-item">
                  <span>亮度</span>
                  <el-slider v-model="brightness" :min="-50" :max="50" show-input />
                </div>
                <div class="setting-item">
                  <span>对比度</span>
                  <el-slider v-model="contrast" :min="-50" :max="50" show-input />
                </div>
                <div class="setting-item">
                  <span>锐化</span>
                  <el-slider v-model="sharpen" :min="0" :max="50" show-input />
                </div>
                <div class="setting-item">
                  <span>饱和度</span>
                  <el-slider v-model="saturation" :min="-50" :max="50" show-input />
                </div>
              </div>
            </el-card>

            <!-- 操作按钮 -->
            <div class="action-buttons">
              <el-button
                type="primary"
                size="large"
                :loading="processing"
                :disabled="!originalImage"
                @click="generateIDPhoto"
              >
                {{ processing ? '处理中...' : '生成证件照' }}
              </el-button>
            </div>
          </div>

          <!-- 右侧：预览和下载区域 -->
          <div class="right-section">
            <!-- 标准证件照预览 -->
            <el-card class="preview-card">
              <template #header>
                <div class="card-header">
                  <span>标准证件照</span>
                  <el-button
                    v-if="standardImage"
                    type="primary"
                    size="small"
                    @click="downloadImage(standardImage, 'idphoto_standard.jpg')"
                  >
                    下载
                  </el-button>
                </div>
              </template>
              <div class="preview-wrapper">
                <img v-if="standardImage" :src="standardImage" class="preview-image" />
                <div v-else class="placeholder">请先生成证件照</div>
              </div>
            </el-card>

            <!-- 高清证件照预览 -->
            <el-card class="preview-card" style="margin-top: 20px;">
              <template #header>
                <div class="card-header">
                  <span>高清证件照</span>
                  <el-button
                    v-if="hdImage"
                    type="primary"
                    size="small"
                    @click="downloadImage(hdImage, 'idphoto_hd.jpg')"
                  >
                    下载
                  </el-button>
                </div>
              </template>
              <div class="preview-wrapper">
                <img v-if="hdImage" :src="hdImage" class="preview-image" />
                <div v-else class="placeholder">请先生成证件照</div>
              </div>
            </el-card>

            <!-- 排版照预览 -->
            <el-card class="preview-card" style="margin-top: 20px;">
              <template #header>
                <div class="card-header">
                  <span>六寸排版照</span>
                  <div>
                    <el-button
                      v-if="standardImage"
                      type="success"
                      size="small"
                      :loading="generatingLayout"
                      @click="generateLayout"
                      style="margin-right: 10px;"
                    >
                      生成排版照
                    </el-button>
                    <el-button
                      v-if="layoutImage"
                      type="primary"
                      size="small"
                      @click="downloadImage(layoutImage, 'idphoto_layout.jpg')"
                    >
                      下载
                    </el-button>
                  </div>
                </div>
              </template>
              <div class="preview-wrapper">
                <img v-if="layoutImage" :src="layoutImage" class="preview-image layout" />
                <div v-else class="placeholder">请先生成证件照和排版照</div>
              </div>
            </el-card>
          </div>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import Header from '@/components/header.vue'
import {
  generateIdPhoto,
  addBackground,
  generateLayoutPhotos
} from '@/api/idphoto'
import { uploadImage, uploadProcessedImage } from '@/api/images'
import { useAuthStore } from '@/stores/auth'
import { createHistory } from '@/api/history'

export default {
  name: 'IDPhoto',
  components: {
    Header,
    UploadFilled
  },
  setup() {
    // 状态管理
    const originalImage = ref('')
    const standardImage = ref('')
    const hdImage = ref('')
    const layoutImage = ref('')
    const processing = ref(false)
    const generatingLayout = ref(false)
    const selectedFile = ref(null)
    const authStore = useAuthStore()
    const processingStartTime = ref(0)

    // 尺寸设置
    const sizeOptions = [
      { label: '一寸 (295×413)', value: { width: 295, height: 413 } },
      { label: '二寸 (413×579)', value: { width: 413, height: 579 } },
      { label: '小一寸 (260×378)', value: { width: 260, height: 378 } },
      { label: '大一寸 (390×567)', value: { width: 390, height: 567 } }
    ]
    const selectedSize = ref(sizeOptions[0].label)
    const customWidth = ref(295)
    const customHeight = ref(413)

    // 颜色设置
    const selectedColor = ref('0000FF')
    const customColor = ref('#0000FF')
    const colorOptions = [
      { label: '红', value: 'FF0000' },
      { label: '蓝', value: '0000FF' },
      { label: '白', value: 'FFFFFF' },
      { label: '深蓝', value: '438EDB' },
      { label: '浅蓝', value: 'A6D7F6' }
    ]

    // 美颜设置
    const brightness = ref(0)
    const contrast = ref(0)
    const sharpen = ref(0)
    const saturation = ref(0)

    // 存储中间结果
    const transparentStandardBase64 = ref('')
    const transparentHDBase64 = ref('')
    const currentStandardBase64 = ref('')
    const currentHDBase64 = ref('')
    const currentBgBase64 = ref('')
    const currentHDBgBase64 = ref('')
    const currentLayoutBase64 = ref('')

    /**
     * 处理文件选择
     */
    const handleFileChange = (file) => {
      const isImage = file.raw.type.startsWith('image/')
      const isLt10M = file.size / 1024 / 1024 < 10

      if (!isImage) {
        ElMessage.error('只能上传图片文件!')
        return
      }
      if (!isLt10M) {
        ElMessage.error('图片文件大小不能超过 10MB!')
        return
      }

      selectedFile.value = file.raw
      const reader = new FileReader()
      reader.readAsDataURL(file.raw)
      reader.onload = () => {
        originalImage.value = reader.result
        // 清空之前的结果
        standardImage.value = ''
        hdImage.value = ''
        layoutImage.value = ''
        currentStandardBase64.value = ''
        currentHDBase64.value = ''
        currentBgBase64.value = ''
        currentHDBgBase64.value = ''
        currentLayoutBase64.value = ''
      }
    }

    /**
     * 上传前验证
     */
    const beforeUpload = () => {
      return false // 阻止自动上传，手动处理
    }

    /**
     * 处理尺寸选择
     */
    const handleSizeChange = (label) => {
      const selectedSizeObj = sizeOptions.find(size => size.label === label)
      if (selectedSizeObj) {
        customWidth.value = selectedSizeObj.value.width
        customHeight.value = selectedSizeObj.value.height
      }
    }

    /**
     * 处理自定义颜色
     */
    const handleCustomColorChange = (color) => {
      selectedColor.value = color.replace('#', '')
    }

    /**
     * 将base64转换为File对象
     */
    const base64ToFile = (base64, filename, mimeType = 'image/png') => {
      try {
        // 检查base64是否包含data URL前缀
        let base64Data = base64
        let detectedMime = mimeType
        
        if (base64.includes(',')) {
          const arr = base64.split(',')
          const mimeMatch = arr[0].match(/:(.*?);/)
          if (mimeMatch) {
            detectedMime = mimeMatch[1]
          }
          base64Data = arr[1]
        }
        
        // 解码base64
        const bstr = atob(base64Data)
        let n = bstr.length
        const u8arr = new Uint8Array(n)
        while (n--) {
          u8arr[n] = bstr.charCodeAt(n)
        }
        return new File([u8arr], filename, { type: detectedMime })
      } catch (error) {
        console.error('base64ToFile error:', error)
        console.error('Base64 length:', base64 ? base64.length : 0)
        console.error('Base64 first 100 chars:', base64 ? base64.substring(0, 100) : 'empty')
        throw error
      }
    }

    /**
     * 上传图片到后端(原图+处理后的证件照)
     */
    const uploadImagesToBackend = async (originalFile, processedBase64) => {
      try {
        const userId = authStore.user?.id
        if (!userId){
          ElMessage.error('用户未登录，无法上传图片')
          return { success: false }
        }

        // 上传原图
        const uploadResponse = await uploadImage(originalFile, userId, true)
        const imageId = uploadResponse.image.id

        // 将处理后的base64转换为File上传
        const timestamp = Date.now()
        const processedFilename = `idphoto_${timestamp}_processed.jpg`
        const processedFile = base64ToFile(processedBase64, processedFilename, 'image/jpeg')
        await uploadProcessedImage(imageId, processedFile)
        ElMessage.success('图片上传成功')
        return { success: true, imageId, userId }
      }catch (error) {
        ElMessage.error('图片上传失败')
        return { success: false }
      }
    }

    /**
     * 使用新的背景色重新生成证件照
     */
    const regenerateWithNewColor = async (color) => {
      if (!currentStandardBase64.value) return
      
      try {
        // 重新为标准证件照添加背景色
        const standardFile = base64ToFile(currentStandardBase64.value, 'standard.png', 'image/png')
        const bgResult = await addBackground(standardFile, {
          color: color
        })

        if (bgResult.status) {
          // 检查是否已经包含 data URL 前缀
          standardImage.value = bgResult.image_base64.includes('data:') 
            ? bgResult.image_base64 
            : `data:image/jpeg;base64,${bgResult.image_base64}`
          currentBgBase64.value = bgResult.image_base64.includes('data:') 
            ? bgResult.image_base64.split(',')[1] 
            : bgResult.image_base64
        }

        // 重新为高清证件照添加背景色
        if (currentHDBase64.value) {
          const hdFile = base64ToFile(currentHDBase64.value, 'hd.png', 'image/png')
          const hdBgResult = await addBackground(hdFile, {
            color: color
          })

          if (hdBgResult.status) {
            // 检查是否已经包含 data URL 前缀
            hdImage.value = hdBgResult.image_base64.includes('data:') 
              ? hdBgResult.image_base64 
              : `data:image/jpeg;base64,${hdBgResult.image_base64}`
            currentHDBgBase64.value = hdBgResult.image_base64.includes('data:') 
              ? hdBgResult.image_base64.split(',')[1] 
              : hdBgResult.image_base64
          }
        }

        // 清空排版照，需要重新生成
        layoutImage.value = ''
        currentLayoutBase64.value = ''
      } catch (error) {
        console.error('重新生成背景色失败:', error)
      }
    }

    /**
     * 生成证件照
     */
    const generateIDPhoto = async () => {
      if (!selectedFile.value) {
        ElMessage.warning('请先上传图片!')
        return
      }

      processing.value = true
      processingStartTime.value = Date.now()
      let success = false
      let errorMessage = ''
      let uploadResult = null

      try {
        // 第一步：生成透明底证件照
        const result = await generateIdPhoto(selectedFile.value, {
          height: customHeight.value,
          width: customWidth.value,
          brightness_strength: brightness.value,
          contrast_strength: contrast.value,
          sharpen_strength: sharpen.value,
          saturation_strength: saturation.value
        })

        if (result.status) {
          // 保存透明底的base64（添加data URL前缀用于显示）
          transparentStandardBase64.value = result.image_base64_standard.includes('data:') 
            ? result.image_base64_standard 
            : `data:image/png;base64,${result.image_base64_standard}`
          currentStandardBase64.value = result.image_base64_standard.includes('data:') 
            ? result.image_base64_standard.split(',')[1] 
            : result.image_base64_standard
          if (result.image_base64_hd) {
            transparentHDBase64.value = result.image_base64_hd.includes('data:') 
              ? result.image_base64_hd 
              : `data:image/png;base64,${result.image_base64_hd}`
            currentHDBase64.value = result.image_base64_hd.includes('data:') 
              ? result.image_base64_hd.split(',')[1] 
              : result.image_base64_hd
          }

          // 第二步：为标准证件照添加背景色
          const standardFile = base64ToFile(currentStandardBase64.value, 'standard.png', 'image/png')
          const bgResult = await addBackground(standardFile, {
            color: selectedColor.value
          })

          if (bgResult.status) {
            // 检查是否已经包含 data URL 前缀
            standardImage.value = bgResult.image_base64.includes('data:') 
              ? bgResult.image_base64 
              : `data:image/jpeg;base64,${bgResult.image_base64}`
            currentBgBase64.value = bgResult.image_base64.includes('data:') 
              ? bgResult.image_base64.split(',')[1] 
              : bgResult.image_base64
          }

          // 第三步：为高清证件照添加背景色
          if (currentHDBase64.value) {
            const hdFile = base64ToFile(currentHDBase64.value, 'hd.png', 'image/png')
            const hdBgResult = await addBackground(hdFile, {
              color: selectedColor.value
            })

            if (hdBgResult.status) {
              // 检查是否已经包含 data URL 前缀
              hdImage.value = hdBgResult.image_base64.includes('data:') 
                ? hdBgResult.image_base64 
                : `data:image/jpeg;base64,${hdBgResult.image_base64}`
              currentHDBgBase64.value = hdBgResult.image_base64.includes('data:') 
                ? hdBgResult.image_base64.split(',')[1] 
                : hdBgResult.image_base64
            }
          }

          ElMessage.success('证件照生成成功!')
          success = true
          
          // 上传原图和处理后的证件照到后端
          if (currentBgBase64.value) {
            uploadResult = await uploadImagesToBackend(selectedFile.value, currentBgBase64.value)
          }

        } else {
          ElMessage.error('证件照生成失败，请检查图片是否包含清晰的人脸')
          errorMessage = '证件照生成失败，请检查图片是否包含清晰的人脸'
        }
      } catch (error) {
        console.error('生成证件照失败:', error)
        ElMessage.error('生成证件照失败，请确保HivisionIDPhotos服务已启动')
        errorMessage = '生成证件照失败，请确保HivisionIDPhotos服务已启动'
      } finally {
        processing.value = false
        
        // 计算处理时间
        const processingTime = Date.now() - processingStartTime.value
        
        // 添加历史记录
        if (uploadResult && uploadResult.success) {
          try {
            const historyData = {
              process_type: 'idphoto',
              process_params: {
                width: customWidth.value,
                height: customHeight.value,
                color: selectedColor.value,
                brightness: brightness.value,
                contrast: contrast.value,
                sharpen: sharpen.value,
                saturation: saturation.value
              },
              image_id: uploadResult.imageId,
              user_id: uploadResult.userId,
              result_path: `/images/${uploadResult.imageId}/processed`,
              result_size: selectedFile.value.size,
              processing_time: processingTime / 1000,
              success: success,
              error_message: errorMessage || null
            }
            await createHistory(historyData)
          } catch (historyError) {
            console.error('添加历史记录失败:', historyError)
          }
        }
      }
    }

    /**
     * 生成排版照
     */
    const generateLayout = async () => {
      if (!currentBgBase64.value) {
        ElMessage.warning('请先生成证件照!')
        return
      }

      generatingLayout.value = true
      try {
        const layoutFile = base64ToFile(currentBgBase64.value, 'standard.jpg', 'image/jpeg')
        const result = await generateLayoutPhotos(layoutFile, {
          height: customHeight.value,
          width: customWidth.value
        })

        if (result.status) {
          // 检查是否已经包含 data URL 前缀
          layoutImage.value = result.image_base64.includes('data:') 
            ? result.image_base64 
            : `data:image/jpeg;base64,${result.image_base64}`
          currentLayoutBase64.value = result.image_base64.includes('data:') 
            ? result.image_base64.split(',')[1] 
            : result.image_base64
          ElMessage.success('排版照生成成功!')
        } else {
          ElMessage.error('排版照生成失败')
        }
      } catch (error) {
        console.error('生成排版照失败:', error)
        ElMessage.error('生成排版照失败')
      } finally {
        generatingLayout.value = false
      }
    }

    /**
     * 下载图片
     */
    const downloadImage = (imageData, filename) => {
      const link = document.createElement('a')
      link.href = imageData
      link.download = filename
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    }

    // 监听背景色变化，自动重新生成带背景的证件照
    watch(selectedColor, async (newColor) => {
      if (currentStandardBase64.value) {
        await regenerateWithNewColor(newColor)
      }
    })

    return {
      originalImage,
      standardImage,
      hdImage,
      layoutImage,
      processing,
      generatingLayout,
      sizeOptions,
      selectedSize,
      customWidth,
      customHeight,
      selectedColor,
      customColor,
      colorOptions,
      brightness,
      contrast,
      sharpen,
      saturation,
      handleFileChange,
      beforeUpload,
      handleSizeChange,
      handleCustomColorChange,
      generateIDPhoto,
      generateLayout,
      downloadImage
    }
  }
}
</script>

<style scoped>
.idphoto-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.page-title {
  text-align: center;
  margin: 20px 0;
  color: #303133;
}

.content-wrapper {
  display: flex;
  gap: 20px;
  padding: 0 20px;
}

.left-section {
  flex: 1;
  max-width: 500px;
}

.right-section {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.upload-section {
  margin-bottom: 20px;
}

.avatar-uploader {
  width: 100%;
}

.avatar {
  width: 100%;
  max-height: 400px;
  object-fit: contain;
  border-radius: 8px;
}

.el-upload-dragger {
  width: 100%;
  padding: 40px 20px;
}

.el-upload__text {
  margin: 10px 0;
}

.el-upload__tip {
  color: #909399;
  font-size: 12px;
}

.settings-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.custom-size {
  display: flex;
  align-items: center;
}

.color-options {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 15px;
}

.color-option {
  width: 60px;
  height: 40px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.3s;
  position: relative;
}

.color-option:hover {
  transform: scale(1.05);
}

.color-option.active {
  border-color: #409eff;
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.3);
}

.color-label {
  color: #fff;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.5);
  font-size: 12px;
  font-weight: bold;
}

.custom-color {
  display: flex;
  align-items: center;
  gap: 10px;
}

.beauty-settings {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.setting-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.setting-item span {
  width: 60px;
  flex-shrink: 0;
}

.setting-item .el-slider {
  flex: 1;
}

.action-buttons {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.action-buttons .el-button {
  width: 100%;
}

.preview-card {
  flex-shrink: 0;
}

.preview-wrapper {
  min-height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #fafafa;
  border-radius: 4px;
}

.preview-image {
  max-width: 100%;
  max-height: 300px;
  object-fit: contain;
  border-radius: 4px;
}

.preview-image.layout {
  max-height: 350px;
}

.placeholder {
  color: #909399;
  font-size: 14px;
}

@media (max-width: 1200px) {
  .content-wrapper {
    flex-direction: column;
  }
  
  .left-section {
    max-width: 100%;
  }
}
</style>