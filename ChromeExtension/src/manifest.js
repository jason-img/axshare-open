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
  options_page: 'options.html',
  devtools_page: 'devtools.html',
  background: {
    service_worker: 'src/background/index.js',
    type: 'module',
  },
  content_scripts: [
    {
      all_frames: false,
      matches: ['<all_urls>'],
      js: ['src/contentScript/index.js'],
      run_at: 'document_start',
    },
  ],
  side_panel: {
    default_path: 'side-panel.html',
  },
  web_accessible_resources: [
    {
      resources: ['img/icon-16.png', 'img/icon-32.png', 'img/icon-48.png', 'img/icon-128.png'],
      matches: [],
    },
  ],
  permissions: [
    'sidePanel',
    'storage',
    'notifications',
    'scripting',
    'debugger',
    'activeTab',
    'tabs',
  ],
  chrome_url_overrides: {
    newtab: 'newtab.html',
  },
  host_permissions: ['*://*:*/start.html*', 'https://*.axshare.com/'],
})
