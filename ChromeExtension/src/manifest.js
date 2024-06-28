import { defineManifest } from '@crxjs/vite-plugin'
import packageData from '../package.json' assert { type: 'json' }

const isDev = process.env.NODE_ENV === 'development'

export default defineManifest({
  name: `${packageData.displayName || packageData.name}${isDev ? ` ➡️ Dev` : ''}`,
  description: packageData.description,
  version: packageData.version,
  manifest_version: 3,
  icons: {
    16: 'img/icon-16.png',
    32: 'img/icon-32.png',
    48: 'img/icon-48.png',
    128: 'img/icon-128.png',
  },
  action: {
    default_popup: 'popup.html',
    default_icon: 'img/icon-48.png',
  },
  background: {
    service_worker: 'src/background/index.js',
    type: 'module',
  },
  content_scripts: [
    {
      all_frames: false,
      matches: [
        "*://*/start.html*",
        "*://*.axshare.com/",
        "file:///*/start.html"
      ],
      js: ['src/contentScript/index.js'],
      run_at: 'document_end',
    },
  ],
  web_accessible_resources: [
    {
      resources: ['img/icon-16.png', 'img/icon-32.png', 'img/icon-48.png', 'img/icon-128.png'],
      matches: [],
    } // 构建后，需检查新增的matches 是否正确，可以简单的设置为<all_urls>（此处matches 地址路径不能为二级目录）
  ],
  permissions: [
    'notifications',
    'storage',
    'scripting',
    'debugger',
    'activeTab',
    'tabs'
  ],
  host_permissions: [
    "*://*/start.html*",
    "*://*.axshare.com/",
    "file:///*/start.html"
  ]
})
