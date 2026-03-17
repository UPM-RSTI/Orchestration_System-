import { createRouter, createWebHistory } from 'vue-router';

// Asegúrate de que las rutas apuntan a tu carpeta correcta (components o views)
import PipelinesList from './components/PipelinesList.vue'; 
import PipelineDesigner from './components/PipelineDesigner.vue';
import PipelineExecutor from './components/PipelineExecutor.vue';

const routes = [
  {
    path: '/',
    name: 'PipelinesList',
    component: PipelinesList 
  },
  {
    // Ruta para CREAR (vacío)
    path: '/detailed/pipelines/add',
    name: 'AddPipeline',
    component: PipelineDesigner 
  },
  {
    // Ruta para EDITAR (carga datos)
    path: '/detailed/pipelines/:id/edit',
    name: 'EditPipeline',
    component: PipelineDesigner 
  },
  {
    // Ruta para Executor (Vista general)
    path: '/execution/simulations',
    name: 'PipelineExecutor',
    component: PipelineExecutor 
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;