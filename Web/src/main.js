import {createApp} from 'vue'
import App from './App.vue'
import router from './router.js'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import 'normalize.css'
import '@/assets/main.css'

const app = createApp(App)
app.config.globalProperties.$env = import.meta.env
app.use(router).use(ElementPlus).mount('#app')
