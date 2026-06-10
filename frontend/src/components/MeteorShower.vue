<template>
  <div class="meteor-shower" ref="containerRef">
    <!-- 流星由 JS 动态生成 -->
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'

const containerRef = ref(null)
let animationId = null
let meteors = []

class Meteor {
  constructor(container) {
    this.container = container
    this.reset()
    this.el = document.createElement('div')
    this.el.className = 'meteor'
    this.container.appendChild(this.el)
  }

  reset() {
    // 随机起始位置（从屏幕上方或右侧进入）
    this.x = Math.random() * window.innerWidth * 1.2
    this.y = -20 - Math.random() * 200
    this.length = 80 + Math.random() * 160
    this.speed = 4 + Math.random() * 8
    this.angle = 25 + Math.random() * 20 // 倾斜角度
    this.opacity = 0.3 + Math.random() * 0.5
    this.thickness = 1 + Math.random() * 1.5
    this.life = 0
    this.maxLife = 60 + Math.random() * 80
    this.delay = Math.random() * 300
    this.delayCounter = 0
    this.active = false
  }

  update() {
    if (this.delayCounter < this.delay) {
      this.delayCounter++
      this.el.style.opacity = '0'
      return
    }

    if (!this.active) {
      this.active = true
    }

    this.life++
    const rad = (this.angle * Math.PI) / 180
    this.x += Math.cos(rad) * this.speed
    this.y += Math.sin(rad) * this.speed

    // 淡入淡出
    let currentOpacity = this.opacity
    if (this.life < 10) {
      currentOpacity = this.opacity * (this.life / 10)
    } else if (this.life > this.maxLife - 20) {
      currentOpacity = this.opacity * ((this.maxLife - this.life) / 20)
    }

    this.el.style.transform = `translate(${this.x}px, ${this.y}px) rotate(${this.angle}deg)`
    this.el.style.opacity = Math.max(0, currentOpacity)
    this.el.style.width = `${this.length}px`
    this.el.style.height = `${this.thickness}px`

    if (this.life >= this.maxLife) {
      this.reset()
    }
  }

  destroy() {
    if (this.el && this.el.parentNode) {
      this.el.parentNode.removeChild(this.el)
    }
  }
}

function animate() {
  meteors.forEach(m => m.update())
  animationId = requestAnimationFrame(animate)
}

onMounted(() => {
  const container = containerRef.value
  if (!container) return

  // 创建流星实例
  const count = Math.min(12, Math.floor(window.innerWidth / 120))
  for (let i = 0; i < count; i++) {
    meteors.push(new Meteor(container))
  }

  animate()
})

onBeforeUnmount(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  meteors.forEach(m => m.destroy())
  meteors = []
})
</script>

<style scoped>
.meteor-shower {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}

.meteor {
  position: absolute;
  top: 0;
  left: 0;
  border-radius: 999px;
  /* 流星主体：白色到透明的渐变 */
  background: linear-gradient(
    90deg,
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.4) 30%,
    rgba(255, 255, 255, 0.9) 70%,
    rgba(200, 230, 255, 1) 100%
  );
  box-shadow: 0 0 6px 2px rgba(165, 214, 232, 0.4),
              0 0 12px 4px rgba(165, 214, 232, 0.2);
  filter: blur(0.5px);
  will-change: transform, opacity;
}
</style>
