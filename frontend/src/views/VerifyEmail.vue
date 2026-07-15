<template>
  <div class="verify-container">
    <el-card class="verify-card" v-if="!loading">
      <div v-if="success" class="success-content">
        <!-- <el-icon class="success-icon" size="64" color="#67c23a">
          <CheckCircle />
        </el-icon> -->
        <div class="success-icon" style="font-size: 64px; color: #67c23a;">✓</div>
        <h2>验证成功！</h2>
        <p>您的邮箱已成功验证，现在可以登录了。</p>
        <el-button type="primary" @click="$router.push('/login')">立即登录</el-button>
      </div>
      <div v-else class="error-content">
        <!-- <el-icon class="error-icon" size="64" color="#f56c6c">
          <XCircle />
        </el-icon> -->
        <div class="error-icon" style="font-size: 64px; color: #f56c6c;">✗</div>
        <h2>验证失败</h2>
        <p>{{ errorMessage }}</p>
        <el-button type="primary" @click="resendEmail">重新发送验证邮件</el-button>
      </div>
    </el-card>
    <el-loading v-else text="验证中..."></el-loading>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
// import { CheckCircle, XCircle } from '@element-plus/icons-vue'
import { verifyEmail, resendVerification } from '@/api/auth'

export default {
  name: 'VerifyEmail',
  components: { },
  setup() {
    const route = useRoute()
    const router = useRouter()
    const loading = ref(true)
    const success = ref(false)
    const errorMessage = ref('')

    const handleVerify = async () => {
      const token = route.query.token
      if (!token) {
        errorMessage.value = '验证链接无效'
        loading.value = false
        return
      }

      try {
        await verifyEmail(token)
        success.value = true
      } catch (error) {
        errorMessage.value = error.response?.data?.detail || '验证失败'
        success.value = false
      } finally {
        loading.value = false
      }
    }

    const resendEmail = async () => {
      // 可以从URL参数获取邮箱，或者让用户输入
      ElMessage.info('功能开发中，请返回登录页面使用"重新发送验证邮件"功能')
      router.push('/login')
    }

    onMounted(() => {
      handleVerify()
    })

    return {
      loading,
      success,
      errorMessage,
      resendEmail
    }
  }
}
</script>

<style scoped>
.verify-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.verify-card {
  width: 400px;
  padding: 40px;
  text-align: center;
}

.success-icon, .error-icon {
  margin-bottom: 20px;
}

.success-content h2, .error-content h2 {
  margin-bottom: 10px;
}

.success-content p, .error-content p {
  color: #666;
  margin-bottom: 30px;
}
</style>