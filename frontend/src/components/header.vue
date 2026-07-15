<template>
    <div class="header">
        <el-header>
            <div class="header-content">
                <h1>图一乐项目</h1>
                <el-menu mode="horizontal" :default-active="activeMenu" @select="handleSelect">
                    <el-menu-item index="/">首页</el-menu-item>
                    <el-menu-item index="/images">图片操作</el-menu-item>
                    <el-menu-item index="/idphoto">证件照制作</el-menu-item>
                    <el-menu-item index="/history">处理历史</el-menu-item>
                </el-menu>
                <div class="user-info">
                    <span>{{ user?.email }}</span>
                    <el-button type="danger" size="small" @click="handleLogout">退出</el-button>
                </div>
            </div>
        </el-header>
    </div>
</template>

<script>
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { computed } from 'vue'

export default {
    name: 'Header',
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
</style>
