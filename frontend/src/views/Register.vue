<template>
  <div class="register-container">
    <el-card class="register-card">
      <h2>注册</h2>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" type="email" placeholder="请输入邮箱" />
        </el-form-item>

        <el-form-item label="验证码" prop="code">
          <el-input v-model="form.code" placeholder="请输入验证码">
            <template #append>
              <el-button 
                :disabled="!form.email || countdown > 0" 
                @click="sendVerificationCode"
                :loading="sendingCode"
              >
                {{ countdown > 0 ? `${countdown}s` : '发送验证码' }}
              </el-button>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleRegister" :loading="loading">注册</el-button>
          <el-button @click="$router.push('/login')">登录</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register, sendVerificationCode as sendVerificationCodeApi } from '@/api/auth'

export default {
  name: 'Register',
  setup() {
    const router = useRouter()
    const formRef = ref(null)
    const loading = ref(false)
    const sendingCode = ref(false)
    const countdown = ref(0)

    const form = ref({
      username: '',
      email: '',
      code: '',
      password: '',
      confirmPassword: ''
    })

    const validatePassword = (rule, value, callback) => {
      if (!value) {
        callback(new Error('请输入密码'))
        return
      }
      if (value.length < 8) {
        callback(new Error('密码至少需要8个字符'))
        return
      }
      if (!/[A-Z]/.test(value)) {
        callback(new Error('密码需要包含至少一个大写字母'))
        return
      }
      if (!/[a-z]/.test(value)) {
        callback(new Error('密码需要包含至少一个小写字母'))
        return
      }
      if (!/[0-9]/.test(value)) {
        callback(new Error('密码需要包含至少一个数字'))
        return
      }
      callback()
    }

    const validateConfirmPassword = (rule, value, callback) => {
      if (value !== form.value.password) {
        callback(new Error('两次输入的密码不一致'))
      } else {
        callback()
      }
    }

    const rules = {
      username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
      email: [
        { required: true, message: '请输入邮箱', trigger: 'blur' },
        { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
      ],
      code: [
        { required: true, message: '请输出验证码', trigger: 'blur' },
        { len: 6, message: '验证码必须为6位数字', trigger:'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { validator: validatePassword, trigger: 'blur' }
      ],
      confirmPassword: [
        { required: true, message: '请确认密码', trigger: 'blur' },
        { validator: validateConfirmPassword, trigger: 'blur' }
      ]
    }

    const sendVerificationCode = async () => {
      if (!form.value.email) {
        ElMessage.warning('请先输入邮箱')
        return
      }
      
      sendingCode.value = true
      try {
        await sendVerificationCodeApi(form.value.email)
        ElMessage.success('验证码已发送，请查收邮件')
        
        // 开始倒计时
        countdown.value = 60
        const timer = setInterval(() => {
          countdown.value--
          if (countdown.value <= 0) {
            clearInterval(timer)
          }
        }, 1000)
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '发送失败')
      } finally {
        sendingCode.value = false
      }
    }

    const handleRegister = async () => {
      await formRef.value.validate()
      loading.value = true
      try {
        await register({
          username: form.value.username,
          email: form.value.email,
          password: form.value.password,
          code: form.value.code
        })
        ElMessage.success('注册成功，请查收邮件验证邮箱')
        router.push('/login')
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '注册失败')
      } finally {
        loading.value = false
      }
    }

    return {
      form,
      rules,
      formRef,
      loading,
      sendingCode,
      countdown,
      sendVerificationCode,
      handleRegister
    }
  }
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.register-card {
  width: 400px;
  padding: 20px;
}

.register-card h2 {
  text-align: center;
  margin-bottom: 30px;
}
</style>