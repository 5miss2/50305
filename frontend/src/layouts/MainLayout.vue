<template>
  <el-container class="main-container">
    <el-aside width="220px" class="aside">
      <div class="logo">
        <el-icon :size="28" class="logo-icon"><TrendCharts /></el-icon>
        <span class="logo-text">绩效考评系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
        :collapse="isCollapse"
        router
        class="sidebar-menu"
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <template #title>首页概览</template>
        </el-menu-item>
        
        <el-sub-menu index="/system">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统管理</span>
          </template>
          <el-menu-item index="/system/users">用户管理</el-menu-item>
          <el-menu-item index="/system/departments">部门管理</el-menu-item>
          <el-menu-item index="/system/positions">岗位管理</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="/indicator">
          <template #title>
            <el-icon><Collection /></el-icon>
            <span>绩效指标库</span>
          </template>
          <el-menu-item index="/indicator/list">指标库管理</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="/kpi">
          <template #title>
            <el-icon><DataAnalysis /></el-icon>
            <span>岗位KPI配置</span>
          </template>
          <el-menu-item index="/kpi/rules">KPI规则管理</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="/evaluation">
          <template #title>
            <el-icon><EditPen /></el-icon>
            <span>绩效考评</span>
          </template>
          <el-menu-item index="/evaluation/templates">考评模板</el-menu-item>
          <el-menu-item index="/evaluation/list">考评活动</el-menu-item>
          <el-menu-item index="/evaluation/my-evaluations">我的考评</el-menu-item>
          <el-menu-item index="/evaluation/subordinates">下属考评</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="/result">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>结果管理</span>
          </template>
          <el-menu-item index="/result/levels">绩效等级</el-menu-item>
          <el-menu-item index="/result/distribution">等级分布</el-menu-item>
          <el-menu-item index="/result/list">考评结果</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="/salary">
          <template #title>
            <el-icon><Money /></el-icon>
            <span>薪资奖金</span>
          </template>
          <el-menu-item index="/salary/rules">奖金规则</el-menu-item>
          <el-menu-item index="/salary/calculations">奖金计算</el-menu-item>
          <el-menu-item index="/salary/my-salary">我的奖金</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-icon :size="20" class="collapse-btn" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><UserFilled /></el-icon>
              <span>{{ userStore.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="password">修改密码</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main>
        <router-view />
      </el-main>
    </el-container>
    
    <el-dialog v-model="passwordDialogVisible" title="修改密码" width="400px">
      <el-form :model="passwordForm" label-width="80px">
        <el-form-item label="旧密码">
          <el-input v-model="passwordForm.old_password" type="password" show-password />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="passwordForm.new_password" type="password" show-password />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="passwordForm.confirm_password" type="password" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="passwordDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleChangePassword">确认</el-button>
      </template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox, ElMessage } from 'element-plus'
import { changePassword } from '@/api/auth'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isCollapse = ref(false)
const passwordDialogVisible = ref(false)
const passwordForm = ref({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const activeMenu = computed(() => route.path)

onMounted(() => {
  if (userStore.token && !userStore.userInfo) {
    userStore.fetchUserInfo()
  }
})

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      break
    case 'password':
      passwordDialogVisible.value = true
      passwordForm.value = {
        old_password: '',
        new_password: '',
        confirm_password: ''
      }
      break
    case 'logout':
      ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        userStore.logout()
        router.push('/login')
      }).catch(() => {})
      break
  }
}

const handleChangePassword = async () => {
  if (!passwordForm.value.old_password) {
    ElMessage.warning('请输入旧密码')
    return
  }
  if (!passwordForm.value.new_password) {
    ElMessage.warning('请输入新密码')
    return
  }
  if (passwordForm.value.new_password !== passwordForm.value.confirm_password) {
    ElMessage.warning('两次输入的新密码不一致')
    return
  }
  if (passwordForm.value.new_password.length < 6) {
    ElMessage.warning('新密码长度不能少于6位')
    return
  }
  
  try {
    await changePassword(passwordForm.value)
    ElMessage.success('密码修改成功')
    passwordDialogVisible.value = false
  } catch (error) {}
}
</script>

<style lang="scss" scoped>
.main-container {
  height: 100vh;
}

.aside {
  background-color: #304156;
  transition: width 0.3s;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid #3a4a5b;
  
  .logo-icon {
    color: #409EFF;
  }
  
  .logo-text {
    color: #fff;
    font-size: 18px;
    font-weight: 600;
    margin-left: 10px;
    white-space: nowrap;
  }
}

.sidebar-menu {
  border-right: none;
}

.header {
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  
  .collapse-btn {
    cursor: pointer;
    transition: color 0.3s;
    
    &:hover {
      color: #409EFF;
    }
  }
  
  .user-info {
    display: flex;
    align-items: center;
    cursor: pointer;
    
    span {
      margin-left: 5px;
    }
  }
}
</style>
