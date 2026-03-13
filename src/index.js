import { createRouter, createWebHistory } from 'vue-router';

// Asegúrate de que las rutas apuntan a tu carpeta correcta (components o views)
import PipelinesList from './components/PipelinesList.vue'; 
import PipelineDesigner from './components/PipelineDesigner.vue'; // <-- Tu archivo unificado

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
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;