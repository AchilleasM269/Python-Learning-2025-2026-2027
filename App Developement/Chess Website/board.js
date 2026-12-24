// One entry per mounted board, so pieces survive reruns and can be animated.
const boards = new WeakMap()
const NAMES = { p: "pawn", n: "knight", b: "bishop", r: "rook", q: "queen", k: "king" }
const pieceName = s => (s === s.toUpperCase() ? "white " : "black ") + NAMES[s.toLowerCase()]

function createBoard(frame) {
  frame.innerHTML = `
    <div class="bar" role="img" hidden><div class="white"></div><div class="score"></div></div>
    <div class="board" role="grid" aria-label="Chessboard. Use the arrow keys to move around and Enter to pick up or drop a piece."></div>`
  const el = frame.querySelector(".board")
  const view = {
    el, bar: frame.querySelector(".bar"), squares: {}, pieces: {},
    selected: null, drag: null, focus: null, data: null, send: null, seen: null, audio: null,
  }
  for (let r = 0; r < 8; r++) {
    const row = document.createElement("div")
    row.className = "row"
    row.setAttribute("role", "row")
    for (let c = 0; c < 8; c++) {
      const square = document.createElement("div")
      square.setAttribute("role", "gridcell")
      row.append(square)
    }
    el.append(row)
  }
  view.cells = [...el.querySelectorAll(".row > div")]
  view.arrow = document.createElementNS("http://www.w3.org/2000/svg", "svg")
  view.arrow.setAttribute("class", "arrow")
  view.arrow.setAttribute("viewBox", "0 0 8 8")
  view.arrow.setAttribute("aria-hidden", "true")
  view.promotion = document.createElement("div")
  view.promotion.className = "promotion"
  view.promotion.hidden = true
  view.promotion.setAttribute("role", "dialog")
  view.promotion.setAttribute("aria-label", "Choose a piece for your pawn")
  el.append(view.arrow, view.promotion)

  el.onpointerdown = e => pointerDown(view, e)
  el.onpointermove = e => pointerMove(view, e)
  el.onpointerup = e => pointerUp(view, e)
  el.onpointercancel = () => { endDrag(view); paint(view) }
  el.onkeydown = e => keyDown(view, e)
  return view
}

// Screen position of a square as [column, row], counted from the top left.
function place(view, name) {
  const file = name.charCodeAt(0) - 97, rank = Number(name[1]) - 1
  return view.data.flipped ? [7 - file, rank] : [file, 7 - rank]
}
function nameAt(view, col, row) {
  if (col < 0 || col > 7 || row < 0 || row > 7) return null
  const file = view.data.flipped ? 7 - col : col, rank = view.data.flipped ? row : 7 - row
  return String.fromCharCode(97 + file) + (rank + 1)
}
function squareUnder(view, e) {
  const box = view.el.getBoundingClientRect()
  return nameAt(view, Math.floor(((e.clientX - box.left) / box.width) * 8),
    Math.floor(((e.clientY - box.top) / box.height) * 8))
}
function setPosition(view, piece, name) {
  const [col, row] = place(view, name)
  piece.style.transform = `translate(${col * 100}%, ${row * 100}%)`
}
const targets = (view, from) => (view.data.legal[from] || []).map(m => m.slice(0, 2))

function paint(view) {
  const { data, selected } = view
  const open = selected ? targets(view, selected) : []
  view.squares = {}
  view.cells.forEach((cell, i) => {
    const col = i % 8, row = Math.floor(i / 8), name = nameAt(view, col, row)
    const symbol = view.pieces[name]?.dataset.symbol, isLight = (col + row) % 2 === 0
    view.squares[name] = cell
    cell.dataset.square = name
    cell.style.cssText = `left:${col * 12.5}%;top:${row * 12.5}%;` +
      `--color:${isLight ? data.light : data.dark};--ink:${isLight ? "#26382f" : "#ffffff"}`
    cell.className = ["square",
      data.last.includes(name) && "last",
      name === data.check && "check",
      name === selected && "selected",
      data.legal[name] && "movable",
      open.includes(name) && "target",
      symbol && "occupied"].filter(Boolean).join(" ")
    cell.setAttribute("aria-label", name + (symbol ? ", " + pieceName(symbol) : "") +
      (open.includes(name) ? ", legal move" : ""))
    cell.setAttribute("aria-selected", String(name === selected))
    cell.tabIndex = name === (view.focus || nameAt(view, 0, 7)) ? 0 : -1
    cell.innerHTML = (col === 0 ? `<span class="coord rank" aria-hidden="true">${name[1]}</span>` : "") +
      (row === 7 ? `<span class="coord file" aria-hidden="true">${name[0]}</span>` : "")
  })
  for (const [name, piece] of Object.entries(view.pieces)) setPosition(view, piece, name)
  drawArrow(view)
}

function drawArrow(view) {
  const [from, to] = view.data.arrow
  if (!from) { view.arrow.innerHTML = ""; return }
  const [x1, y1] = place(view, from).map(n => n + 0.5), [x2, y2] = place(view, to).map(n => n + 0.5)
  const length = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / length, uy = (y2 - y1) / length
  const bx = x2 - ux * 0.45, by = y2 - uy * 0.45
  view.arrow.innerHTML = `<g fill="#d2573a" stroke="#d2573a" opacity="0.88">
    <line x1="${x1}" y1="${y1}" x2="${bx}" y2="${by}" stroke-width="0.17" stroke-linecap="round"/>
    <polygon stroke="none" points="${x2},${y2} ${bx - uy * 0.25},${by + ux * 0.25} ${bx + uy * 0.25},${by - ux * 0.25}"/></g>`
}

// Reuse pieces that are already on the board, so that they glide to new squares.
function syncPieces(view) {
  const next = {}, spare = { ...view.pieces }, missing = []
  for (const [name, symbol] of Object.entries(view.data.pieces)) {
    if (spare[name]?.dataset.symbol === symbol) { next[name] = spare[name]; delete spare[name] }
    else missing.push([name, symbol])
  }
  for (const [name, symbol] of missing) {
    const old = Object.keys(spare).find(n => spare[n].dataset.symbol === symbol)
    if (old) { next[name] = spare[old]; delete spare[old]; continue }
    const piece = document.createElement("div")
    piece.className = "piece"
    piece.dataset.symbol = symbol
    piece.style.backgroundImage = `url("${view.data.images[symbol]}")`
    view.el.insertBefore(piece, view.arrow)
    next[name] = piece
  }
  Object.values(spare).forEach(piece => piece.remove())
  view.pieces = next
}

function endDrag(view) {
  if (!view.drag) return
  view.pieces[view.drag.from]?.classList.remove("drag")
  view.squares[view.drag.over]?.classList.remove("over")
  view.drag = null
}

function pointerDown(view, e) {
  if (e.button !== 0 || !view.promotion.hidden) return
  const name = squareUnder(view, e)
  if (!name) return
  view.focus = name
  if (view.selected && targets(view, view.selected).includes(name)) return tryMove(view, view.selected, name)
  if (!view.data.legal[name]) { view.selected = null; return paint(view) }
  view.drag = { from: name, x: e.clientX, y: e.clientY, moved: false, again: view.selected === name }
  view.selected = name
  view.el.setPointerCapture(e.pointerId)
  paint(view)
}
function pointerMove(view, e) {
  const drag = view.drag
  if (!drag) return
  if (!drag.moved && Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 5) return
  drag.moved = true
  const box = view.el.getBoundingClientRect(), size = box.width / 8, piece = view.pieces[drag.from]
  piece.classList.add("drag")
  piece.style.transform = `translate(${e.clientX - box.left - size / 2}px, ${e.clientY - box.top - size / 2}px)`
  const over = squareUnder(view, e)
  if (over !== drag.over) {
    view.squares[drag.over]?.classList.remove("over")
    view.squares[over]?.classList.add("over")
    drag.over = over
  }
}
function pointerUp(view, e) {
  const drag = view.drag
  if (!drag) return
  const to = squareUnder(view, e)
  endDrag(view)
  if (drag.moved && targets(view, drag.from).includes(to)) return tryMove(view, drag.from, to)
  if (!drag.moved && drag.again) view.selected = null
  paint(view)
}

function keyDown(view, e) {
  if (!view.promotion.hidden) {
    if (e.key === "Escape") closePromotion(view)
    return
  }
  const steps = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }
  const here = view.focus || nameAt(view, 0, 7)
  if (steps[e.key]) {
    const [col, row] = place(view, here)
    view.focus = nameAt(view, col + steps[e.key][0], row + steps[e.key][1]) || here
  } else if (e.key === "Enter" || e.key === " ") {
    if (view.selected && targets(view, view.selected).includes(here)) {
      e.preventDefault()
      return tryMove(view, view.selected, here)
    }
    view.selected = view.data.legal[here] && view.selected !== here ? here : null
  } else if (e.key === "Escape") {
    view.selected = null
  } else return
  e.preventDefault()
  e.stopPropagation()
  paint(view)
  view.squares[view.focus || here].focus()
}

function closePromotion(view) {
  view.promotion.hidden = true
  view.selected = null
  paint(view)
  view.squares[view.focus]?.focus({ preventScroll: true })
}

function tryMove(view, from, to) {
  const choices = view.data.legal[from].filter(m => m.slice(0, 2) === to)
  if (choices.length === 1) return commit(view, from, choices[0])
  const white = view.pieces[from].dataset.symbol === "P"
  const box = document.createElement("div")
  for (const letter of "qrbn") {
    const symbol = white ? letter.toUpperCase() : letter
    const button = document.createElement("button")
    button.type = "button"
    button.setAttribute("aria-label", "Promote to " + NAMES[letter])
    button.style.backgroundImage = `url("${view.data.images[symbol]}")`
    button.onclick = e => { e.stopPropagation(); view.promotion.hidden = true; commit(view, from, to + letter) }
    box.append(button)
  }
  view.promotion.replaceChildren(box)
  view.promotion.onclick = e => { if (e.target === view.promotion) closePromotion(view) }
  view.promotion.hidden = false
  paint(view)
  box.firstChild.focus({ preventScroll: true })
}

// Show the move at once, then let Python confirm it.
function commit(view, from, rest) {
  const to = rest.slice(0, 2), { id, ply } = view.data
  view.pieces[to]?.remove()
  view.pieces[to] = view.pieces[from]
  delete view.pieces[from]
  view.selected = null
  view.data = { ...view.data, legal: {}, last: [from, to], check: null, arrow: [] }
  paint(view)
  unlockAudio(view)
  view.send("move", { id, ply, uci: from + rest })
}

function unlockAudio(view) {
  const Audio = window.AudioContext || window.webkitAudioContext
  if (Audio) (view.audio ||= new Audio()).resume()
}
function playSound(view, kind) {
  if (!view.audio || view.audio.state !== "running") return
  const notes = { move: [190], capture: [150, 110], check: [440, 590], end: [390, 490, 590] }[kind]
  notes?.forEach((pitch, i) => {
    const start = view.audio.currentTime + i * 0.09, gain = view.audio.createGain()
    const tone = view.audio.createOscillator()
    tone.type = "triangle"
    tone.frequency.setValueAtTime(pitch, start)
    gain.gain.setValueAtTime(0.25, start)
    gain.gain.exponentialRampToValueAtTime(0.001, start + (kind === "end" ? 0.4 : 0.12))
    tone.connect(gain).connect(view.audio.destination)
    tone.start(start)
    tone.stop(start + 0.45)
  })
}

export default function (component) {
  const { data, parentElement, setTriggerValue } = component
  const frame = parentElement.querySelector(".frame")
  if (!frame || !data) return
  let view = boards.get(frame)
  if (!view) boards.set(frame, (view = createBoard(frame)))

  const position = `${data.id}/${data.ply}`, version = `${position}/${data.revision}`
  view.send = setTriggerValue
  if (view.version !== version) {
    endDrag(view)
    view.selected = null
    view.promotion.hidden = true
  }
  view.version = version
  view.data = data
  syncPieces(view)
  paint(view)

  const { bar } = view
  bar.hidden = data.chance == null
  if (!bar.hidden) {
    bar.classList.toggle("flipped", data.flipped)
    bar.setAttribute("aria-label", `Evaluation ${data.score}, White's winning chance ${Math.round(data.chance)} percent`)
    bar.querySelector(".white").style.height = data.chance + "%"
    const score = bar.querySelector(".score"), whiteAhead = data.chance >= 50
    const bottom = whiteAhead !== data.flipped
    score.textContent = data.score
    score.style.cssText = `${bottom ? "bottom" : "top"}:0;color:${whiteAhead ? "#14211c" : "#f4f4ea"}`
  }

  if (view.seen && view.seen !== position && data.sound) playSound(view, data.sound)
  view.seen = position

  return () => { view.audio?.close(); boards.delete(frame) }
}
