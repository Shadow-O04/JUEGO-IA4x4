const tableroEl = document.getElementById('tablero');
const mensajeEl = document.getElementById('mensaje');
const resetBtn = document.getElementById('resetBtn');
let tablero = typeof initialTablero !== 'undefined' ? initialTablero : Array.from({length:6}, ()=> Array(7).fill(0));
const FILAS = 6, COLUMNAS = 7;
let previoTablero = JSON.parse(JSON.stringify(tablero));

function renderizarTablero(t){
  tableroEl.innerHTML = '';
  for(let c=0;c<COLUMNAS;c++){
    const colDiv = document.createElement('div');
    colDiv.className = 'column';
    colDiv.dataset.col = c;
    for(let r=0;r<FILAS;r++){
      const cell = document.createElement('div');
      cell.className = 'cell';
      if(t[r][c] === 1) cell.classList.add('player');
      if(t[r][c] === 2) cell.classList.add('ai');
      colDiv.appendChild(cell);
    }
    colDiv.addEventListener('mouseenter', ()=> mostrarPrevisualizacion(c));
    colDiv.addEventListener('mouseleave', ()=> limpiarPrevisualizacion());
    colDiv.addEventListener('click', ()=> jugarColumna(c));
    tableroEl.appendChild(colDiv);
  }
}

async function jugarColumna(columna){
  const res = await fetch('/play', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({columna})
  });
  const data = await res.json();
  previoTablero = JSON.parse(JSON.stringify(tablero));
  tablero = data.tablero;
  renderizarTablero(tablero);
  animarDiferencias(previoTablero, tablero);
  if(data.ganador){
    mensajeEl.textContent = data.mensaje || (data.ganador==='ia' ? '¡HAS PERDIDO!' : '¡HAS GANADO!');
    tableroEl.querySelectorAll('.column').forEach(col => {
      const newCol = col.cloneNode(true);
      newCol.replaceWith(newCol);
    });
  } else {
    mensajeEl.textContent = data.mensaje || '';
  }
}

function obtenerSiguienteFilaLocal(col, t){
  for(let r=FILAS-1;r>=0;r--){
    if(t[r][col] === 0) return r;
  }
  return null;
}

function mostrarPrevisualizacion(col){
  limpiarPrevisualizacion();
  const row = obtenerSiguienteFilaLocal(col, tablero);
  if(row === null) return;
  const colDiv = tableroEl.children[col];
  if(!colDiv) return;
  const cell = colDiv.children[row];
  if(cell) cell.classList.add('preview');
}

function limpiarPrevisualizacion(){
  const previews = tableroEl.querySelectorAll('.cell.preview');
  previews.forEach(c=>c.classList.remove('preview'));
}

function animarDiferencias(ant, nuevo){
  for(let r=0;r<FILAS;r++){
    for(let c=0;c<COLUMNAS;c++){
      if(ant[r][c] !== nuevo[r][c]){
        const colDiv = tableroEl.children[c];
        if(!colDiv) continue;
        const cell = colDiv.children[r];
        if(!cell) continue;
        cell.classList.remove('drop-player','drop-ai');
        if(nuevo[r][c] === 1){
          cell.classList.add('drop-player');
        } else if(nuevo[r][c] === 2){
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
  tablero = j.tablero;
  mensajeEl.textContent = '';
  renderizarTablero(tablero);
});

// render inicial
renderizarTablero(tablero);
