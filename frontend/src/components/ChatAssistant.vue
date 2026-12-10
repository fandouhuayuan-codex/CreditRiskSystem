<template>
  <div class="chat-assistant" :style="wrapStyle">
    <div v-if="open" class="chat-panel" :style="panelStyle">
      <div class="chat-header">
        <span class="chat-title">🤖 智能助手小信</span>
        <button class="icon-btn" @click="open = false">✕</button>
      </div>

      <div ref="msgBox" class="chat-body">
        <div v-for="(m, i) in messages" :key="i" :class="['msg-row', m.role]">
          <div class="bubble">{{ m.content }}</div>
          <button v-if="m.route" class="go-btn" @click="goRoute(m.route)">前往该页面 →</button>
        </div>
        <div v-if="loading" class="msg-row assistant">
          <div class="bubble typing">正在思考，请稍候…</div>
        </div>
      </div>

      <div class="quick">
        <span v-for="q in quickAsk" :key="q" @click="send(q)">{{ q }}</span>
      </div>

      <div class="chat-input">
        <input v-model="input" placeholder="请输入问题，回车发送" @keyup.enter="send()" :disabled="loading" />
        <button class="send-btn" @click="send()" :disabled="loading">发送</button>
      </div>
    </div>

    <button class="fab" @pointerdown="onPointerDown" :class="{ dragging }">🤖</button>
  </div>
</template>

<script>
import { ref, reactive, computed, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { chatAssistant } from '../api'

export default {
  name: 'ChatAssistant',
  setup() {
    const router = useRouter()
    const route = useRoute()
    const open = ref(false)
    const loading = ref(false)
    const input = ref('')
    const msgBox = ref(null)
    const quickAsk = ['如何训练模型', '怎么上传数据', '我要预测风险', '查看风险告警']

    const FAB_SIZE = 58
    const PANEL_W = 360
    const PANEL_H = 520
    const pos = reactive({ left: 0, top: 0 })
    const dragging = ref(false)
    let startX = 0, startY = 0, originLeft = 0, originTop = 0, moved = false

    onMounted(() => {
      pos.left = window.innerWidth - FAB_SIZE - 24
      pos.top = window.innerHeight - FAB_SIZE - 24
    })

    const wrapStyle = computed(() => ({ left: pos.left + 'px', top: pos.top + 'px' }))

    const panelStyle = computed(() => {
      const s = {}
      if (pos.left + PANEL_W > window.innerWidth) s.right = '0px'
      else s.left = '0px'
      if (pos.top - PANEL_H < 0) s.top = (FAB_SIZE + 12) + 'px'
      else s.bottom = (FAB_SIZE + 12) + 'px'
      return s
    })

    function onPointerDown(e) {
      dragging.value = true
      moved = false
      startX = e.clientX; startY = e.clientY
      originLeft = pos.left; originTop = pos.top
      window.addEventListener('pointermove', onPointerMove)
      window.addEventListener('pointerup', onPointerUp)
    }

    function onPointerMove(e) {
      if (!dragging.value) return
      const dx = e.clientX - startX
      const dy = e.clientY - startY
      if (Math.abs(dx) > 4 || Math.abs(dy) > 4) moved = true
      pos.left = Math.min(Math.max(0, originLeft + dx), window.innerWidth - FAB_SIZE)
      pos.top = Math.min(Math.max(0, originTop + dy), window.innerHeight - FAB_SIZE)
    }

    function onPointerUp() {
      dragging.value = false
      window.removeEventListener('pointermove', onPointerMove)
      window.removeEventListener('pointerup', onPointerUp)
      if (!moved) toggle()
    }

    onBeforeUnmount(() => {
      window.removeEventListener('pointermove', onPointerMove)
      window.removeEventListener('pointerup', onPointerUp)
    })

    const messages = ref([
      { role: 'assistant', content: '您好，我是智能助手小信，可以解答系统使用与信贷风控相关问题，也能直接带您前往目标页面，请问需要什么帮助？', route: '' }
    ])

    function scrollBottom() {
      nextTick(() => {
        if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
      })
    }

    function toggle() {
      open.value = !open.value
      if (open.value) scrollBottom()
    }

    function goRoute(r) {
      if (r && route.path !== r) router.push(r)
    }

    async function send(text) {
      const content = (typeof text === 'string' ? text : input.value).trim()
      if (!content || loading.value) return
      messages.value.push({ role: 'user', content, route: '' })
      input.value = ''
      loading.value = true
      scrollBottom()
      const history = messages.value
        .filter(m => m.role === 'user' || m.role === 'assistant')
        .slice(-10)
        .map(m => ({ role: m.role === 'user' ? 'user' : 'assistant', content: m.content }))
      try {
        const res = await chatAssistant({ message: content, history })
        const data = res.data
        const targetRoute = data.target_route || ''
        messages.value.push({ role: 'assistant', content: data.answer || '抱歉，我暂时无法回答这个问题。', route: targetRoute })
        if (targetRoute) goRoute(targetRoute)
      } catch (e) {
        messages.value.push({ role: 'assistant', content: '助手服务暂时不可用，请检查后端是否启动或网络是否正常。', route: '' })
      } finally {
        loading.value = false
        scrollBottom()
      }
    }

    return {
      open, loading, input, messages, msgBox, quickAsk,
      dragging, wrapStyle, panelStyle,
      toggle, send, goRoute, onPointerDown
    }
  }
}
</script>

<style scoped>
.chat-assistant { position: fixed; left: 0; top: 0; z-index: 2000; font-family: 'Microsoft YaHei', sans-serif; }

.fab {
  width: 58px; height: 58px; border-radius: 50%; border: none; cursor: pointer;
  font-size: 26px; color: #fff;
  background: linear-gradient(135deg, #00d4ff, #0066ff);
  box-shadow: 0 6px 18px rgba(0, 102, 255, 0.45);
  transition: transform .2s;
  touch-action: none; user-select: none;
}
.fab:hover { transform: scale(1.06); }
.fab.dragging { transform: none; cursor: grabbing; }

.chat-panel {
  position: absolute; width: 360px; height: 520px;
  display: flex; flex-direction: column;
  background: #0d2137; border: 1px solid rgba(0, 212, 255, 0.35); border-radius: 12px;
  box-shadow: 0 12px 36px rgba(0, 0, 0, 0.5); overflow: hidden;
}

.chat-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 14px; background: linear-gradient(90deg, #0d2b48, #103a63);
  border-bottom: 1px solid rgba(0, 212, 255, 0.25);
}
.chat-title { color: #00d4ff; font-weight: bold; font-size: 15px; }
.icon-btn { background: none; border: none; color: #9fb6cc; font-size: 15px; cursor: pointer; }
.icon-btn:hover { color: #fff; }

.chat-body { flex: 1; padding: 12px; overflow-y: auto; background: #0a1929; }
.msg-row { margin-bottom: 12px; display: flex; flex-direction: column; }
.msg-row.user { align-items: flex-end; }
.msg-row.assistant { align-items: flex-start; }
.bubble {
  max-width: 82%; padding: 8px 11px; border-radius: 10px; font-size: 13px; line-height: 1.5;
  white-space: pre-wrap; word-break: break-word;
}
.msg-row.user .bubble { background: linear-gradient(135deg, #0066ff, #0088ff); color: #fff; border-bottom-right-radius: 2px; }
.msg-row.assistant .bubble { background: #15324f; color: #d7e6f5; border-bottom-left-radius: 2px; }
.bubble.typing { color: #8fb3d4; font-style: italic; }

.go-btn {
  margin-top: 6px; padding: 4px 10px; font-size: 12px; cursor: pointer;
  color: #00d4ff; background: transparent; border: 1px solid rgba(0, 212, 255, 0.5); border-radius: 14px;
}
.go-btn:hover { background: rgba(0, 212, 255, 0.12); }

.quick { display: flex; flex-wrap: wrap; gap: 6px; padding: 8px 12px; border-top: 1px solid rgba(0, 212, 255, 0.15); background: #0d2137; }
.quick span {
  font-size: 12px; color: #9fd8ff; padding: 3px 9px; border-radius: 12px; cursor: pointer;
  border: 1px solid rgba(0, 212, 255, 0.3);
}
.quick span:hover { background: rgba(0, 212, 255, 0.12); }

.chat-input { display: flex; gap: 8px; padding: 10px 12px; border-top: 1px solid rgba(0, 212, 255, 0.15); background: #0d2137; }
.chat-input input {
  flex: 1; padding: 8px 10px; border-radius: 8px; border: 1px solid rgba(0, 212, 255, 0.3);
  background: #0a1929; color: #e6f1fb; font-size: 13px; outline: none;
}
.chat-input input:focus { border-color: #00d4ff; }
.send-btn {
  padding: 8px 14px; border: none; border-radius: 8px; cursor: pointer; color: #fff; font-size: 13px;
  background: linear-gradient(135deg, #00d4ff, #0066ff);
}
.send-btn:disabled { opacity: .5; cursor: not-allowed; }
</style>
