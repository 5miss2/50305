import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', noAuth: true }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '首页概览' }
      },
      {
        path: 'system',
        name: 'System',
        redirect: '/system/users',
        meta: { title: '系统管理' },
        children: [
          {
            path: 'users',
            name: 'Users',
            component: () => import('@/views/system/users/index.vue'),
            meta: { title: '用户管理' }
          },
          {
            path: 'departments',
            name: 'Departments',
            component: () => import('@/views/system/departments/index.vue'),
            meta: { title: '部门管理' }
          },
          {
            path: 'positions',
            name: 'Positions',
            component: () => import('@/views/system/positions/index.vue'),
            meta: { title: '岗位管理' }
          }
        ]
      },
      {
        path: 'indicator',
        name: 'Indicator',
        redirect: '/indicator/list',
        meta: { title: '绩效指标库' },
        children: [
          {
            path: 'list',
            name: 'IndicatorList',
            component: () => import('@/views/indicator/list/index.vue'),
            meta: { title: '指标库管理' }
          }
        ]
      },
      {
        path: 'kpi',
        name: 'KPI',
        redirect: '/kpi/rules',
        meta: { title: '岗位KPI配置' },
        children: [
          {
            path: 'rules',
            name: 'KpiRules',
            component: () => import('@/views/kpi/rules/index.vue'),
            meta: { title: 'KPI规则管理' }
          }
        ]
      },
      {
        path: 'evaluation',
        name: 'Evaluation',
        redirect: '/evaluation/templates',
        meta: { title: '绩效考评' },
        children: [
          {
            path: 'templates',
            name: 'EvaluationTemplates',
            component: () => import('@/views/evaluation/templates/index.vue'),
            meta: { title: '考评模板' }
          },
          {
            path: 'list',
            name: 'EvaluationList',
            component: () => import('@/views/evaluation/list/index.vue'),
            meta: { title: '考评活动' }
          },
          {
            path: 'my-evaluations',
            name: 'MyEvaluations',
            component: () => import('@/views/evaluation/my-evaluations/index.vue'),
            meta: { title: '我的考评' }
          },
          {
            path: 'subordinates',
            name: 'SubordinatesEvaluations',
            component: () => import('@/views/evaluation/subordinates/index.vue'),
            meta: { title: '下属考评' }
          }
        ]
      },
      {
        path: 'result',
        name: 'Result',
        redirect: '/result/levels',
        meta: { title: '结果管理' },
        children: [
          {
            path: 'levels',
            name: 'PerformanceLevels',
            component: () => import('@/views/result/levels/index.vue'),
            meta: { title: '绩效等级' }
          },
          {
            path: 'distribution',
            name: 'LevelDistribution',
            component: () => import('@/views/result/distribution/index.vue'),
            meta: { title: '等级分布' }
          },
          {
            path: 'list',
            name: 'ResultList',
            component: () => import('@/views/result/list/index.vue'),
            meta: { title: '考评结果' }
          }
        ]
      },
      {
        path: 'salary',
        name: 'Salary',
        redirect: '/salary/rules',
        meta: { title: '薪资奖金' },
        children: [
          {
            path: 'rules',
            name: 'SalaryRules',
            component: () => import('@/views/salary/rules/index.vue'),
            meta: { title: '奖金规则' }
          },
          {
            path: 'calculations',
            name: 'SalaryCalculations',
            component: () => import('@/views/salary/calculations/index.vue'),
            meta: { title: '奖金计算' }
          },
          {
            path: 'my-salary',
            name: 'MySalary',
            component: () => import('@/views/salary/my-salary/index.vue'),
            meta: { title: '我的奖金' }
          }
        ]
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  document.title = to.meta.title ? `${to.meta.title} - 绩效考核系统` : '绩效考核系统'
  
  if (to.meta.noAuth) {
    next()
  } else if (!userStore.token) {
    next('/login')
  } else {
    next()
  }
})

export default router
