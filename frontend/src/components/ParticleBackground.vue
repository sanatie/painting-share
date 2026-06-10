<template>
  <div class="particle-container">
    <canvas ref="canvasRef" class="particle-canvas"></canvas>
    <div class="particle-overlay">
      <slot />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const canvasRef = ref(null)
let animationId = null
let particles = []

class Particle {
  constructor(canvasWidth, canvasHeight) {
    this.canvasWidth = canvasWidth
    this.canvasHeight = canvasHeight
    this.reset()
  }

  reset() {
    this.x = Math.random() * this.canvasWidth
    this.y = Math.random() * this.canvasHeight
    // 方形粒子，更像点阵
    this.size = Math.random() * 2 + 1
    this.speedX = (Math.random() - 0.5) * 0.2
    this.speedY = (Math.random() - 0.5) * 0.2
    this.opacity = Math.random() * 0.5 + 0.15
    this.baseOpacity = this.opacity
    this.pulseSpeed = Math.random() * 0.015 + 0.003
    this.pulsePhase = Math.random() * Math.PI * 2
    // 是否为高亮粒子（绿色）
    this.isHighlight = Math.random() < 0.06
    this.highlightColor = this.isHighlight
      ? `rgba(0, 214, 143, ${this.opacity})`
      : `rgba(255, 255, 255, ${this.opacity})`
  }

  update(time) {
    this.x += this.speedX
    this.y += this.speedY

    // 脉冲效果
    const pulse = Math.sin(time * this.pulseSpeed + this.pulsePhase)
    this.opacity = this.baseOpacity + pulse * 0.15
    this.opacity = Math.max(0.05, Math.min(0.8, this.opacity))

    // 边界环绕
    if (this.x < -10) this.x = this.canvasWidth + 10
    if (this.x > this.canvasWidth + 10) this.x = -10
    if (this.y < -10) this.y = this.canvasHeight + 10
    if (this.y > this.canvasHeight + 10) this.y = -10
  }

  draw(ctx) {
    const halfSize = this.size / 2
    if (this.isHighlight) {
      ctx.fillStyle = `rgba(0, 214, 143, ${this.opacity})`
      // 高亮粒子添加光晕
      ctx.shadowBlur = 10
      ctx.shadowColor = `rgba(0, 214, 143, ${this.opacity * 0.6})`
    } else {
      ctx.fillStyle = `rgba(200, 200, 210, ${this.opacity})`
      ctx.shadowBlur = 0
    }
    // 绘制方形粒子（更像点阵）
    ctx.fillRect(this.x - halfSize, this.y - halfSize, this.size, this.size)
    ctx.shadowBlur = 0
  }
}

function initParticles(canvas) {
  const count = Math.min(350, Math.floor((canvas.width * canvas.height) / 2500))
  particles = []
  for (let i = 0; i < count; i++) {
    particles.push(new Particle(canvas.width, canvas.height))
  }
}

function drawConnections(ctx, particles) {
  const maxDistance = 80
  const maxConnections = 2

  for (let i = 0; i < particles.length; i++) {
    let connections = 0
    for (let j = i + 1; j < particles.length && connections < maxConnections; j++) {
      const dx = particles[i].x - particles[j].x
      const dy = particles[i].y - particles[j].y
      const distance = Math.sqrt(dx * dx + dy * dy)

      if (distance < maxDistance) {
        const opacity = (1 - distance / maxDistance) * 0.12
        ctx.beginPath()
        ctx.moveTo(particles[i].x, particles[i].y)
        ctx.lineTo(particles[j].x, particles[j].y)
        // 如果两个粒子都是高亮，连接线也用绿色
        if (particles[i].isHighlight && particles[j].isHighlight) {
          ctx.strokeStyle = `rgba(0, 214, 143, ${opacity * 1.5})`
        } else {
          ctx.strokeStyle = `rgba(150, 150, 170, ${opacity})`
        }
        ctx.lineWidth = 0.5
        ctx.stroke()
        connections++
      }
    }
  }
}

function animate() {
  const canvas = canvasRef.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  const time = Date.now() * 0.001

  ctx.clearRect(0, 0, canvas.width, canvas.height)

  // 绘制连接线
  drawConnections(ctx, particles)

  // 更新和绘制粒子
  particles.forEach(p => {
    p.update(time)
    p.draw(ctx)
  })

  animationId = requestAnimationFrame(animate)
}

function handleResize() {
  const canvas = canvasRef.value
  if (!canvas) return

  const parent = canvas.parentElement
  canvas.width = parent.offsetWidth
  canvas.height = parent.offsetHeight
  initParticles(canvas)
}

onMounted(() => {
  const canvas = canvasRef.value
  if (!canvas) return

  handleResize()
  animate()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (animationId) cancelAnimationFrame(animationId)
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.particle-container {
  position: relative;
  width: 100%;
  min-height: 500px;
  background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #0f0f23 100%);
  overflow: hidden;
  border-radius: var(--radius-lg);
}

.particle-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
}

.particle-overlay {
  position: relative;
  z-index: 2;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
}
</style>
