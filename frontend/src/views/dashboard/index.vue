<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon icon-user">
              <el-icon :size="30"><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalUsers }}</div>
              <div class="stat-label">员工总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon icon-department">
              <el-icon :size="30"><OfficeBuilding /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalDepartments }}</div>
              <div class="stat-label">部门数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon icon-evaluation">
              <el-icon :size="30"><DocumentChecked /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.ongoingEvaluations }}</div>
              <div class="stat-label">进行中考评</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon icon-indicator">
              <el-icon :size="30"><Collection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalIndicators }}</div>
              <div class="stat-label">绩效指标</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>待办事项</span>
          </template>
          <el-timeline>
            <el-timeline-item
              v-for="(item, index) in todos"
              :key="index"
              :timestamp="item.time"
              placement="top"
            >
              <el-card>
                <h4>{{ item.title }}</h4>
                <p>{{ item.description }}</p>
                <el-tag :type="item.type">{{ item.status }}</el-tag>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>快速入口</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="8" v-for="(item, index) in quickLinks" :key="index">
              <div class="quick-link" @click="goToPage(item.path)">
                <el-icon :size="32" :color="item.color">{{ item.icon }}</el-icon>
                <span>{{ item.name }}</span>
              </div>
            </el-col>
          </el-row>
        </el-card>
        
        <el-card style="margin-top: 20px;">
          <template #header>
            <span>最近考评活动</span>
          </template>
          <el-table :data="recentEvaluations" stripe>
            <el-table-column prop="name" label="考评名称" />
            <el-table-column prop="period_type" label="周期" />
            <el-table-column prop="status" label="状态">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.status)">
                  {{ getStatusLabel(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getUsers, getDepartments } from '@/api/system'
import { getIndicators } from '@/api/indicator'
import { getEvaluations } from '@/api/evaluation'

const router = useRouter()

const stats = reactive({
  totalUsers: 0,
  totalDepartments: 0,
  ongoingEvaluations: 0,
  totalIndicators: 0
})

const todos = ref([
  {
    title: 'Q4绩效考评-自评阶段',
    description: '请在12月15日前完成自评',
    time: '2024-12-10',
    status: '进行中',
    type: 'primary'
  },
  {
    title: '张三绩效考评-待评分',
    description: '下属张三的绩效考评待您评分',
    time: '2024-12-15',
    status: '待处理',
    type: 'warning'
  }
])

const quickLinks = ref([
  { name: '我的考评', path: '/evaluation/my-evaluations', icon: 'EditPen', color: '#409EFF' },
  { name: '下属考评', path: '/evaluation/subordinates', icon: 'User', color: '#67C23A' },
  { name: '考评结果', path: '/result/list', icon: 'Document', color: '#E6A23C' },
  { name: '我的奖金', path: '/salary/my-salary', icon: 'Money', color: '#F56C6C' },
  { name: '指标库', path: '/indicator/list', icon: 'Collection', color: '#909399' },
  { name: 'KPI配置', path: '/kpi/rules', icon: 'DataAnalysis', color: '#00D4FF' }
])

const recentEvaluations = ref([])

const getStatusType = (status) => {
  const types = {
    draft: 'info',
    published: 'primary',
    self_evaluating: 'warning',
    manager_evaluating: 'danger',
    completed: 'success',
    cancelled: 'info'
  }
  return types[status] || 'info'
}

const getStatusLabel = (status) => {
  const labels = {
    draft: '草稿',
    published: '已发布',
    self_evaluating: '自评中',
    peer_evaluating: '互评中',
    manager_evaluating: '上级考评中',
    calibrating: '校准中',
    completed: '已完成',
    cancelled: '已取消'
  }
  return labels[status] || status
}

const goToPage = (path) => {
  router.push(path)
}

onMounted(async () => {
  try {
    const [usersRes, deptsRes, indicatorsRes, evaluationsRes] = await Promise.all([
      getUsers({ per_page: 1 }),
      getDepartments(),
      getIndicators({ per_page: 1 }),
      getEvaluations({ per_page: 5 })
    ])
    
    stats.totalUsers = usersRes.total || 0
    stats.totalDepartments = deptsRes.length || 0
    stats.totalIndicators = indicatorsRes.total || 0
    recentEvaluations.value = evaluationsRes.data || []
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
})
</script>

<style lang="scss" scoped>
.stat-card {
  .stat-content {
    display: flex;
    align-items: center;
    
    .stat-icon {
      width: 60px;
      height: 60px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      
      &.icon-user {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      }
      
      &.icon-department {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
      }
      
      &.icon-evaluation {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
      }
      
      &.icon-indicator {
        background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
      }
    }
    
    .stat-info {
      margin-left: 20px;
      
      .stat-value {
        font-size: 28px;
        font-weight: 600;
        color: #303133;
      }
      
      .stat-label {
        font-size: 14px;
        color: #909399;
        margin-top: 5px;
      }
    }
  }
}

.quick-link {
  text-align: center;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s;
  border-radius: 8px;
  
  &:hover {
    background: #f5f7fa;
    transform: translateY(-5px);
  }
  
  span {
    display: block;
    margin-top: 10px;
    color: #606266;
  }
}
</style>
