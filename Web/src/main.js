import './assets/main.css'

import {createApp} from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import 'normalize.css'

const app = createApp(App)
app.config.globalProperties.$env = import.meta.env
app.use(router).use(ElementPlus).mount('#app')
