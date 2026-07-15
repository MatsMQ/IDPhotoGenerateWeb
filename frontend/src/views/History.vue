<template>
  <div class="history-container">
    <Header/>
    <el-container>
      <el-main>
        <div class="history-section">
          <div class="section-header">
            <h3>处理历史</h3>
            <el-button type="primary" @click="fetchHistory" :loading="loading">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          <el-table :data="history" style="width: 100%" v-loading="loading">
            <el-table-column prop="id" label="ID" width="100" />
            <el-table-column prop="image_name" label="图片名称" width="120" />
            <el-table-column prop="image_id" label="图片ID" width="120" />
            <el-table-column prop="process_type" label="处理类型" width="170" />
            <el-table-column prop="success" label="状态" width="300">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.success)">{{ row.success ? 'success' : 'failed' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" />
            <!-- <el-table-column prop="completed_at" label="完成时间" /> -->
          </el-table>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { getUserHistory } from '@/api/history'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import Header from '@/components/header.vue'

export default {
  name: 'History',
  components: { Refresh, Header },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const authStore = useAuthStore()

    const user = computed(() => authStore.user)
    const activeMenu = computed(() => route.path)
    const history = ref([])
    const loading = ref(false)
    let refreshInterval = null

    const getStatusType = (status) => {
      const typeMap = {
        // 'pending': 'warning',
        // 'processing': 'primary',
        'true': 'success',
        'failed': 'danger'
      }
      return typeMap[status] || 'info'
    }

    const fetchHistory = async () => {
      if (!user.value?.id) return
      
      loading.value = true
      try {
        const response = await getUserHistory(user.value.id)
        history.value = response.histories || []
        // console.log(history.value)
      } catch (error) {
        console.error('获取历史记录失败:', error)
        ElMessage.error('获取历史记录失败')
      } finally {
        loading.value = false
      }
    }

    const handleSelect = (index) => {
      router.push(index)
    }

    const handleLogout = () => {
      authStore.clearAuth()
      router.push('/login')
    }

    onMounted(() => {
      fetchHistory()
      // 每 5 秒自动刷新一次
      refreshInterval = setInterval(fetchHistory, 5000)
    })

    onUnmounted(() => {
      if (refreshInterval) {
        clearInterval(refreshInterval)
      }
    })

    return {
      user,
      activeMenu,
      history,
      loading,
      getStatusType,
      fetchHistory,
      handleSelect,
      handleLogout
    }
  }
}
</script>

<style scoped>
.history-container {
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

.history-section .section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.history-section h3 {
  margin: 0;
}
</style>