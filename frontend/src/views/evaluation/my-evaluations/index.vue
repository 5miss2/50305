<template>
  <div class="my-evaluations-page">
    <div class="page-header">
      <span class="page-title">我的考评</span>
    </div>
    
    <el-card class="search-form">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="考评名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <el-card class="table-container">
      <el-table :data="tableData" stripe v-loading="loading">
        <el-table-column prop="evaluation_name" label="考评名称" min-width="200" />
        <el-table-column prop="self_evaluation_score" label="自评分" width="120">
          <template #default="scope">
            <span v-if="scope.row.self_evaluation_score !== null">
              {{ scope.row.self_evaluation_score }}
            </span>
            <span v-else class="text-muted">未自评</span>
          </template>
        </el-table-column>
        <el-table-column prop="manager_evaluation_score" label="上级评分" width="120">
          <template #default="scope">
            <span v-if="scope.row.manager_evaluation_score !== null">
              {{ scope.row.manager_evaluation_score }}
            </span>
            <span v-else class="text-muted">未评分</span>
          </template>
        </el-table-column>
        <el-table-column prop="final_score" label="最终得分" width="120">
          <template #default="scope">
            <span v-if="scope.row.final_score !== null" class="final-score">
              {{ scope.row.final_score }}
            </span>
            <span v-else class="text-muted">待确认</span>
          </template>
        </el-table-column>
        <el-table-column prop="final_level" label="绩效等级" width="100">
          <template #default="scope">
            <el-tag
              v-if="scope.row.final_level"
              :class="`level-${scope.row.final_level}`"
            >
              {{ scope.row.final_level }}
            </el-tag>
            <span v-else class="text-muted">待评定</span>
          </template>
        </el-table-column>
        <el-table-column prop="salary_bonus_amount" label="奖金金额" width="120">
          <template #default="scope">
            <span v-if="scope.row.salary_bonus_amount !== null">
              ¥{{ scope.row.salary_bonus_amount }}
            </span>
            <span v-else class="text-muted">待核算</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="scope">
            <el-button
              type="primary"
              link
              @click="handleView(scope.row)"
            >
              查看
            </el-button>
            <el-button
              type="warning"
              link
              v-if="canSelfEvaluate(scope.row)"
              @click="handleEvaluate(scope.row)"
            >
              自评
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.per_page"
          :page-sizes="[10, 20, 50]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>
    
    <el-dialog
      v-model="evaluateDialogVisible"
      title="绩效自评"
      width="900px"
      :close-on-click-modal="false"
    >
      <el-descriptions :column="2" border style="margin-bottom: 20px;">
        <el-descriptions-item label="考评名称">{{ currentEvaluation?.evaluation_name }}</el-descriptions-item>
        <el-descriptions-item label="员工姓名">{{ currentEvaluation?.employee_name }}</el-descriptions-item>
        <el-descriptions-item label="工号">{{ currentEvaluation?.employee_no }}</el-descriptions-item>
        <el-descriptions-item label="部门">{{ currentEvaluation?.department_name }}</el-descriptions-item>
      </el-descriptions>
      
      <el-divider content-position="left">考评指标评分</el-divider>
      
      <el-table :data="evaluationItems" stripe>
        <el-table-column prop="name" label="指标名称" min-width="200" />
        <el-table-column prop="weight" label="权重" width="80">
          <template #default="scope">
            {{ scope.row.weight }}
          </template>
        </el-table-column>
        <el-table-column prop="evaluation_method" label="评分说明" min-width="200">
          <template #default="scope">
            <span v-if="scope.row.evaluation_method">
              {{ scope.row.evaluation_method }}
            </span>
            <span v-else class="text-muted">按完成情况评分</span>
          </template>
        </el-table-column>
        <el-table-column label="自评分" width="120">
          <template #default="scope">
            <el-input-number
              v-model="scope.row.score"
              :min="scope.row.score_range_min || 0"
              :max="scope.row.score_range_max || 100"
              :precision="1"
              style="width: 100%"
            />
          </template>
        </el-table-column>
      </el-table>
      
      <el-divider content-position="left">自评说明</el-divider>
      
      <el-form-item label="自评备注">
        <el-input
          v-model="selfEvaluationRemark"
          type="textarea"
          :rows="4"
          placeholder="请输入自评说明..."
        />
      </el-form-item>
      
      <template #footer>
        <el-button @click="evaluateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitEvaluation" :loading="submitLoading">
          提交自评
        </el-button>
      </template>
    </el-dialog>
    
    <el-dialog
      v-model="viewDialogVisible"
      title="考评详情"
      width="800px"
    >
      <el-descriptions :column="2" border>
        <el-descriptions-item label="考评名称">{{ currentResult?.evaluation_name }}</el-descriptions-item>
        <el-descriptions-item label="员工姓名">{{ currentResult?.employee_name }}</el-descriptions-item>
        <el-descriptions-item label="工号">{{ currentResult?.employee_no }}</el-descriptions-item>
        <el-descriptions-item label="部门">{{ currentResult?.department_name }}</el-descriptions-item>
        <el-descriptions-item label="自评分">
          <span v-if="currentResult?.self_evaluation_score !== null">
            {{ currentResult.self_evaluation_score }}
          </span>
          <span v-else class="text-muted">未自评</span>
        </el-descriptions-item>
        <el-descriptions-item label="上级评分">
          <span v-if="currentResult?.manager_evaluation_score !== null">
            {{ currentResult.manager_evaluation_score }}
          </span>
          <span v-else class="text-muted">未评分</span>
        </el-descriptions-item>
        <el-descriptions-item label="最终得分">
          <span v-if="currentResult?.final_score !== null" class="final-score">
            {{ currentResult.final_score }}
          </span>
          <span v-else class="text-muted">待确认</span>
        </el-descriptions-item>
        <el-descriptions-item label="绩效等级">
          <el-tag
            v-if="currentResult?.final_level"
            :class="`level-${currentResult.final_level}`"
          >
            {{ currentResult.final_level }}
          </el-tag>
          <span v-else class="text-muted">待评定</span>
        </el-descriptions-item>
        <el-descriptions-item label="奖金金额">
          <span v-if="currentResult?.salary_bonus_amount !== null">
            ¥{{ currentResult.salary_bonus_amount }}
          </span>
          <span v-else class="text-muted">待核算</span>
        </el-descriptions-item>
        <el-descriptions-item label="是否提交">
          <el-tag :type="currentResult?.is_submitted ? 'success' : 'info'">
            {{ currentResult?.is_submitted ? '已提交' : '未提交' }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
      
      <el-divider v-if="currentResult?.self_evaluation_remark" content-position="left">自评备注</el-divider>
      <p v-if="currentResult?.self_evaluation_remark" class="remark-text">
        {{ currentResult.self_evaluation_remark }}
      </p>
      
      <el-divider v-if="currentResult?.manager_evaluation_remark" content-position="left">上级评语</el-divider>
      <p v-if="currentResult?.manager_evaluation_remark" class="remark-text">
        {{ currentResult.manager_evaluation_remark }}
      </p>
      
      <el-divider v-if="currentResult?.calibration_remark" content-position="left">校准说明</el-divider>
      <p v-if="currentResult?.calibration_remark" class="remark-text">
        {{ currentResult.calibration_remark }}
      </p>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getMyEvaluations, getMyEvaluationDetail, submitSelfEvaluation } from '@/api/evaluation'
import { getEvaluation } from '@/api/evaluation'

const loading = ref(false)
const submitLoading = ref(false)
const evaluateDialogVisible = ref(false)
const viewDialogVisible = ref(false)
const tableData = ref([])
const currentEvaluation = ref(null)
const currentResult = ref(null)
const evaluationItems = ref([])
const selfEvaluationRemark = ref('')

const searchForm = reactive({
  keyword: ''
})

const pagination = reactive({
  page: 1,
  per_page: 20,
  total: 0
})

const canSelfEvaluate = (row) => {
  return !row.is_submitted && row.self_evaluation_score === null
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      ...searchForm,
      page: pagination.page,
      per_page: pagination.per_page
    }
    if (!params.keyword) delete params.keyword
    
    const res = await getMyEvaluations(params)
    tableData.value = res.data || []
    pagination.total = res.total || 0
  } catch (error) {
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.keyword = ''
  pagination.page = 1
  fetchData()
}

const handleView = async (row) => {
  try {
    const res = await getMyEvaluationDetail(row.id)
    currentResult.value = res
    viewDialogVisible.value = true
  } catch (error) {}
}

const handleEvaluate = async (row) => {
  try {
    currentEvaluation.value = row
    selfEvaluationRemark.value = ''
    
    const evalRes = await getEvaluation(row.evaluation_id)
    if (evalRes.template_items) {
      evaluationItems.value = evalRes.template_items.map(item => ({
        ...item,
        score: null
      }))
    } else {
      evaluationItems.value = [
        { name: '工作业绩', weight: 1.0, score_range_min: 0, score_range_max: 100, score: null, evaluation_method: '综合评价工作完成情况' }
      ]
    }
    
    evaluateDialogVisible.value = true
  } catch (error) {}
}

const handleSubmitEvaluation = async () => {
  const emptyScores = evaluationItems.value.filter(item => item.score === null)
  if (emptyScores.length > 0) {
    ElMessage.warning('请完成所有指标的评分')
    return
  }
  
  submitLoading.value = true
  try {
    const itemScores = evaluationItems.value.map(item => ({
      id: item.id,
      name: item.name,
      score: item.score,
      weight: item.weight
    }))
    
    await submitSelfEvaluation(currentEvaluation.value.id, {
      item_scores: itemScores,
      remark: selfEvaluationRemark.value
    })
    
    ElMessage.success('自评提交成功')
    evaluateDialogVisible.value = false
    fetchData()
  } catch (error) {
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.text-muted {
  color: #909399;
  font-style: italic;
}

.final-score {
  font-weight: bold;
  color: #409EFF;
  font-size: 16px;
}

.remark-text {
  white-space: pre-wrap;
  line-height: 1.8;
  color: #606266;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}
</style>
