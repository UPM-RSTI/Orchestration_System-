<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import modelsData from '../assets/models.json';

const route = useRoute();
const router = useRouter();

const simulationId = route.params.id as string;
const simulation = ref<any>(null);
const executionData = ref<any>(null);
const airflowTasks = ref<any[]>([]);
const isLoading = ref(false);

const BACKEND_URL = 'http://localhost:5667';
const modelsIndex = (modelsData as any[]).reduce((acc: Record<string, any>, model: any) => {
  acc[model.id] = model;
  return acc;
}, {});

const loadSimulation = () => {
  const savedSims = localStorage.getItem('simulations_db');
  if (!savedSims) return;

  try {
    const simulations = JSON.parse(savedSims);
    simulation.value = simulations.find((sim: any) => sim.simulation_id === simulationId) || null;
  } catch (error) {
    console.error('Error loading simulation from localStorage:', error);
  }
};

const loadExecutionData = async () => {
  if (!simulation.value?.execution_id) return;

  try {
    isLoading.value = true;
    const response = await fetch(`${BACKEND_URL}/executions/${simulation.value.execution_id}`);
    if (!response.ok) throw new Error(`Execution loading failed: ${response.status}`);
    executionData.value = await response.json();
  } catch (error) {
    console.error('Error loading execution results:', error);
  } finally {
    isLoading.value = false;
  }
};

const loadAirflowTasks = async () => {
  if (!simulation.value?.execution_id) return;

  try {
    const response = await fetch(`${BACKEND_URL}/executions/${simulation.value.execution_id}/tasks`);
    if (!response.ok) return;
    const data = await response.json();
    airflowTasks.value = Array.isArray(data.tasks) ? data.tasks : [];
  } catch (error) {
    console.error('Error loading Airflow tasks:', error);
    airflowTasks.value = [];
  }
};

const steps = computed(() => executionData.value?.steps || []);

const normalizedStatus = computed(() => {
  const status = executionData.value?.status || simulation.value?.status || 'Unknown';
  return String(status);
});

const pipelineName = computed(() =>
  simulation.value?.pipeline_id ||
  simulation.value?.pipeline_name ||
  executionData.value?.pipeline_name ||
  'No pipeline selected'
);

const successfulSteps = computed(() =>
  steps.value.filter((step: any) =>
    ['success', 'finished'].includes(String(step.status || step.state || '').toLowerCase())
  )
);

const failedSteps = computed(() =>
  steps.value.filter((step: any) =>
    ['failed', 'error'].includes(String(step.status || step.state || '').toLowerCase())
  )
);

const stepsWithResult = computed(() =>
  steps.value.filter((step: any) => {
    if (!step.result) return false;
    if (typeof step.result !== 'object') return true;
    return Object.keys(step.result).length > 0;
  })
);

const automatedSteps = computed(() =>
  steps.value.filter((step: any) => {
    const intervention = modelsIndex[step.modelId]?.execution?.intervention || '';
    return intervention.toLowerCase().includes('fully automated');
  })
);

const completionScore = computed(() => Number(executionData.value?.progress_pct || 0));
const reliabilityScore = computed(() => getPercent(successfulSteps.value.length, steps.value.length));
const automationScore = computed(() => getPercent(automatedSteps.value.length, steps.value.length));
const resultCoverageScore = computed(() => getPercent(stepsWithResult.value.length, steps.value.length));

const allResultText = computed(() => JSON.stringify(steps.value.map((step: any) => step.result || {})).toLowerCase());
const riskAwarenessScore = computed(() => {
  const keywords = ['risk', 'cvss', 'exposure', 'impact', 'acceptable_risk'];
  const matches = keywords.filter(keyword => allResultText.value.includes(keyword)).length;
  return Math.round((matches / keywords.length) * 100);
});

const recommendationStrengthScore = computed(() => {
  if (engageActivities.value.length === 0) return resultCoverageScore.value;
  return getPercent(recommendedActivities.value.length, engageActivities.value.length);
});

const radarMetrics = computed(() => [
  { label: 'Completion', value: completionScore.value },
  { label: 'Reliability', value: reliabilityScore.value },
  { label: 'Automation', value: automationScore.value },
  { label: 'Coverage', value: resultCoverageScore.value },
  { label: 'Risk', value: riskAwarenessScore.value },
  { label: 'Actionability', value: recommendationStrengthScore.value }
]);

const radarAxis = computed(() => radarMetrics.value.map((metric, index) => {
  const point = getRadarPoint(100, index, radarMetrics.value.length);
  const labelPoint = getRadarPoint(122, index, radarMetrics.value.length);
  return { ...metric, ...point, labelX: labelPoint.x, labelY: labelPoint.y };
}));

const radarPolygonPoints = computed(() =>
  radarMetrics.value
    .map((metric, index) => {
      const point = getRadarPoint(metric.value, index, radarMetrics.value.length);
      return `${point.x},${point.y}`;
    })
    .join(' ')
);

const taskStateCounts = computed(() => {
  const counts: Record<string, number> = {};
  const source = airflowTasks.value.length > 0 ? airflowTasks.value : steps.value;

  source.forEach((item: any) => {
    const state = String(item.state || item.status || 'unknown').toLowerCase();
    counts[state] = (counts[state] || 0) + 1;
  });

  return counts;
});

const taskStateSegments = computed(() => [
  { label: 'Success', value: taskStateCounts.value.success || 0, color: '#10B981' },
  { label: 'Running', value: taskStateCounts.value.running || 0, color: '#0EA5E9' },
  { label: 'Queued', value: (taskStateCounts.value.queued || 0) + (taskStateCounts.value.ready || 0), color: '#A855F7' },
  { label: 'Failed', value: (taskStateCounts.value.failed || 0) + (taskStateCounts.value.error || 0), color: '#EF4444' },
  { label: 'Other', value: taskStateCounts.value.unknown || 0, color: '#94A3B8' }
].filter(segment => segment.value > 0));

const donutStyle = computed(() => {
  const total = taskStateSegments.value.reduce((sum, segment) => sum + segment.value, 0);
  if (total === 0) return { background: '#E2E8F0' };

  let cursor = 0;
  const stops = taskStateSegments.value.map((segment) => {
    const start = cursor;
    cursor += (segment.value / total) * 100;
    return `${segment.color} ${start}% ${cursor}%`;
  });

  return { background: `conic-gradient(${stops.join(', ')})` };
});

const taskDurations = computed(() => airflowTasks.value
  .map((task: any) => {
    const duration = getTaskDuration(task);
    return {
      id: task.task_id || task.id || 'unknown-task',
      state: task.state || 'unknown',
      duration
    };
  })
  .filter((task: any) => task.duration > 0)
  .sort((a: any, b: any) => b.duration - a.duration)
);

const maxTaskDuration = computed(() =>
  taskDurations.value.reduce((max: number, task: any) => Math.max(max, task.duration), 0)
);

const totalRuntime = computed(() =>
  taskDurations.value.reduce((total: number, task: any) => total + task.duration, 0)
);

const slowestTask = computed(() => taskDurations.value[0] || null);

const translatorStep = computed(() => getStepByModel('m23'));
const mapperStep = computed(() => getStepByModel('m24'));
const translatorResult = computed(() => translatorStep.value?.result || null);
const mapperResult = computed(() => mapperStep.value?.result || null);

const normalizedAlerts = computed(() =>
  translatorResult.value?.output?.['Normalized alerts'] ||
  translatorResult.value?.output?.normalized_alerts ||
  []
);

const normalizedAlertsCount = computed(() =>
  translatorResult.value?.output?.['Number of normalized alerts'] ??
  normalizedAlerts.value.length ??
  0
);

const uniqueTtps = computed(() => {
  const values = new Set<string>();

  normalizedAlerts.value.forEach((alert: any) => {
    const ttps = alert.ttps || alert.ttp || alert.techniques || [];
    const list = Array.isArray(ttps) ? ttps : [ttps];
    list.filter(Boolean).forEach((ttp: any) => values.add(String(ttp)));
  });

  return Array.from(values);
});

const engageRecommendation = computed(() =>
  mapperResult.value?.output?.['MITRE Engage recommendation'] ||
  mapperResult.value?.output?.mitre_engage_recommendation ||
  null
);

const engageActivities = computed(() => collectActivities(engageRecommendation.value));

const recommendedActivities = computed(() =>
  engageActivities.value.filter((activity: any) => {
    const text = JSON.stringify(activity).toLowerCase();
    return text.includes('recommended') && !text.includes('not_recommended');
  })
);

const notRecommendedActivities = computed(() =>
  engageActivities.value.filter((activity: any) => JSON.stringify(activity).toLowerCase().includes('not_recommended'))
);

const topActivities = computed(() => engageActivities.value.slice(0, 5));

const prettyJson = (value: any) => {
  try {
    return JSON.stringify(value ?? {}, null, 2);
  } catch {
    return '{}';
  }
};

const formatDuration = (seconds: number) => {
  if (!seconds) return '0s';
  if (seconds < 60) return `${seconds.toFixed(1)}s`;
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.round(seconds % 60);
  return `${minutes}m ${remainingSeconds}s`;
};

function getPercent(value: number, total: number) {
  if (!total) return 0;
  return Math.round((value / total) * 100);
}

function getRadarPoint(value: number, index: number, total: number) {
  const center = 150;
  const radius = 95;
  const angle = (Math.PI * 2 * index) / total - Math.PI / 2;
  const scaledRadius = radius * Math.max(0, Math.min(100, value)) / 100;

  return {
    x: center + Math.cos(angle) * scaledRadius,
    y: center + Math.sin(angle) * scaledRadius
  };
}

function getTaskDuration(task: any) {
  if (typeof task.duration === 'number') return task.duration;
  if (typeof task.duration_seconds === 'number') return task.duration_seconds;

  const start = task.start_date || task.startDate || task.start_time;
  const end = task.end_date || task.endDate || task.end_time;

  if (!start || !end) return 0;

  const diff = new Date(end).getTime() - new Date(start).getTime();
  return diff > 0 ? diff / 1000 : 0;
}

function getStepByModel(modelId: string) {
  return steps.value.find((step: any) => step.modelId === modelId) || null;
}

function collectActivities(value: any): any[] {
  if (!value) return [];
  if (Array.isArray(value)) return value.flatMap(item => collectActivities(item));
  if (typeof value !== 'object') return [];

  const looksLikeActivity =
    value.activity_id ||
    value.activity_name ||
    value.name ||
    value.status ||
    value.recommendation;

  const children = Object.values(value).flatMap((child: any) => collectActivities(child));

  if (looksLikeActivity) {
    return [value, ...children];
  }

  return children;
}

onMounted(async () => {
  loadSimulation();
  await loadExecutionData();
  await loadAirflowTasks();
});
</script>

<template>
  <div class="results-view">
    <nav class="breadcrumbs">
      <span class="clickable" @click="router.push('/')">Simulation Environment</span> &gt;
      <span class="clickable" @click="router.push('/execution/simulations')">Simulations Overview</span> &gt;
      <span class="clickable" @click="router.push(`/execution/simulations/${simulationId}`)">
        {{ simulationId }}
      </span>
      &gt;
      <span class="active">Results</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="router.back()">&lt; Back</button>
      <button class="btn-primary" @click="router.push(`/execution/simulations/${simulationId}`)">
        Detailed View
      </button>
    </div>

    <div class="results-header">
      <div>
        <h2>Execution Results</h2>
        <p>{{ pipelineName }}</p>
      </div>

      <span class="status-badge" :class="normalizedStatus.toLowerCase()">
        {{ normalizedStatus }}
      </span>
    </div>

    <section class="insight-grid">
      <article class="results-panel radar-panel">
        <div class="panel-title">
          <h3>Analytical Profile</h3>
          <span>Radar score</span>
        </div>

        <div class="radar-layout">
          <svg class="radar-chart" viewBox="0 0 300 300" role="img" aria-label="Analytical radar profile">
            <polygon points="150,55 232.3,102.5 232.3,197.5 150,245 67.7,197.5 67.7,102.5" class="radar-grid outer" />
            <polygon points="150,93 199.4,121.5 199.4,178.5 150,207 100.6,178.5 100.6,121.5" class="radar-grid" />
            <polygon points="150,131 166.5,140.5 166.5,159.5 150,169 133.5,159.5 133.5,140.5" class="radar-grid" />

            <line
              v-for="axis in radarAxis"
              :key="axis.label"
              x1="150"
              y1="150"
              :x2="axis.x"
              :y2="axis.y"
              class="radar-axis"
            />

            <polygon :points="radarPolygonPoints" class="radar-area" />

            <circle
              v-for="axis in radarAxis"
              :key="axis.label + '-point'"
              :cx="getRadarPoint(axis.value, radarAxis.indexOf(axis), radarAxis.length).x"
              :cy="getRadarPoint(axis.value, radarAxis.indexOf(axis), radarAxis.length).y"
              r="4"
              class="radar-point"
            />
          </svg>

          <div class="radar-metrics">
            <div v-for="metric in radarMetrics" :key="metric.label" class="metric-row">
              <span>{{ metric.label }}</span>
              <strong>{{ metric.value }}%</strong>
            </div>
          </div>
        </div>
      </article>

      <article class="results-panel">
        <div class="panel-title">
          <h3>Airflow Task Mix</h3>
          <span>{{ airflowTasks.length || steps.length }} tasks</span>
        </div>

        <div class="donut-layout">
          <div class="donut-chart" :style="donutStyle">
            <div class="donut-hole">
              <strong>{{ reliabilityScore }}%</strong>
              <span>reliable</span>
            </div>
          </div>

          <div class="legend-list">
            <div v-for="segment in taskStateSegments" :key="segment.label" class="legend-row">
              <span class="legend-dot" :style="{ backgroundColor: segment.color }"></span>
              <span>{{ segment.label }}</span>
              <strong>{{ segment.value }}</strong>
            </div>
          </div>
        </div>
      </article>

      <article class="results-panel">
        <div class="panel-title">
          <h3>Runtime Analysis</h3>
          <span>Airflow timings</span>
        </div>

        <div v-if="taskDurations.length === 0" class="empty-state compact">
          No task timing data available from Airflow yet.
        </div>

        <div v-else class="runtime-list">
          <div class="runtime-summary">
            <div>
              <span>Total runtime</span>
              <strong>{{ formatDuration(totalRuntime) }}</strong>
            </div>
            <div>
              <span>Slowest task</span>
              <strong>{{ slowestTask?.id }}</strong>
            </div>
          </div>

          <div v-for="task in taskDurations.slice(0, 5)" :key="task.id" class="runtime-row">
            <div class="runtime-label">
              <span>{{ task.id }}</span>
              <strong>{{ formatDuration(task.duration) }}</strong>
            </div>
            <div class="runtime-track">
              <div
                class="runtime-bar"
                :style="{ width: `${Math.max(8, (task.duration / maxTaskDuration) * 100)}%` }"
              ></div>
            </div>
          </div>
        </div>
      </article>
    </section>

    <section v-if="mapperStep || translatorStep" class="results-panel engage-panel">
      <div class="panel-title">
        <h3>MITRE Engage Outcome</h3>
        <span>{{ normalizedAlertsCount }} normalized alerts</span>
      </div>

      <div class="engage-grid">
        <div class="engage-stat">
          <span>Unique TTPs</span>
          <strong>{{ uniqueTtps.length }}</strong>
        </div>

        <div class="engage-stat">
          <span>Recommended Activities</span>
          <strong>{{ recommendedActivities.length }}</strong>
        </div>

        <div class="engage-stat">
          <span>Not Recommended</span>
          <strong>{{ notRecommendedActivities.length }}</strong>
        </div>
      </div>

      <div v-if="topActivities.length > 0" class="activity-list">
        <article v-for="(activity, index) in topActivities" :key="index" class="activity-card">
          <span>Activity {{ index + 1 }}</span>
          <strong>{{ activity.activity_name || activity.name || activity.activity_id || 'Unnamed activity' }}</strong>
          <pre>{{ prettyJson(activity) }}</pre>
        </article>
      </div>

      <div v-else class="empty-state compact">
        No Engage activity recommendation found in the mapper output.
      </div>
    </section>

    <section class="summary-grid">
      <div class="summary-box">
        <span>Output Coverage</span>
        <strong>{{ resultCoverageScore }}%</strong>
      </div>

      <div class="summary-box">
        <span>Automated Steps</span>
        <strong>{{ automatedSteps.length }}/{{ steps.length }}</strong>
      </div>

      <div class="summary-box">
        <span>Risk Signals</span>
        <strong>{{ riskAwarenessScore }}%</strong>
      </div>

      <div class="summary-box">
        <span>Actionability</span>
        <strong>{{ recommendationStrengthScore }}%</strong>
      </div>
    </section>

    <section class="results-panel">
      <div class="panel-title">
        <h3>Result Payloads</h3>
        <span>{{ stepsWithResult.length }} populated steps</span>
      </div>

      <div v-if="isLoading" class="empty-state">
        Loading results...
      </div>

      <div v-else-if="steps.length === 0" class="empty-state">
        No execution results available yet.
      </div>

      <div v-else class="steps-list">
        <article v-for="step in steps" :key="step.id" class="step-result">
          <div class="step-header">
            <div>
              <strong>{{ modelsIndex[step.modelId]?.name || step.modelId }}</strong>
              <span>{{ step.id }}</span>
            </div>

            <span class="step-status" :class="String(step.status || step.state || '').toLowerCase()">
              {{ step.status || step.state || 'queued' }}
            </span>
          </div>

          <pre>{{ prettyJson(step.result) }}</pre>
        </article>
      </div>
    </section>
  </div>
</template>

<style scoped src="./ResultsView.css"></style>
