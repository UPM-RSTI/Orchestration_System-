import { createRouter, createWebHistory } from 'vue-router';
import PipelinesList from './components/PipelinesList.vue'; // Crearemos este archivo ahora
import AddPipeline from './components/AddPipeline.vue';

const routes = [
  {
    path: '/',
    name: 'GlobalView',
    component: PipelinesList
  },
  {
    path: '/add',
    name: 'AddPipeline',
    component: AddPipeline
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;