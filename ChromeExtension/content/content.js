// 绑定这个事件需要在 manifest 中设定 "run_at": "document_start"
document.addEventListener('DOMContentLoaded', injectIcon, false);

function injectIcon() {
    injectElement()

    let li = document.createElement("li")
    li.id = "pmtoolkit-icon-li"
    li.innerHTML = `<a><span id="pmtoolkit-icon-span">
    <svg viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg" width="16" height="16">
        <path d="M108.544 108.544h808.96v808.96H108.544z" fill="#FFEA00"></path><path d="M516.096 438.272c0-81.92-59.392-108.544-137.216-108.544h-122.88v376.832h59.392V552.96h61.44l86.016 151.552h67.584l-92.16-159.744c47.104-14.336 77.824-49.152 77.824-106.496z m-143.36 67.584h-57.344v-129.024h57.344c55.296 0 83.968 16.384 83.968 61.44s-28.672 67.584-83.968 67.584zM942.08 0H81.92C36.864 0 0 36.864 0 81.92v860.16c0 45.056 36.864 81.92 81.92 81.92h860.16c45.056 0 81.92-36.864 81.92-81.92V81.92c0-45.056-36.864-81.92-81.92-81.92z m20.48 921.6c0 22.528-18.432 40.96-40.96 40.96H102.4c-22.528 0-40.96-18.432-40.96-40.96V102.4c0-22.528 18.432-40.96 40.96-40.96h819.2c22.528 0 40.96 18.432 40.96 40.96v819.2zM706.56 329.728h-114.688v376.832h59.392v-143.36h57.344c81.92 0 141.312-38.912 141.312-120.832 0-83.968-59.392-112.64-143.36-112.64z m-4.096 186.368h-51.2v-139.264h49.152c59.392 0 92.16 16.384 92.16 65.536-2.048 49.152-30.72 73.728-90.112 73.728z" fill=""></path>
    </svg>
</span></a>`

    let ul = document.getElementById("inspectControlFrameHeader")
    ul.appendChild(li)

    let span = document.getElementById('pmtoolkit-icon-span')
    span.addEventListener('mouseenter', onIconMouseEnter)
    span.addEventListener('mouseleave', onIconMouseLeave)
    span.addEventListener('click', onIconClicked)
}

function injectElement() {
    // element js
    // let jsPath = chrome.runtime.getURL('element/index.js')
    // let scriptElement = document.createElement('script')
    // scriptElement.type = 'text/javascript'
    // scriptElement.src = jsPath
    // document.head.appendChild(scriptElement)

    // element css
    let cssPath = chrome.runtime.getURL('element/index.css')
    let cssElement = document.createElement('link')
    cssElement.rel = 'stylesheet'
    cssElement.href = cssPath
    document.head.appendChild(cssElement)
}

function onIconMouseEnter() {
    console.log('onIconMouseEnter')
}

function onIconMouseLeave() {
    console.log('onIconMouseLeave')
}

function onIconClicked() {
    let dialog = document.getElementById('pmtoolkit-dialog')
    if (dialog === null) {
        let dialogRoot = document.createElement('div')
        dialogRoot.innerHTML = `<div id="pmtoolkit-dialog" tabindex="-1" class="ant-modal-wrap action-modal" style="display: none;">
    <div role="dialog" aria-labelledby="rc_unique_0" aria-modal="true" class="ant-modal upload-modal"
        style="width: 600px; transform-origin: 1041px -79px; display: none;">
        <div tabindex="0" aria-hidden="true" style="width: 0; height: 0; overflow: hidden; outline: none;"></div>
        <div class="ant-modal-content"><button type="button" aria-label="Close" class="ant-modal-close"><span
                    class="ant-modal-close-x"><span role="img" aria-label="close"
                        class="anticon anticon-close ant-modal-close-icon"><svg viewBox="64 64 896 896"
                            focusable="false" data-icon="close" width="1em" height="1em" fill="currentColor"
                            aria-hidden="true">
                            <path
                                d="M563.8 512l262.5-312.9c4.4-5.2.7-13.1-6.1-13.1h-79.8c-4.7 0-9.2 2.1-12.3 5.7L511.6 449.8 295.1 191.7c-3-3.6-7.5-5.7-12.3-5.7H203c-6.8 0-10.5 7.9-6.1 13.1L459.4 512 196.9 824.9A7.95 7.95 0 00203 838h79.8c4.7 0 9.2-2.1 12.3-5.7l216.5-258.1 216.5 258.1c3 3.6 7.5 5.7 12.3 5.7h79.8c6.8 0 10.5-7.9 6.1-13.1L563.8 512z">
                            </path>
                        </svg></span></span></button>
            <div class="ant-modal-header">
                <div class="ant-modal-title" id="rc_unique_0">同步原型</div>
            </div>
            <div class="ant-modal-body">
                <form class="ant-legacy-form ant-legacy-form-horizontal ant-legacy-form-hide-required-mark">
                    <div class="ant-row ant-legacy-form-item">
                        <div class="ant-col ant-col-5 ant-legacy-form-item-label"><label for="synctarget" class=""
                                title="同步到">同步到</label></div>
                        <div class="ant-col ant-col-17 ant-legacy-form-item-control-wrapper">
                            <div class="ant-legacy-form-item-control has-success"><span
                                    class="ant-legacy-form-item-children">
                                    <div class="ant-radio-group ant-radio-group-outline" id="synctarget"><label
                                            class="ant-radio-wrapper ant-radio-wrapper-checked"><span
                                                class="ant-radio ant-radio-checked"><input class="ant-radio-input"
                                                    type="radio" value="0" checked=""><span
                                                    class="ant-radio-inner"></span></span><span>pmtoolkit.org<span
                                                    class="ant-tag">已授权</span></span></label><label
                                            class="ant-radio-wrapper"><span class="ant-radio"><input
                                                    class="ant-radio-input" type="radio" value="1"><span
                                                    class="ant-radio-inner"></span></span><span>团队服务器</span></label>
                                    </div>
                                </span></div>
                        </div>
                    </div>
                    <div class="ant-row ant-legacy-form-item projects-select">
                        <div class="ant-col ant-col-5 ant-legacy-form-item-label"><label for="pid"
                                class="ant-legacy-form-item-required" title="项目">项目</label></div>
                        <div class="ant-col ant-col-17 ant-legacy-form-item-control-wrapper">
                            <div class="ant-legacy-form-item-control has-success"><span
                                    class="ant-legacy-form-item-children">
                                    <div class="ant-select ant-select-single ant-select-allow-clear ant-select-show-arrow ant-select-show-search"
                                        data-__meta="[object Object]" data-__field="[object Object]">
                                        <div class="ant-select-selector"><span
                                                class="ant-select-selection-search"><input type="search" id="pid"
                                                    autocomplete="off" class="ant-select-selection-search-input"
                                                    role="combobox" aria-haspopup="listbox" aria-owns="pid_list"
                                                    aria-autocomplete="list" aria-controls="pid_list"
                                                    aria-activedescendant="pid_list_0" value=""></span><span
                                                class="ant-select-selection-item">智能工厂1</span></div><span
                                            class="ant-select-arrow" aria-hidden="true"
                                            style="user-select: none;"><span role="img" aria-label="down"
                                                class="anticon anticon-down ant-select-suffix"><svg
                                                    viewBox="64 64 896 896" focusable="false" data-icon="down"
                                                    width="1em" height="1em" fill="currentColor" aria-hidden="true">
                                                    <path
                                                        d="M884 256h-75c-5.1 0-9.9 2.5-12.9 6.6L512 654.2 227.9 262.6c-3-4.1-7.8-6.6-12.9-6.6h-75c-6.5 0-10.3 7.4-6.5 12.7l352.6 486.1c12.8 17.6 39 17.6 51.7 0l352.6-486.1c3.9-5.3.1-12.7-6.4-12.7z">
                                                    </path>
                                                </svg></span></span><span class="ant-select-clear"
                                            aria-hidden="true" style="user-select: none;"><span role="img"
                                                aria-label="close-circle" class="anticon anticon-close-circle"><svg
                                                    viewBox="64 64 896 896" focusable="false" data-icon="close-circle"
                                                    width="1em" height="1em" fill="currentColor" aria-hidden="true">
                                                    <path
                                                        d="M512 64C264.6 64 64 264.6 64 512s200.6 448 448 448 448-200.6 448-448S759.4 64 512 64zm165.4 618.2l-66-.3L512 563.4l-99.3 118.4-66.1.3c-4.4 0-8-3.5-8-8 0-1.9.7-3.7 1.9-5.2l130.1-155L340.5 359a8.32 8.32 0 01-1.9-5.2c0-4.4 3.6-8 8-8l66.1.3L512 464.6l99.3-118.4 66-.3c4.4 0 8 3.5 8 8 0 1.9-.7 3.7-1.9 5.2L553.5 514l130 155c1.2 1.5 1.9 3.3 1.9 5.2 0 4.4-3.6 8-8 8z">
                                                    </path>
                                                </svg></span></span>
                                    </div>
                                </span></div>
                        </div>
                    </div>
                </form>
            </div>
            <div class="ant-modal-footer"><button type="button" class="ant-btn ant-btn-primary"><span>同步 ( Enter
                        )</span></button></div>
        </div>
        <div tabindex="0" aria-hidden="true" style="width: 0; height: 0; overflow: hidden; outline: none;"></div>
    </div>
</div>`

        document.body.appendChild(dialogRoot)
        dialog = document.getElementById('pmtoolkit-dialog')
    }

    dialog.style.cssText = ''
}