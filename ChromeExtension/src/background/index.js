console.log('background is running')

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  switch (message.type) {
    case 'getDocVersion':
      getDocVersion(message, sender, sendResponse)
      break
    case 'openOAuth':
      openOAuth(message, sender, sendResponse)
      break
    default:
      console.log('未知的消息类型 ->', message.type)
  }
  // 保持消息通道打开直到sendResponse被调用
  return true
})


function getDocVersion(message, sender, sendResponse) {
  // 执行脚本，前提是要添加host_permissions
  chrome.tabs.query({
    currentWindow: true,
    active: true,
  }, function(tabs) {
    if (tabs.length > 0) {
      chrome.scripting.executeScript({
        target: { tabId: tabs[0].id },
        func: () => {
          // 发送消息回 content script，这里可以访问页面的全局变量
          window.postMessage({ type: 'setDocVersion', message: window.RP_VERSION }, '*')
        },
        world: 'MAIN',
      }).catch(e => console.error('执行脚本失败 ->', e))
    }
  })
}

function openOAuth(message, sender, sendResponse) {
  console.log('openOAuth message ->', message.url)
  chrome.tabs.create({ url: message.url }).then(tab => {
    console.log(tab)
  }).catch(e => console.error(e))
  // // 这里通常不直接从新窗口返回数据，因为窗口是独立的
  // // 但你可以通过URL参数或存储等方式来传递数据
  sendResponse({ action: 'ack' }) // 发送响应回内容脚本
}
