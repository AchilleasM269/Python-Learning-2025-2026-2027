const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const overlay = document.getElementById('overlay');
const overlayTitle = document.getElementById('overlayTitle');
const overlayText = document.getElementById('overlayText');
const startButton = document.getElementById('startButton');
const scoreEl = document.getElementById('score');
const livesEl = document.getElementById('lives');

const TILE_SIZE = 26;
const PLAYER_SPEED = 117;
const GHOST_SPEED = 90;
const MAX_LIVES = 5;

const MAZE_LAYOUT = [
  '###################',
  '#o........#.......#',
  '#.###.##.#.##.###.#',
  '#.#...#..#..#...#.#',
  '#.#.###.#.#.###.#.#',
  '#...#...#.#...#...#',
  '###.#.###.###.#.###',
  '#...#.....#.....#.#',
  '#.###.#.#.#.#.###.#',
  '#.....#.#.#.#.....#',
  '###.#.#.#.#.#.#.###',
  '#...#.#...#.#.#...#',
  '#.###.#####.###.#.#',
  '#...#...#...#...#.#',
  '#.#.#.#.#.#.#.#.#.#',
  '#.#...#...#...#.#.#',
  '#.###.###.#.###.#.#',
  '#o...............o#',
  '###################',
];

const BASE_MAZE = MAZE_LAYOUT.map((row) => row.split(''));
let maze = BASE_MAZE.map((row) => [...row]);
let score = 0;
let lives = MAX_LIVES;
let state = 'ready';
let powerTimer = 0;
let lastTime = 0;
let animationId = null;

const player = {
  x: TILE_SIZE * 1.5,
  y: TILE_SIZE * 1.5,
  radius: 11,
  dir: { x: 1, y: 0 },
  nextDir: { x: 1, y: 0 },
  speed: PLAYER_SPEED,
};

const ghostColors = ['#ffb3c7', '#7bdff2', '#ffd166', '#cdb4db'];
let ghosts = [];

function cloneGhost(ghost) {
  return {
    ...ghost,
    dir: { ...ghost.dir },
    home: { ...ghost.home },
    respawnTimer: ghost.respawnTimer || 0,
  };
}

function makeGhost(x, y, color) {
  return {
    x: x * TILE_SIZE + TILE_SIZE / 2,
    y: y * TILE_SIZE + TILE_SIZE / 2,
    radius: 11,
    color,
    home: { x: x * TILE_SIZE + TILE_SIZE / 2, y: y * TILE_SIZE + TILE_SIZE / 2 },
    dir: { x: 1, y: 0 },
    dirTimer: 0,
    respawnTimer: 0,
  };
}

function initializeGhosts() {
  ghosts = [
    makeGhost(9, 8, ghostColors[0]),
    makeGhost(9, 9, ghostColors[1]),
    makeGhost(9, 10, ghostColors[2]),
    makeGhost(9, 11, ghostColors[3]),
  ];
}

function resetRound() {
  maze = BASE_MAZE.map((row) => [...row]);
  score = 0;
  lives = MAX_LIVES;
  player.x = TILE_SIZE * 1.5;
  player.y = TILE_SIZE * 1.5;
  player.dir = { x: 1, y: 0 };
  player.nextDir = { x: 1, y: 0 };
  powerTimer = 0;
  initializeGhosts();
  updateHud();
}

function updateHud() {
  scoreEl.textContent = String(score);
  livesEl.textContent = String(lives);
}

function showOverlay(title, text, buttonText) {
  overlayTitle.textContent = title;
  overlayText.textContent = text;
  startButton.textContent = buttonText;
  overlay.classList.remove('hidden');
}

function hideOverlay() {
  overlay.classList.add('hidden');
}

function startGame() {
  resetRound();
  state = 'playing';
  hideOverlay();
}

function setDirectionFromKey(key) {
  const normalizedKey = key.length > 1 ? key : key.toLowerCase();
  const mapping = {
    ArrowUp: { x: 0, y: -1 },
    ArrowDown: { x: 0, y: 1 },
    ArrowLeft: { x: -1, y: 0 },
    ArrowRight: { x: 1, y: 0 },
    w: { x: 0, y: -1 },
    s: { x: 0, y: 1 },
    a: { x: -1, y: 0 },
    d: { x: 1, y: 0 },
  };

  const dir = mapping[normalizedKey];
  if (dir) {
    player.nextDir = dir;
    if (state === 'ready') {
      startGame();
    }
  }
}

function isWallAtPixel(x, y) {
  const cellX = Math.floor(x / TILE_SIZE);
  const cellY = Math.floor(y / TILE_SIZE);

  if (cellX < 0 || cellY < 0 || cellY >= maze.length || cellX >= maze[0].length) {
    return true;
  }

  return maze[cellY][cellX] === '#';
}

function canOccupy(x, y, radius) {
  const minCol = Math.floor((x - radius) / TILE_SIZE);
  const maxCol = Math.floor((x + radius) / TILE_SIZE);
  const minRow = Math.floor((y - radius) / TILE_SIZE);
  const maxRow = Math.floor((y + radius) / TILE_SIZE);

  for (let row = minRow; row <= maxRow; row += 1) {
    for (let col = minCol; col <= maxCol; col += 1) {
      if (row < 0 || col < 0 || row >= maze.length || col >= maze[0].length || maze[row][col] === '#') {
        const nearestX = Math.max(col * TILE_SIZE, Math.min(x, (col + 1) * TILE_SIZE));
        const nearestY = Math.max(row * TILE_SIZE, Math.min(y, (row + 1) * TILE_SIZE));
        const dx = x - nearestX;
        const dy = y - nearestY;

        if (dx * dx + dy * dy < radius * radius) {
          return false;
        }
      }
    }
  }

  return true;
}

function moveWithCollision(entity, dx, dy, radius) {
  const nextX = entity.x + dx;
  const nextY = entity.y + dy;

  if (canOccupy(nextX, entity.y, radius)) {
    entity.x = nextX;
  }
  if (canOccupy(entity.x, nextY, radius)) {
    entity.y = nextY;
  }
}

function chooseDirectionForGhost(ghost) {
  const options = [
    { x: 1, y: 0 },
    { x: -1, y: 0 },
    { x: 0, y: 1 },
    { x: 0, y: -1 },
  ];

  const valid = options.filter((dir) => {
    const testX = ghost.x + dir.x * TILE_SIZE;
    const testY = ghost.y + dir.y * TILE_SIZE;
    return !isWallAtPixel(testX, testY);
  });

  if (!valid.length) {
    return { x: -ghost.dir.x, y: -ghost.dir.y };
  }

  let chosen = valid[0];
  let bestScore = Infinity;

  for (const dir of valid) {
    if (ghost.dir && dir.x === -ghost.dir.x && dir.y === -ghost.dir.y) {
      continue;
    }

    const ghostX = ghost.x + dir.x * TILE_SIZE;
    const ghostY = ghost.y + dir.y * TILE_SIZE;
    const playerX = player.x;
    const playerY = player.y;
    const distance = Math.abs(ghostX - playerX) + Math.abs(ghostY - playerY);
    const scoreValue = powerTimer > 0 ? -distance : distance;

    if (scoreValue < bestScore) {
      bestScore = scoreValue;
      chosen = dir;
    }
  }

  return chosen;
}

function updatePlayer(dt) {
  const turnCandidate = player.nextDir;

  const canTurn = canOccupy(
    player.x + turnCandidate.x * TILE_SIZE * 0.8,
    player.y + turnCandidate.y * TILE_SIZE * 0.8,
    player.radius,
  );
  if (canTurn) {
    player.dir = turnCandidate;
  }

  const moveX = player.dir.x * player.speed * dt;
  const moveY = player.dir.y * player.speed * dt;
  moveWithCollision(player, moveX, moveY, player.radius);

  if (isWallAtPixel(player.x + player.dir.x * 10, player.y + player.dir.y * 10)) {
    player.dir = { x: 0, y: 0 };
  }

  const cellX = Math.floor(player.x / TILE_SIZE);
  const cellY = Math.floor(player.y / TILE_SIZE);
  const tile = maze[cellY] ? maze[cellY][cellX] : undefined;

  if (tile === '.') {
    maze[cellY][cellX] = ' ';
    score += 10;
    updateHud();
  }

  if (tile === 'o') {
    maze[cellY][cellX] = ' ';
    score += 50;
    powerTimer = 6;
    updateHud();
  }

  if (maze.every((row) => row.every((value) => value !== '.' && value !== 'o'))) {
    state = 'won';
    showOverlay('You Win!', 'All pellets are gone! Press the button to play again.', 'Play Again');
  }
}

function updateGhosts(dt) {
  for (const ghost of ghosts) {
    if (ghost.respawnTimer > 0) {
      ghost.respawnTimer -= dt;
      if (ghost.respawnTimer <= 0) {
        ghost.x = ghost.home.x;
        ghost.y = ghost.home.y;
        ghost.dir = { x: 1, y: 0 };
      }
      continue;
    }

    ghost.dirTimer -= dt;
    if (ghost.dirTimer <= 0) {
      ghost.dir = chooseDirectionForGhost(ghost);
      ghost.dirTimer = 0.7 + Math.random() * 0.5;
    }

    const moveX = ghost.dir.x * GHOST_SPEED * dt;
    const moveY = ghost.dir.y * GHOST_SPEED * dt;
    moveWithCollision(ghost, moveX, moveY, ghost.radius);

    const dx = player.x - ghost.x;
    const dy = player.y - ghost.y;
    const distance = Math.hypot(dx, dy);

    if (distance < player.radius + ghost.radius + 1) {
      if (powerTimer > 0) {
        ghost.respawnTimer = 1.5;
        ghost.x = ghost.home.x;
        ghost.y = ghost.home.y;
        score += 200;
        updateHud();
      } else {
        lives -= 1;
        updateHud();
        if (lives <= 0) {
          state = 'lost';
          showOverlay('Game Over', 'The ghosts caught you. Press the button to try again.', 'Restart');
          return;
        }

        player.x = TILE_SIZE * 1.5;
        player.y = TILE_SIZE * 1.5;
        player.dir = { x: 1, y: 0 };
        player.nextDir = { x: 1, y: 0 };
        for (const ghostItem of ghosts) {
          ghostItem.x = ghostItem.home.x;
          ghostItem.y = ghostItem.home.y;
        }
      }
    }
  }
}

function drawMaze() {
  for (let row = 0; row < maze.length; row += 1) {
    for (let col = 0; col < maze[row].length; col += 1) {
      const cell = maze[row][col];
      const x = col * TILE_SIZE;
      const y = row * TILE_SIZE;

      if (cell === '#') {
        ctx.fillStyle = '#2a6fdb';
        ctx.fillRect(x, y, TILE_SIZE, TILE_SIZE);
        ctx.strokeStyle = '#4488ff';
        ctx.strokeRect(x + 0.5, y + 0.5, TILE_SIZE - 1, TILE_SIZE - 1);
      }

      if (cell === '.') {
        ctx.fillStyle = '#f7f6d0';
        ctx.beginPath();
        ctx.arc(x + TILE_SIZE / 2, y + TILE_SIZE / 2, 3, 0, Math.PI * 2);
        ctx.fill();
      }

      if (cell === 'o') {
        ctx.fillStyle = '#ffd166';
        ctx.beginPath();
        ctx.arc(x + TILE_SIZE / 2, y + TILE_SIZE / 2, 7, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }
}

function drawPlayer() {
  ctx.fillStyle = '#ffd166';
  ctx.beginPath();
  ctx.arc(player.x, player.y, player.radius, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#111628';
  const eyeX = player.x + (player.dir.x * 4);
  const eyeY = player.y + (player.dir.y * 4) - 3;
  ctx.beginPath();
  ctx.arc(eyeX, eyeY, 2.6, 0, Math.PI * 2);
  ctx.fill();
}

function drawGhost(ghost) {
  ctx.fillStyle = powerTimer > 0 ? '#5ad4ff' : ghost.color;
  const x = ghost.x;
  const y = ghost.y;

  ctx.beginPath();
  ctx.arc(x, y - 4, 11, Math.PI, 0);
  ctx.lineTo(x + 11, y + 9);
  ctx.lineTo(x + 7, y + 5);
  ctx.lineTo(x + 4, y + 9);
  ctx.lineTo(x - 4, y + 9);
  ctx.lineTo(x - 7, y + 5);
  ctx.lineTo(x - 11, y + 9);
  ctx.closePath();
  ctx.fill();

  ctx.fillStyle = '#ffffff';
  ctx.beginPath();
  ctx.arc(x - 4, y - 3, 2.5, 0, Math.PI * 2);
  ctx.arc(x + 4, y - 3, 2.5, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#111628';
  ctx.beginPath();
  ctx.arc(x - 4, y - 3, 1.2, 0, Math.PI * 2);
  ctx.arc(x + 4, y - 3, 1.2, 0, Math.PI * 2);
  ctx.fill();
}

function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawMaze();
  drawPlayer();
  for (const ghost of ghosts) {
    drawGhost(ghost);
  }

  if (powerTimer > 0) {
    ctx.fillStyle = 'rgba(90, 212, 255, 0.15)';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
  }
}

function loop(timestamp) {
  const dt = Math.min((timestamp - lastTime) / 1000 || 0.016, 0.05);
  lastTime = timestamp;

  if (state === 'playing') {
    powerTimer = Math.max(0, powerTimer - dt);
    updatePlayer(dt);
    updateGhosts(dt);
  }

  draw();
  animationId = requestAnimationFrame(loop);
}

startButton.addEventListener('click', () => {
  startGame();
});

document.addEventListener('keydown', (event) => {
  const key = event.key;
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 'a', 's', 'd'].includes(key)) {
    event.preventDefault();
    setDirectionFromKey(key);
  }

  if (key === 'Enter' && (state === 'lost' || state === 'won' || state === 'ready')) {
    startGame();
  }
});

showOverlay('Ready?', 'Use arrow keys or WASD to eat all dots and avoid the ghosts.', 'Start Game');
initializeGhosts();
updateHud();
animationId = requestAnimationFrame(loop);
