<template>
  <div class="pixel-background" ref="containerRef">
    <canvas ref="canvasRef" class="pixel-canvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'

const containerRef = ref(null)
const canvasRef = ref(null)
let animationId = null
let ctx = null
let cols = 0
let rows = 0
let pixelSize = 8
let time = 0

// 深蓝黑底色
const BG_COLOR = '#0a0e1e'

// 调色板 - 青/粉/金/紫 点缀色
const PALETTE = [
  '#0a0e1e', // 0 - 背景色
  '#0d1228', // 1 - 深蓝黑
  '#111830', // 2 - 暗深蓝
  '#162040', // 3 - 深蓝
  '#1a2848', // 4 - 中深蓝
  '#00e5ff', // 5 - 亮青
  '#00bcd4', // 6 - 中青
  '#ff6b9d', // 7 - 珊瑚粉
  '#ff4081', // 8 - 玫红
  '#ffd740', // 9 - 金黄
  '#b388ff', // 10 - 淡紫
  '#7c4dff', // 11 - 亮紫
]

// 像素网格状态
let grid = []
let nextGrid = []

// 烟花粒子
let fireworks = []

// 烟花专用调色板
const FIREWORK_PALETTE = [
  '#00e5ff', '#00ffff', '#40c4ff', '#80d8ff',
  '#ff6b9d', '#ff4081', '#ff80ab', '#ff1744',
  '#ffd740', '#ffea00', '#ffff00', '#ff9100',
  '#b388ff', '#7c4dff', '#e040fb', '#d500f9',
  '#69f0ae', '#00e676', '#76ff03', '#1de9b6',
]

function initGrid() {
  grid = []
  nextGrid = []
  for (let r = 0; r < rows; r++) {
    const row = []
    const nextRow = []
    for (let c = 0; c < cols; c++) {
      const rand = Math.random()
      let colorIdx
      if (rand < 0.008) {
        // 0.8% 高亮像素
        colorIdx = Math.floor(Math.random() * 4) + 8
      } else if (rand < 0.025) {
        // 1.7% 中亮像素
        colorIdx = Math.floor(Math.random() * 3) + 5
      } else if (rand < 0.06) {
        // 3.5% 暗色主题像素
        colorIdx = Math.floor(Math.random() * 2) + 3
      } else {
        // 94% 深色背景像素
        colorIdx = Math.floor(Math.random() * 3)
      }
      row.push(colorIdx)
      nextRow.push(0)
    }
    grid.push(row)
    nextGrid.push(nextRow)
  }
}

function updateGrid() {
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const current = grid[r][c]

      let nextR = r + 1
      let nextC = c

      if (nextR >= rows) {
        nextR = 0
        nextC = c + (Math.random() < 0.15 ? (Math.random() < 0.5 ? -1 : 1) : 0)
        if (nextC < 0) nextC = cols - 1
        if (nextC >= cols) nextC = 0

        const rand = Math.random()
        let colorIdx
        if (rand < 0.008) {
          colorIdx = Math.floor(Math.random() * 4) + 8
        } else if (rand < 0.025) {
          colorIdx = Math.floor(Math.random() * 3) + 5
        } else if (rand < 0.06) {
          colorIdx = Math.floor(Math.random() * 2) + 3
        } else {
          colorIdx = Math.floor(Math.random() * 3)
        }
        nextGrid[nextR][nextC] = colorIdx
      } else {
        if (Math.random() < 0.08) {
          nextC = c + (Math.random() < 0.5 ? -1 : 1)
          if (nextC < 0) nextC = 0
          if (nextC >= cols) nextC = cols - 1
        }

        if (current >= 5 && Math.random() < 0.006) {
          nextGrid[nextR][nextC] = Math.floor(Math.random() * 3)
        } else if (current >= 5 && Math.random() < 0.02) {
          const variation = Math.random() < 0.5 ? -1 : 1
          nextGrid[nextR][nextC] = Math.max(3, Math.min(11, current + variation))
        } else {
          nextGrid[nextR][nextC] = current
        }
      }
    }
  }

  // 偶尔微弱光波
  if (Math.random() < 0.006) {
    const startC = Math.floor(Math.random() * cols)
    const waveLen = Math.floor(Math.random() * 4) + 2
    const baseColor = Math.floor(Math.random() * 4) + 8
    for (let i = 0; i < waveLen; i++) {
      const wc = (startC + i) % cols
      const wr = Math.floor(Math.random() * 2)
      if (wr < rows && wc < cols) {
        const dist = Math.abs(i - waveLen / 2) / (waveLen / 2)
        const colorIdx = Math.max(5, Math.round(baseColor - dist * 2))
        nextGrid[wr][wc] = colorIdx
      }
    }
  }

  // 偶尔星点闪烁
  if (Math.random() < 0.012) {
    const sr = Math.floor(Math.random() * rows)
    const sc = Math.floor(Math.random() * cols)
    nextGrid[sr][sc] = Math.floor(Math.random() * 4) + 8
  }

  const temp = grid
  grid = nextGrid
  nextGrid = temp
}

function drawGrid() {
  if (!ctx) return

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const colorIndex = grid[r][c]
      const color = PALETTE[colorIndex] || PALETTE[0]

      ctx.fillStyle = color
      ctx.fillRect(c * pixelSize, r * pixelSize, pixelSize, pixelSize)

      // 高亮像素有微弱发光
      if (colorIndex >= 8) {
        ctx.shadowColor = color
        ctx.shadowBlur = 4
        ctx.globalAlpha = 0.2
        ctx.fillRect(c * pixelSize + 2, r * pixelSize + 2, pixelSize - 4, pixelSize - 4)
        ctx.globalAlpha = 1.0
        ctx.shadowBlur = 0
      }
    }
  }
}

// ===== 像素烟花系统 =====
function createFirework(clickX, clickY) {
  const gx = clickX / pixelSize
  const gy = clickY / pixelSize

  const baseColor = FIREWORK_PALETTE[Math.floor(Math.random() * FIREWORK_PALETTE.length)]
  const secondColor = Math.random() < 0.5
    ? FIREWORK_PALETTE[Math.floor(Math.random() * FIREWORK_PALETTE.length)]
    : baseColor

  const count = Math.floor(Math.random() * 20) + 25
  const newFirework = []

  for (let i = 0; i < count; i++) {
    const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.5
    const speed = Math.random() * 3 + 1.5
    const color = Math.random() < 0.5 ? baseColor : secondColor

    newFirework.push({
      x: gx,
      y: gy,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      color: color,
      alpha: 1,
      size: Math.random() < 0.4 ? 2 : 1,
      life: 1,
      decay: Math.random() * 0.015 + 0.012,
      gravity: 0.04,
      trail: [],
    })
  }

  for (let i = 0; i < 6; i++) {
    const angle = Math.random() * Math.PI * 2
    const speed = Math.random() * 1 + 0.5
    newFirework.push({
      x: gx,
      y: gy,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      color: '#ffffff',
      alpha: 1,
      size: 2,
      life: 1,
      decay: 0.04,
      gravity: 0,
      trail: [],
    })
  }

  fireworks.push(...newFirework)
}

function updateFireworks() {
  for (let i = fireworks.length - 1; i >= 0; i--) {
    const f = fireworks[i]
    f.trail.push({ x: f.x, y: f.y, alpha: f.alpha * 0.5 })
    if (f.trail.length > 4) f.trail.shift()

    f.x += f.vx
    f.y += f.vy
    f.vy += f.gravity
    f.vx *= 0.97
    f.vy *= 0.97

    f.life -= f.decay
    f.alpha = Math.max(0, f.life)

    if (f.life <= 0) {
      fireworks.splice(i, 1)
    }
  }
}

function drawFireworks() {
  if (!ctx) return

  for (const f of fireworks) {
    for (let t = 0; t < f.trail.length; t++) {
      const tp = f.trail[t]
      const trailAlpha = tp.alpha * (t / f.trail.length) * 0.4
      if (trailAlpha < 0.01) continue

      ctx.globalAlpha = trailAlpha
      ctx.fillStyle = f.color
      const tpx = Math.floor(tp.x) * pixelSize
      const tpy = Math.floor(tp.y) * pixelSize
      ctx.fillRect(tpx, tpy, pixelSize, pixelSize)
    }

    ctx.globalAlpha = f.alpha
    ctx.fillStyle = f.color
    const px = Math.floor(f.x) * pixelSize
    const py = Math.floor(f.y) * pixelSize

    if (f.size === 2) {
      ctx.fillRect(px, py, pixelSize * 2, pixelSize * 2)
    } else {
      ctx.fillRect(px, py, pixelSize, pixelSize)
    }

    if (f.alpha > 0.5) {
      ctx.globalAlpha = f.alpha * 0.2
      const glowSize = f.size === 2 ? pixelSize * 4 : pixelSize * 3
      ctx.fillRect(px - pixelSize, py - pixelSize, glowSize, glowSize)
    }
  }

  ctx.globalAlpha = 1.0
}

function handleClick(e) {
  createFirework(e.clientX, e.clientY)
}

function animate() {
  time++

  if (time % 6 === 0) {
    updateGrid()
  }

  updateFireworks()

  ctx.clearRect(0, 0, canvasRef.value.width, canvasRef.value.height)
  drawGrid()
  drawFireworks()

  animationId = requestAnimationFrame(animate)
}

function handleResize() {
  const container = containerRef.value
  const canvas = canvasRef.value
  if (!container || !canvas) return

  const width = window.innerWidth
  const height = window.innerHeight

  canvas.width = width
  canvas.height = height

  pixelSize = width < 768 ? 12 : 8
  cols = Math.ceil(width / pixelSize)
  rows = Math.ceil(height / pixelSize)

  initGrid()
}

onMounted(() => {
  const canvas = canvasRef.value
  if (!canvas) return

  ctx = canvas.getContext('2d')
  handleResize()
  animate()

  window.addEventListener('resize', handleResize)
  document.addEventListener('click', handleClick)
})

onBeforeUnmount(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  window.removeEventListener('resize', handleResize)
  document.removeEventListener('click', handleClick)
})
</script>

<style scoped>
.pixel-background {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
}

.pixel-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  image-rendering: -webkit-optimize-contrast;
  image-rendering: crisp-edges;
}
</style>
