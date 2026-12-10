<template>
  <div class="page-container">
    <div class="page-header"><h2>🧠 模型训练</h2><p>配置参数，训练 5 种机器学习模型并自动评估</p></div>
    <div class="train-layout">
      <div class="config-panel">
        <h3>训练参数配置</h3>
        <el-form label-position="top">
          <el-form-item label="SMOTE 过采样比例">
            <el-slider v-model="smoteRatio" :min="0.3" :max="1.0" :step="0.05" show-input />
            <div class="hint">少数类目标占比，建议 0.5</div>
          </el-form-item>
          <el-form-item label="调参方式">
            <el-radio-group v-model="useGrid">
              <el-radio :label="false">默认参数（快，推荐）</el-radio>
              <el-radio :label="true">GridSearchCV（慢，更准）</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-button type="primary" size="large" @click="doTrain" :loading="training" style="width:100%">
            {{ training ? '训练中，请耐心等待（SVM较慢）...' : '🚀 开始训练' }}
          </el-button>
          <div class="tip-box">
            💡 提示：5个模型中SVM训练最慢（约5-10分钟），其余约1-2分钟。请耐心等待不要关闭页面。
          </div>
        </el-form>
      </div>
      <div class="result-panel">
        <h3>训练结果</h3>
        <div v-if="!metrics" class="empty-state">
          <div class="empty-icon">📈</div>
          <p>配置参数后点击「开始训练」</p>
        </div>
        <div v-else>
          <el-table :data="tableData" stripe size="default">
            <el-table-column prop="model" label="模型" width="160" />
            <el-table-column prop="accuracy" label="准确率" />
            <el-table-column prop="precision" label="精确率" />
            <el-table-column prop="recall" label="召回率" />
            <el-table-column prop="f1" label="F1分数" />
            <el-table-column prop="auc" label="AUC" />
            <el-table-column prop="pr_auc" label="PR-AUC" />
            <el-table-column prop="ks" label="KS值" />
            <el-table-column label="操作" width="100">
              <template #default="scope">
                <el-button type="primary" link @click="$router.push(`/model/${scope.row.model}`)">详情</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="best-model">
            🏆 最佳模型：<span>{{ bestModel }}</span>，AUC = <span>{{ bestAuc }}</span>
          </div>
          <div class="dist-section">
            <h4>SMOTE 采样前后训练集类别分布对比</h4>
            <div ref="distChart" class="dist-chart"></div>
          </div>
          <div class="dist-section">
            <h4>五模型 ROC 曲线对比</h4>
            <div ref="rocCompareChart" class="dist-chart"></div>
          </div>
        </div>
      </div>
    </div>

    <div class="ablation-panel">
      <div class="ablation-head">
        <div>
          <h3>🔬 特征工程对照实验：原始特征 vs 派生特征</h3>
          <div class="ablation-hint">分两步训练：先点「① 训练 23 维原始特征（五个模型）」，再点「② 训练 33 维含派生特征（五个模型）」，每个模型两次结果并排对比。</div>
        </div>
      </div>

      <div class="ablation-boards">
        <div class="ablation-card">
          <div class="card-title">① 23 维原始特征训练</div>
          <div class="card-sub">未加入派生特征，仅使用数据集原始字段；五个模型分别训练</div>
          <div v-if="baseResult" class="card-metrics">
            <div class="m-item"><span>特征维度</span><b>{{ baseResult.n_features }} 维</b></div>
            <div class="m-item"><span>已训练模型</span><b>5 个</b></div>
          </div>
          <div v-else class="card-empty">{{ trainingMode === 'raw23' ? '训练中（含 SVM，请耐心等待…）' : '尚未训练，点击下方按钮开始' }}</div>
          <el-button class="board-btn" :loading="trainingMode === 'raw23'" @click="trainAblationStage('raw23')">训练 23 维原始特征</el-button>
        </div>
        <div class="ablation-card highlight">
          <div class="card-title">② 33 维含派生特征训练</div>
          <div class="card-sub">在 23 维原始特征上新增 10 个业务派生特征；五个模型分别训练</div>
          <div v-if="feResult" class="card-metrics">
            <div class="m-item"><span>特征维度</span><b>{{ feResult.n_features }} 维</b></div>
            <div class="m-item"><span>已训练模型</span><b>5 个</b></div>
          </div>
          <div v-else class="card-empty">{{ trainingMode === 'fe33' ? '训练中（含 SVM，请耐心等待…）' : '尚未训练，点击下方按钮开始' }}</div>
          <el-button class="board-btn" type="primary" :loading="trainingMode === 'fe33'" @click="trainAblationStage('fe33')">训练 33 维含派生特征</el-button>
        </div>
      </div>

      <div v-for="group in ablationGroups" :key="group.key" class="ablation-group">
        <div class="group-title">{{ group.zh }} <span class="group-key">{{ group.key }}</span></div>
        <el-table :data="group.rows" stripe size="default" class="ablation-table">
          <el-table-column prop="label" label="对照指标" width="220" />
          <el-table-column prop="base" label="23 维原始特征" />
          <el-table-column prop="fe" label="33 维含派生特征" />
          <el-table-column prop="delta" label="差值（派生 − 原始）" />
        </el-table>
      </div>

      <div v-if="spec" class="ablation-note">📌 {{ spec.config_note }}</div>

      <el-collapse v-if="spec" class="ablation-collapse">
        <el-collapse-item title="📋 实验过程、模型参数与派生特征说明" name="spec">
          <div class="spec-block">
            <h4>一、实验流程与数据划分</h4>
            <ol class="spec-steps">
              <li v-for="(s, i) in spec.pipeline_steps" :key="i">{{ s }}</li>
            </ol>
          </div>
          <div class="spec-block">
            <h4>二、各模型默认参数（与主训练一致）</h4>
            <el-table :data="spec.model_params" stripe size="small">
              <el-table-column prop="model" label="模型" width="170" />
              <el-table-column prop="zh" label="参数" width="180" />
              <el-table-column prop="key" label="参数名" width="200" />
              <el-table-column prop="value" label="取值" />
            </el-table>
          </div>
          <div class="spec-block">
            <h4>三、评估指标（中文名与含义）</h4>
            <el-table :data="spec.metric_labels" stripe size="small">
              <el-table-column prop="zh" label="指标" width="200" />
              <el-table-column prop="key" label="字段名" width="140" />
              <el-table-column prop="desc" label="含义" />
            </el-table>
          </div>
          <div class="spec-block">
            <h4>四、10 个派生特征的生成方式与计算过程</h4>
            <el-table :data="spec.derived_table" stripe size="small">
              <el-table-column prop="en" label="英文字段" width="140" />
              <el-table-column prop="zh" label="中文名" width="160" />
              <el-table-column prop="formula" label="计算公式" />
              <el-table-column prop="raw_count" label="原始特征数" width="100" />
              <el-table-column prop="meaning" label="业务含义" />
            </el-table>
          </div>
          <div class="spec-block">
            <h4>五、计算公式中用到的原始字段说明</h4>
            <el-table :data="spec.raw_fields" stripe size="small">
              <el-table-column prop="field" label="原始字段" width="220" />
              <el-table-column prop="zh" label="中文名" width="160" />
              <el-table-column prop="desc" label="含义" />
            </el-table>
          </div>
        </el-collapse-item>
      </el-collapse>
    </div>
  </div>
</template>
<script>
import { ref, computed, nextTick, onMounted } from 'vue'
import * as echarts from 'echarts'
import { trainModels, getFeatureAblation, trainAblation } from '../api'
import { ElMessage } from 'element-plus'
export default {
  setup() {
    const useGrid = ref(false), smoteRatio = ref(0.5), metrics = ref(null), training = ref(false)
    const distChart = ref(null)
    const rocCompareChart = ref(null)
    const tableData = computed(() => {
      if (!metrics.value) return []
      return Object.entries(metrics.value).map(([model, m]) => ({
        model, accuracy: (m.accuracy*100).toFixed(2)+'%', precision: (m.precision*100).toFixed(2)+'%',
        recall: (m.recall*100).toFixed(2)+'%', f1: (m.f1*100).toFixed(2)+'%', auc: m.auc.toFixed(4),
        pr_auc: (m.pr_auc ?? 0).toFixed(4),
        ks: (m.ks ?? 0).toFixed(4)
      }))
    })
    const bestModel = computed(() => Object.entries(metrics.value||{}).sort((a,b)=>b[1].auc-a[1].auc)[0]?.[0] || '-')
    const bestAuc = computed(() => (Object.values(metrics.value||[]).sort((a,b)=>b.auc-a.auc)[0]?.auc || 0).toFixed(4))

    // ===== 特征工程对照实验（分步手动训练：23 维原始 vs 33 维含派生） =====
    const spec = ref(null)
    const baseResult = ref(null)
    const feResult = ref(null)
    const trainingMode = ref(null)
    const fmt4 = v => (v == null ? '-' : Number(v).toFixed(4))
    const pct = v => (v == null ? '-' : (v * 100).toFixed(2) + '%')
    const pp = v => (v >= 0 ? '+' : '') + (v * 100).toFixed(2) + ' pp'
    const diff4 = v => (v >= 0 ? '+' : '') + Number(v).toFixed(4)

    const METRIC_ROWS = [
      { label: '准确率', key: 'accuracy', type: 'pct' },
      { label: '精确率', key: 'precision', type: 'pct' },
      { label: '召回率', key: 'recall', type: 'pct' },
      { label: 'F1 分数', key: 'f1', type: 'pct' },
      { label: 'AUC', key: 'auc', type: 'num' },
      { label: 'PR-AUC', key: 'pr_auc', type: 'num' },
      { label: 'KS 值', key: 'ks', type: 'num' }
    ]

    function metricRows(b, f) {
      return METRIC_ROWS.map(r => {
        const bv = b ? b[r.key] : null
        const fv = f ? f[r.key] : null
        const fmt = v => r.type === 'pct' ? pct(v) : fmt4(v)
        return {
          label: r.label,
          base: bv == null ? '--' : fmt(bv),
          fe: fv == null ? '--' : fmt(fv),
          delta: (bv == null || fv == null) ? '--' : (r.type === 'pct' ? pp(fv - bv) : diff4(fv - bv))
        }
      })
    }

    const ablationGroups = computed(() => {
      const labels = spec.value?.model_labels || []
      return labels.map(lb => {
        const b = baseResult.value?.metrics?.[lb.key]
        const f = feResult.value?.metrics?.[lb.key]
        return { key: lb.key, zh: lb.zh, rows: metricRows(b, f) }
      })
    })

    async function loadSpec() {
      try {
        const resp = await getFeatureAblation()
        spec.value = resp.data
      } catch (e) {
        ElMessage.error('实验说明加载失败：' + (e.response?.data?.error || e.message))
      }
    }

    async function trainAblationStage(mode) {
      trainingMode.value = mode
      try {
        const resp = await trainAblation({ feature_mode: mode })
        if (mode === 'raw23') baseResult.value = resp.data
        else feResult.value = resp.data
        ElMessage.success(mode === 'raw23' ? '23 维原始特征训练完成' : '33 维含派生特征训练完成')
      } catch (e) {
        ElMessage.error('训练失败：' + (e.response?.data?.error || e.message))
      } finally {
        trainingMode.value = null
      }
    }
    onMounted(() => loadSpec())
    function renderDistChart(dist) {
      if (!dist || !distChart.value) return
      const chart = echarts.init(distChart.value)
      chart.setOption({
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
        legend: { data: ['SMOTE 采样前', 'SMOTE 采样后'], textStyle: { color: '#cfd8e3' } },
        grid: { left: 60, right: 30, top: 40, bottom: 40 },
        xAxis: { type: 'category', data: ['正常客户', '违约客户'], axisLabel: { color: '#cfd8e3' } },
        yAxis: {
          type: 'value', name: '样本数', nameTextStyle: { color: '#8ab4f8' },
          axisLabel: { color: '#cfd8e3' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } }
        },
        series: [
          {
            name: 'SMOTE 采样前', type: 'bar', barWidth: 42,
            data: [dist.before.negative, dist.before.positive],
            itemStyle: { color: '#5b8ff9' },
            label: { show: true, position: 'top', color: '#cfd8e3' }
          },
          {
            name: 'SMOTE 采样后', type: 'bar', barWidth: 42,
            data: [dist.after.negative, dist.after.positive],
            itemStyle: { color: '#ff9d4d' },
            label: { show: true, position: 'top', color: '#cfd8e3' }
          }
        ]
      })
    }
    function renderRocCompare(rocCurves) {
      if (!rocCurves || !rocCompareChart.value) return
      const chart = echarts.init(rocCompareChart.value)
      const colors = ['#5b8ff9', '#5ad8a6', '#f6bd16', '#e86452', '#00d4ff']
      const series = []
      Object.entries(rocCurves).forEach(([name, roc], idx) => {
        const data = roc.fpr.map((f, i) => [f, roc.tpr[i]])
        series.push({
          name, type: 'line', data, smooth: true, symbol: 'none',
          lineStyle: { color: colors[idx % colors.length], width: 2.5 }
        })
      })
      series.push({
        name: '随机猜测', type: 'line', data: [[0, 0], [1, 1]], symbol: 'none',
        lineStyle: { color: '#8ab4f8', type: 'dashed', width: 1 }
      })
      chart.setOption({
        backgroundColor: 'transparent',
        tooltip: {
          trigger: 'axis',
          formatter: function(params) {
            const p = params[0]
            return p.seriesName + '<br>FPR: ' + p.value[0].toFixed(4) + '<br>TPR: ' + p.value[1].toFixed(4)
          }
        },
        legend: { data: Object.keys(rocCurves).concat(['随机猜测']), textStyle: { color: '#cfd8e3' } },
        grid: { left: 60, right: 40, top: 50, bottom: 60 },
        xAxis: {
          type: 'value', name: '假正率 (FPR)', nameLocation: 'middle', nameGap: 28, min: 0, max: 1,
          nameTextStyle: { color: '#8ab4f8' }, axisLine: { lineStyle: { color: '#8ab4f8' } },
          axisLabel: { color: '#8ab4f8' }, splitLine: { lineStyle: { color: 'rgba(138,180,248,0.1)' } }
        },
        yAxis: {
          type: 'value', name: '真正率 (TPR)', nameLocation: 'middle', nameGap: 45, min: 0, max: 1,
          nameTextStyle: { color: '#8ab4f8' }, axisLine: { lineStyle: { color: '#8ab4f8' } },
          axisLabel: { color: '#8ab4f8' }, splitLine: { lineStyle: { color: 'rgba(138,180,248,0.1)' } }
        },
        series
      })
    }
    async function doTrain() {
      training.value = true
      try {
        const resp = await trainModels({ use_gridsearch: useGrid.value, smote_ratio: smoteRatio.value })
        metrics.value = resp.data.metrics
        ElMessage.success('训练完成！')
        await nextTick()
        renderDistChart(resp.data.class_distribution)
        renderRocCompare(resp.data.roc_curves)
      } catch(e) { ElMessage.error('训练失败：' + (e.response?.data?.error || e.message)) }
      finally { training.value = false }
    }
    return {
      useGrid, smoteRatio, metrics, training, tableData, bestModel, bestAuc, doTrain, distChart, rocCompareChart,
      spec, baseResult, feResult, trainingMode, ablationGroups, trainAblationStage
    }
  }
}
</script>
<style scoped>
.page-container { padding: 30px; min-height: 100vh; background: linear-gradient(135deg, #0a1929 0%, #1a2a4a 100%); color: #fff; }
.page-header h2 { font-size: 28px; color: #00d4ff; margin: 0 0 8px 0; }
.page-header p { color: #8ab4f8; margin: 0 0 25px 0; }
.train-layout { display: grid; grid-template-columns: 400px 1fr; gap: 25px; }
.config-panel, .result-panel { background: rgba(0,20,40,0.6); border: 1px solid rgba(0,212,255,0.2); border-radius: 12px; padding: 25px; }
.config-panel h3, .result-panel h3 { color: #00d4ff; margin: 0 0 20px 0; }
.hint { font-size: 12px; color: #8ab4f8; margin-top: 5px; }
.tip-box { margin-top: 20px; padding: 12px; background: rgba(255,215,0,0.08); border: 1px solid rgba(255,215,0,0.2); border-radius: 8px; color: #ffd700; font-size: 13px; line-height: 1.6; }
.empty-state { text-align: center; padding: 60px 20px; color: #8ab4f8; }
.empty-icon { font-size: 64px; margin-bottom: 15px; }
.best-model { margin-top: 20px; padding: 15px; background: rgba(0,212,255,0.1); border-radius: 8px; text-align: center; font-size: 16px; }
.best-model span { color: #00d4ff; font-weight: bold; }
.dist-section { margin-top: 25px; }
.dist-section h4 { color: #00d4ff; margin: 0 0 10px 0; font-size: 16px; }
.dist-chart { width: 100%; height: 320px; }
:deep(.el-form-item__label) { color: #fff !important; }
:deep(.el-radio) { color: #fff !important; margin-right: 15px; }

.ablation-panel { margin-top: 25px; background: rgba(0,20,40,0.6); border: 1px solid rgba(0,212,255,0.2); border-radius: 12px; padding: 25px; }
.ablation-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.ablation-head h3 { color: #00d4ff; margin: 0; }
.ablation-hint { font-size: 13px; color: #8ab4f8; margin-top: 6px; }
.card-empty { min-height: 96px; display: flex; align-items: center; justify-content: center; color: #8ab4f8; font-size: 13px; }
.board-btn { width: 100%; margin-top: 16px; }
.ablation-boards { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
.ablation-card { background: rgba(255,255,255,0.04); border: 1px solid rgba(138,180,248,0.25); border-radius: 10px; padding: 20px; }
.ablation-card.highlight { border-color: rgba(0,212,255,0.55); background: rgba(0,212,255,0.06); }
.card-title { font-size: 17px; font-weight: bold; color: #fff; margin-bottom: 6px; }
.card-sub { font-size: 12px; color: #8ab4f8; margin-bottom: 16px; }
.card-metrics { display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px; }
.m-item { display: flex; flex-direction: column; gap: 4px; padding: 12px; background: rgba(0,20,40,0.5); border-radius: 8px; }
.m-item span { font-size: 12px; color: #8ab4f8; }
.m-item b { font-size: 20px; color: #00d4ff; }
.ablation-group { margin-bottom: 22px; }
.group-title { font-size: 15px; font-weight: bold; color: #fff; margin: 0 0 10px 0; }
.group-key { font-size: 12px; font-weight: normal; color: #8ab4f8; margin-left: 8px; }
.ablation-table { margin-bottom: 16px; }
.ablation-note { font-size: 12px; color: #ffd700; line-height: 1.7; background: rgba(255,215,0,0.06); border: 1px solid rgba(255,215,0,0.18); border-radius: 8px; padding: 12px; }
.ablation-collapse { margin-top: 16px; }
.spec-block { margin-bottom: 18px; }
.spec-block h4 { color: #00d4ff; margin: 0 0 10px 0; font-size: 15px; }
.spec-steps { margin: 0; padding-left: 20px; color: #cfd8e3; line-height: 1.9; font-size: 13px; }
.spec-steps li { margin-bottom: 6px; }
</style>
