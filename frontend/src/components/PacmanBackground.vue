<template>
  <div class="pacman-container">
    <canvas ref="canvasRef" class="pacman-canvas"></canvas>
    <div class="pacman-overlay">
      <slot />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const canvasRef = ref(null)
let animationId = null

// ============ 游戏配置 ============
const CELL_SIZE = 20
const WALL_COLOR = '#2121DE'
const DOT_COLOR = '#FFB8AE'
const POWER_DOT_COLOR = '#FFF'

// 经典吃豆人迷宫 (1=墙, 0=通道, 2=豆子, 3=大力丸)
const MAZE_LAYOUT = [
  [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
  [1,2,2,2,2,2,2,2,2,2,2,2,2,1,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
  [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
  [1,3,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,3,1],
  [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
  [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
  [1,2,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,2,1],
  [1,2,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,2,1],
  [1,2,2,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,2,2,1],
  [1,1,1,1,1,1,2,1,1,1,1,1,0,1,1,0,1,1,1,1,1,2,1,1,1,1,1,1],
  [0,0,0,0,0,1,2,1,1,1,1,1,0,1,1,0,1,1,1,1,1,2,1,0,0,0,0,0],
  [0,0,0,0,0,1,2,1,1,0,0,0,0,0,0,0,0,0,0,1,1,2,1,0,0,0,0,0],
  [1,1,1,1,1,1,2,1,1,0,1,1,1,0,0,1,1,1,0,1,1,2,1,1,1,1,1,1],
  [0,0,0,0,0,0,2,0,0,0,1,0,0,0,0,0,0,1,0,0,0,2,0,0,0,0,0,0],
  [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
  [0,0,0,0,0,1,2,1,1,0,0,0,0,0,0,0,0,0,0,1,1,2,1,0,0,0,0,0],
  [0,0,0,0,0,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,0,0,0,0,0],
  [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
  [1,2,2,2,2,2,2,2,2,2,2,2,2,1,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
  [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
  [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
  [1,3,2,2,1,1,2,2,2,2,2,2,2,0,0,2,2,2,2,2,2,2,1,1,2,2,3,1],
  [1,1,1,2,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,2,1,1,1],
  [1,1,1,2,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,2,1,1,1],
  [1,2,2,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,2,2,1],
  [1,2,1,1,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,1,1,2,1],
  [1,2,1,1,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,1,1,2,1],
  [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
  [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

const MAZE_W = MAZE_LAYOUT[0].length
const MAZE_H = MAZE_LAYOUT.length

// 方向常量
const DIR_RIGHT = 0
const DIR_DOWN = 1
const DIR_LEFT = 2
const DIR_UP = 3
const DIRS = [
  { dx: 1, dy: 0 },   // 右
  { dx: 0, dy: 1 },   // 下
  { dx: -1, dy: 0 },  // 左
  { dx: 0, dy: -1 },  // 上
]

// ============ 工具函数 ============
function isWall(gx, gy) {
  // 隧道行：左右边界外视为通道
  if (gy === 13 || gy === 10 || gy === 11 || gy === 12 || gy === 14 || gy === 15 || gy === 16) {
    if (gx < 0 || gx >= MAZE_W) return false
  }
  if (gy < 0 || gy >= MAZE_H || gx < 0 || gx >= MAZE_W) return true
  return MAZE_LAYOUT[gy][gx] === 1
}

function canMoveFrom(gx, gy, dir) {
  const d = DIRS[dir]
  return !isWall(gx + d.dx, gy + d.dy)
}

function getValidDirsFrom(gx, gy) {
  const dirs = []
  for (let i = 0; i < 4; i++) {
    if (canMoveFrom(gx, gy, i)) dirs.push(i)
  }
  return dirs
}

// 格子中心像素坐标
function cellCenter(gx, gy) {
  return {
    x: gx * CELL_SIZE + CELL_SIZE / 2,
    y: gy * CELL_SIZE + CELL_SIZE / 2
  }
}

// ============ 游戏状态 ============
let gameState = null

function initGame() {
  const dots = []
  const powerDots = []
  for (let y = 0; y < MAZE_H; y++) {
    for (let x = 0; x < MAZE_W; x++) {
      if (MAZE_LAYOUT[y][x] === 2) dots.push({ x, y, eaten: false })
      if (MAZE_LAYOUT[y][x] === 3) powerDots.push({ x, y, eaten: false, phase: Math.random() * Math.PI * 2 })
    }
  }

  // 吃豆人初始位置：第26行第13列（值为2，通道）
  const pacStart = cellCenter(13, 26)

  return {
    dots,
    powerDots,
    pacman: {
      x: pacStart.x,
      y: pacStart.y,
      gridX: 13,
      gridY: 26,
      dir: DIR_LEFT,
      mouthOpen: 0.2,
      mouthSpeed: 0.1,
      mouthDir: 1,
      speed: 1.5,
      alive: true,
    },
    ghosts: [
      // Blinky (红色): 第11行第6列（值为2，通道）
      { x: cellCenter(6, 11).x, y: cellCenter(6, 11).y, gridX: 6, gridY: 11, dir: DIR_LEFT, color: '#FF0000', name: 'Blinky', speed: 1.2, mode: 'chase' },
      // Pinky (粉色): 第11行第21列（值为2，通道）
      { x: cellCenter(21, 11).x, y: cellCenter(21, 11).y, gridX: 21, gridY: 11, dir: DIR_RIGHT, color: '#FFB8FF', name: 'Pinky', speed: 1.1, mode: 'chase' },
      // Inky (青色): 第17行第9列（值为0，通道）
      { x: cellCenter(9, 17).x, y: cellCenter(9, 17).y, gridX: 9, gridY: 17, dir: DIR_UP, color: '#00FFFF', name: 'Inky', speed: 1.0, mode: 'chase' },
      // Clyde (橙色): 第17行第18列（值为0，通道）
      { x: cellCenter(18, 17).x, y: cellCenter(18, 17).y, gridX: 18, gridY: 17, dir: DIR_UP, color: '#FFB852', name: 'Clyde', speed: 0.9, mode: 'chase' },
    ],
    score: 0,
    gameTime: 0,
  }
}

// ============ 通用移动函数 ============
// 角色从当前格子中心向目标格子中心移动，到达后返回 true
function moveToward(entity, speed) {
  const target = cellCenter(entity.gridX, entity.gridY)
  const dx = target.x - entity.x
  const dy = target.y - entity.y
  const dist = Math.sqrt(dx * dx + dy * dy)

  if (dist <= speed) {
    // 到达格子中心，精确对齐
    entity.x = target.x
    entity.y = target.y
    return true
  } else {
    // 向目标移动
    entity.x += (dx / dist) * speed
    entity.y += (dy / dist) * speed
    return false
  }
}

// ============ 吃豆人 AI ============
function updatePacman(p) {
  // 嘴巴动画
  p.mouthOpen += p.mouthSpeed * p.mouthDir
  if (p.mouthOpen > 0.4 || p.mouthOpen < 0.05) p.mouthDir *= -1

  // 向当前目标格子移动
  const arrived = moveToward(p, p.speed)

  if (arrived) {
    // 到达格子中心，决定下一步方向
    const validDirs = getValidDirsFrom(p.gridX, p.gridY)
    if (validDirs.length === 0) return

    let bestDir = p.dir

    // 如果当前方向不能走，或者随机决定转向
    if (!validDirs.includes(p.dir) || Math.random() < 0.08) {
      let bestScore = -Infinity
      for (const d of validDirs) {
        // 避免回头（除非只有回头一条路）
        if (validDirs.length > 1 && d === (p.dir + 2) % 4) continue

        const nd = DIRS[d]
        let score = 0
        // 向前看6格计算豆子密度
        for (let dist = 1; dist <= 6; dist++) {
          const lx = p.gridX + nd.dx * dist
          const ly = p.gridY + nd.dy * dist
          if (isWall(lx, ly)) break
          for (const dot of gameState.dots) {
            if (!dot.eaten && dot.x === lx && dot.y === ly) {
              score += (7 - dist) * 2
            }
          }
          for (const pd of gameState.powerDots) {
            if (!pd.eaten && pd.x === lx && pd.y === ly) {
              score += (7 - dist) * 5
            }
          }
        }
        score += Math.random() * 3
        if (score > bestScore) {
          bestScore = score
          bestDir = d
        }
      }
    }

    p.dir = bestDir

    // 设置下一个目标格子
    const nd = DIRS[p.dir]
    const nx = p.gridX + nd.dx
    const ny = p.gridY + nd.dy

    // 隧道传送
    if (nx < 0) {
      p.gridX = MAZE_W - 1
      p.x = cellCenter(p.gridX, p.gridY).x
    } else if (nx >= MAZE_W) {
      p.gridX = 0
      p.x = cellCenter(p.gridX, p.gridY).x
    } else if (!isWall(nx, ny)) {
      p.gridX = nx
      p.gridY = ny
    }

    // 吃豆子
    for (const dot of gameState.dots) {
      if (!dot.eaten && dot.x === p.gridX && dot.y === p.gridY) {
        dot.eaten = true
        gameState.score += 10
      }
    }
    for (const pd of gameState.powerDots) {
      if (!pd.eaten && pd.x === p.gridX && pd.y === p.gridY) {
        pd.eaten = true
        gameState.score += 50
      }
    }
  }
}

// ============ 幽灵 AI ============
function updateGhost(g, target) {
  // 向当前目标格子移动
  const arrived = moveToward(g, g.speed)

  if (arrived) {
    // 到达格子中心，决定下一步方向
    const validDirs = getValidDirsFrom(g.gridX, g.gridY)
    if (validDirs.length === 0) return

    // 避免回头（除非只有回头一条路）
    const noBack = validDirs.filter(d => d !== (g.dir + 2) % 4)
    const candidates = noBack.length > 0 ? noBack : validDirs

    // 根据幽灵个性选择目标
    let targetX = target.gridX
    let targetY = target.gridY

    // Clyde: 距离远时追逐，距离近时逃跑
    if (g.name === 'Clyde') {
      const distToPacman = Math.abs(g.gridX - target.gridX) + Math.abs(g.gridY - target.gridY)
      if (distToPacman < 8) {
        targetX = 1
        targetY = MAZE_H - 2
      }
    }

    // Pinky: 瞄准吃豆人前方4格
    if (g.name === 'Pinky') {
      const pd = DIRS[target.dir]
      targetX = target.gridX + pd.dx * 4
      targetY = target.gridY + pd.dy * 4
    }

    // Inky: 瞄准吃豆人前方2格
    if (g.name === 'Inky') {
      const pd = DIRS[target.dir]
      targetX = target.gridX + pd.dx * 2
      targetY = target.gridY + pd.dy * 2
    }

    // 选择离目标最近的方向
    let bestDir = candidates[0]
    let bestDist = Infinity
    for (const d of candidates) {
      const nd = DIRS[d]
      const nx = g.gridX + nd.dx
      const ny = g.gridY + nd.dy
      const dist = Math.abs(nx - targetX) + Math.abs(ny - targetY)
      if (dist < bestDist) {
        bestDist = dist
        bestDir = d
      }
    }
    g.dir = bestDir

    // 设置下一个目标格子
    const nd = DIRS[g.dir]
    const nx = g.gridX + nd.dx
    const ny = g.gridY + nd.dy

    // 隧道传送
    if (nx < 0) {
      g.gridX = MAZE_W - 1
      g.x = cellCenter(g.gridX, g.gridY).x
    } else if (nx >= MAZE_W) {
      g.gridX = 0
      g.x = cellCenter(g.gridX, g.gridY).x
    } else if (!isWall(nx, ny)) {
      g.gridX = nx
      g.gridY = ny
    }
  }
}

// ============ 绘制 ============
function drawMaze(ctx, offsetX, offsetY) {
  // 背景
  ctx.fillStyle = '#000'
  ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height)

  // 墙壁
  ctx.strokeStyle = WALL_COLOR
  ctx.lineWidth = 2
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'

  for (let y = 0; y < MAZE_H; y++) {
    for (let x = 0; x < MAZE_W; x++) {
      const cx = offsetX + x * CELL_SIZE
      const cy = offsetY + y * CELL_SIZE

      if (MAZE_LAYOUT[y][x] === 1) {
        const top = y > 0 && MAZE_LAYOUT[y - 1][x] === 1
        const bottom = y < MAZE_H - 1 && MAZE_LAYOUT[y + 1][x] === 1
        const left = x > 0 && MAZE_LAYOUT[y][x - 1] === 1
        const right = x < MAZE_W - 1 && MAZE_LAYOUT[y][x + 1] === 1

        ctx.beginPath()
        const pad = CELL_SIZE * 0.1
        const inner = CELL_SIZE * 0.8

        if (!top || !bottom || !left || !right) {
          ctx.strokeRect(cx + pad, cy + pad, inner, inner)
        }
        if (top) {
          ctx.beginPath()
          ctx.moveTo(cx + CELL_SIZE / 2, cy)
          ctx.lineTo(cx + CELL_SIZE / 2, cy + CELL_SIZE / 2)
          ctx.stroke()
        }
        if (bottom) {
          ctx.beginPath()
          ctx.moveTo(cx + CELL_SIZE / 2, cy + CELL_SIZE / 2)
          ctx.lineTo(cx + CELL_SIZE / 2, cy + CELL_SIZE)
          ctx.stroke()
        }
        if (left) {
          ctx.beginPath()
          ctx.moveTo(cx, cy + CELL_SIZE / 2)
          ctx.lineTo(cx + CELL_SIZE / 2, cy + CELL_SIZE / 2)
          ctx.stroke()
        }
        if (right) {
          ctx.beginPath()
          ctx.moveTo(cx + CELL_SIZE / 2, cy + CELL_SIZE / 2)
          ctx.lineTo(cx + CELL_SIZE, cy + CELL_SIZE / 2)
          ctx.stroke()
        }
      }
    }
  }
}

function drawDots(ctx, offsetX, offsetY) {
  for (const dot of gameState.dots) {
    if (dot.eaten) continue
    const cx = offsetX + dot.x * CELL_SIZE + CELL_SIZE / 2
    const cy = offsetY + dot.y * CELL_SIZE + CELL_SIZE / 2
    ctx.beginPath()
    ctx.arc(cx, cy, CELL_SIZE * 0.12, 0, Math.PI * 2)
    ctx.fillStyle = DOT_COLOR
    ctx.fill()
  }

  for (const pd of gameState.powerDots) {
    if (pd.eaten) continue
    const cx = offsetX + pd.x * CELL_SIZE + CELL_SIZE / 2
    const cy = offsetY + pd.y * CELL_SIZE + CELL_SIZE / 2
    pd.phase += 0.08
    const pulse = Math.sin(pd.phase) * 0.3 + 0.7
    ctx.beginPath()
    ctx.arc(cx, cy, CELL_SIZE * 0.22 * pulse, 0, Math.PI * 2)
    ctx.fillStyle = POWER_DOT_COLOR
    ctx.fill()
  }
}

function drawPacman(ctx, p, offsetX, offsetY) {
  const cx = offsetX + p.x
  const cy = offsetY + p.y
  const size = CELL_SIZE * 0.42

  ctx.save()
  ctx.translate(cx, cy)
  ctx.rotate([0, Math.PI / 2, Math.PI, -Math.PI / 2][p.dir])

  // 发光效果
  ctx.shadowColor = '#FFD700'
  ctx.shadowBlur = 8

  ctx.beginPath()
  ctx.arc(0, 0, size, p.mouthOpen * Math.PI, (2 - p.mouthOpen) * Math.PI)
  ctx.lineTo(0, 0)
  ctx.closePath()
  ctx.fillStyle = '#FFD700'
  ctx.fill()

  ctx.shadowBlur = 0
  ctx.restore()
}

function drawGhost(ctx, g, offsetX, offsetY) {
  const cx = offsetX + g.x
  const cy = offsetY + g.y
  const size = CELL_SIZE * 0.42

  ctx.save()
  ctx.translate(cx, cy)

  // 发光效果
  ctx.shadowColor = g.color
  ctx.shadowBlur = 10

  const wobble = Math.sin(gameState.gameTime * 0.15 + g.x * 0.1) * 2

  // 身体
  ctx.beginPath()
  ctx.arc(0, -size * 0.15, size * 0.85, Math.PI, 0)
  ctx.lineTo(size * 0.85, size * 0.7 + wobble)
  for (let i = 0; i < 3; i++) {
    const wx = size * 0.85 - (i + 1) * (size * 0.57)
    const wy = size * 0.7 + wobble + (i % 2 === 0 ? 2 : -2)
    ctx.lineTo(wx, wy)
  }
  ctx.lineTo(-size * 0.85, size * 0.7 + wobble)
  ctx.closePath()
  ctx.fillStyle = g.color
  ctx.fill()

  ctx.shadowBlur = 0

  // 眼睛
  ctx.fillStyle = '#FFF'
  ctx.beginPath()
  ctx.arc(-size * 0.28, -size * 0.25, size * 0.22, 0, Math.PI * 2)
  ctx.fill()
  ctx.beginPath()
  ctx.arc(size * 0.28, -size * 0.25, size * 0.22, 0, Math.PI * 2)
  ctx.fill()

  // 瞳孔 - 看向移动方向
  const eyeDx = DIRS[g.dir].dx * size * 0.08
  const eyeDy = DIRS[g.dir].dy * size * 0.08
  ctx.fillStyle = '#000'
  ctx.beginPath()
  ctx.arc(-size * 0.22 + eyeDx, -size * 0.22 + eyeDy, size * 0.1, 0, Math.PI * 2)
  ctx.fill()
  ctx.beginPath()
  ctx.arc(size * 0.34 + eyeDx, -size * 0.22 + eyeDy, size * 0.1, 0, Math.PI * 2)
  ctx.fill()

  ctx.restore()
}

// ============ 主循环 ============
function gameLoop() {
  const canvas = canvasRef.value
  if (!canvas || !gameState) return

  const ctx = canvas.getContext('2d')
  gameState.gameTime++

  // 更新
  updatePacman(gameState.pacman)
  for (const g of gameState.ghosts) {
    updateGhost(g, gameState.pacman)
  }

  // 检查豆子是否吃完，重置
  const remaining = gameState.dots.filter(d => !d.eaten).length + gameState.powerDots.filter(d => !d.eaten).length
  if (remaining === 0) {
    gameState = initGame()
  }

  // 计算居中偏移
  const mazePixelW = MAZE_W * CELL_SIZE
  const mazePixelH = MAZE_H * CELL_SIZE
  const offsetX = (canvas.width - mazePixelW) / 2
  const offsetY = (canvas.height - mazePixelH) / 2

  // 绘制
  ctx.clearRect(0, 0, canvas.width, canvas.height)
  drawMaze(ctx, offsetX, offsetY)
  drawDots(ctx, offsetX, offsetY)
  drawPacman(ctx, gameState.pacman, offsetX, offsetY)
  for (const g of gameState.ghosts) {
    drawGhost(ctx, g, offsetX, offsetY)
  }

  // 分数
  ctx.fillStyle = '#FFF'
  ctx.font = 'bold 14px monospace'
  ctx.textAlign = 'left'
  ctx.fillText(`SCORE: ${gameState.score}`, offsetX + 10, offsetY - 10)

  animationId = requestAnimationFrame(gameLoop)
}

function handleResize() {
  const canvas = canvasRef.value
  if (!canvas) return
  const parent = canvas.parentElement
  canvas.width = parent.offsetWidth
  canvas.height = parent.offsetHeight
}

onMounted(() => {
  const canvas = canvasRef.value
  if (!canvas) return

  handleResize()
  gameState = initGame()
  gameLoop()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (animationId) cancelAnimationFrame(animationId)
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.pacman-container {
  position: relative;
  width: 100%;
  min-height: 600px;
  overflow: hidden;
  border-radius: var(--radius-lg);
}

.pacman-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
}

.pacman-overlay {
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
