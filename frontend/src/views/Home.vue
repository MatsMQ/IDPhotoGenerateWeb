<template>
  <div class="home-container">
    <Header/>
    <el-container>
      <el-main>
        <div class="welcome">
          <h2>欢迎使用图一乐项目</h2>
          <p>这是一个图像处理应用，支持图片上传、处理和历史记录查看</p>
          <div class="welcome-buttons">
            <el-button type="primary" size="large" @click="$router.push('/images')">图片处理</el-button>
            <el-button type="success" size="large" @click="$router.push('/idphoto')">证件照制作</el-button>
          </div>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Header from '@/components/header.vue'

export default {
  name: 'Home',
  components: {
    Header
  },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const authStore = useAuthStore()

    const user = computed(() => authStore.user)
    const activeMenu = computed(() => route.path)

    const handleSelect = (index) => {
      router.push(index)
    }

    const handleLogout = () => {
      authStore.clearAuth()
      router.push('/login')
    }

    return {
      user,
      activeMenu,
      handleSelect,
      handleLogout
    }
  }
}
</script>

<style scoped>
.home-container {
  min-height: 100vh;
}

.el-main {
  display: flex;
  justify-content: center;
  align-items: center;
}

.welcome {
  text-align: center;
}

.welcome h2 {
  margin-bottom: 20px;
}

.welcome p {
  margin-bottom: 30px;
  color: #666;
}

.welcome-buttons {
  display: flex;
  gap: 20px;
  justify-content: center;
}
</style>