import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import './style.css'
import App from './App.vue'
import { vPredictivePreload } from './directives/vPredictivePreload'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.directive('predictive-preload', vPredictivePreload)

app.mount('#app')

