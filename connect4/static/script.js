const boardEl = document.getElementById('board');
const messageEl = document.getElementById('message');
const resetBtn = document.getElementById('resetBtn');
let board = initialBoard || Array.from({length:6}, ()=> Array(7).fill(0));
const ROWS = 6, COLS = 7;
let prevBoard = JSON.parse(JSON.stringify(board));

function renderBoard(b){
  boardEl.innerHTML = '';
  // create 7 columns, each with 6 cells (top to bottom)
  for(let c=0;c<COLS;c++){
    const colDiv = document.createElement('div');
    colDiv.className = 'column';
    colDiv.dataset.col = c;
    // build cells top->bottom
    for(let r=0;r<ROWS;r++){
      const cell = document.createElement('div');
      cell.className = 'cell';
      if(b[r][c] === 1) cell.classList.add('player');
      if(b[r][c] === 2) cell.classList.add('ai');
      colDiv.appendChild(cell);
    }
    // eventos en la columna: mostrar vista previa y manejar clic
    colDiv.addEventListener('mouseenter', ()=> showPreview(c));
    colDiv.addEventListener('mouseleave', ()=> clearPreview());
    colDiv.addEventListener('click', ()=> playColumn(c));
    boardEl.appendChild(colDiv);
  }
}

async function playColumn(col){
  // enviar la jugada al backend
  const res = await fetch('/play', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({col})
  });
  const data = await res.json();
  // conservar tablero anterior para calcular animaciones
  prevBoard = JSON.parse(JSON.stringify(board));
  board = data.board;
  renderBoard(board);
  // animar las diferencias: encontrar piezas nuevas y añadir clase de caída
  animateDifferences(prevBoard, board);
  if(data.winner){
    messageEl.textContent = data.message || (data.winner==='ai' ? '¡HAS PERDIDO!' : '¡HAS GANADO!');
    // disable further clicks by removing overlay
    // deshabilitar más clics quitando listeners: reemplazar el contenido del tablero
    boardEl.querySelectorAll('.column').forEach(col => {
      const newCol = col.cloneNode(true);
      newCol.replaceWith(newCol);
    });
  } else {
    messageEl.textContent = data.message || '';
  }
}

function getNextOpenRowLocal(col, b){
  for(let r=ROWS-1;r>=0;r--){
    if(b[r][col] === 0) return r;
  }
  return null;
}

function showPreview(col){
  // mostrar una previsualización en la celda donde la ficha quedaría
  clearPreview();
  const row = getNextOpenRowLocal(col, board);
  if(row === null) return;
  const colDiv = boardEl.children[col];
  if(!colDiv) return;
  const cell = colDiv.children[row];
  if(cell) cell.classList.add('preview');
}

function clearPreview(){
  const previews = boardEl.querySelectorAll('.cell.preview');
  previews.forEach(c=>c.classList.remove('preview'));
}

function animateDifferences(oldB, newB){
  // recorrer y animar celdas que cambiaron entre oldB y newB
  for(let r=0;r<ROWS;r++){
    for(let c=0;c<COLS;c++){
      if(oldB[r][c] !== newB[r][c]){
        const colDiv = boardEl.children[c];
        if(!colDiv) continue;
        const cell = colDiv.children[r];
        if(!cell) continue;
        cell.classList.remove('drop-player','drop-ai');
        if(newB[r][c] === 1){
          cell.classList.add('drop-player');
        } else if(newB[r][c] === 2){
          cell.classList.add('drop-ai');
        }
        setTimeout(()=>{ cell.classList.remove('drop-player','drop-ai'); }, 400);
      }
    }
  }
}

resetBtn.addEventListener('click', async ()=>{
  const res = await fetch('/reset', {method:'POST'});
  const j = await res.json();
  board = j.board;
  messageEl.textContent = '';
  renderBoard(board);
});

// initial render
renderBoard(board);
