import { createRouter, createWebHistory } from 'vue-router';
import PipelinesList from './components/PipelinesList.vue'; 
import AddPipeline from './components/AddPipeline.vue';

const routes = [
  {
    path: '/',
    name: 'PipelinesList',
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