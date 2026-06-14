<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const route = useRoute();
const router = useRouter();

const simulationId = route.params.id as string;
const simulation = ref<any>(null);
const executionData = ref<any>(null);
const isLoading = ref(false);

const BACKEND_URL = 'http://localhost:5667';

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

const steps = computed(() => executionData.value?.steps || []);

const normalizedStatus = computed(() => {
  const status = executionData.value?.status || simulation.value?.status || 'Unknown';
  return String(status);
});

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

const prettyJson = (value: any) => {
  try {
    return JSON.stringify(value ?? {}, null, 2);
  } catch {
    return '{}';
  }
};

onMounted(async () => {
  loadSimulation();
  await loadExecutionData();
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
        <p>{{ simulation?.pipeline_id || simulation?.pipeline_name || 'No pipeline selected' }}</p>
      </div>

      <span class="status-badge" :class="normalizedStatus.toLowerCase()">
        {{ normalizedStatus }}
      </span>
    </div>

    <section class="summary-grid">
      <div class="summary-box">
        <span>Progress</span>
        <strong>{{ executionData?.progress_pct ?? 0 }}%</strong>
      </div>

      <div class="summary-box">
        <span>Total Steps</span>
        <strong>{{ steps.length }}</strong>
      </div>

      <div class="summary-box">
        <span>Successful Steps</span>
        <strong>{{ successfulSteps.length }}</strong>
      </div>

      <div class="summary-box">
        <span>Failed Steps</span>
        <strong>{{ failedSteps.length }}</strong>
      </div>
    </section>

    <section class="results-panel">
      <h3>Step Results</h3>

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
              <strong>{{ step.modelId }}</strong>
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
