const API_BASE = 'http://localhost:5000/api';

async function fetchChallenges(filters={}){
  const params = new URLSearchParams(filters);
  const res = await fetch(`${API_BASE}/challenges?${params.toString()}`);
  return res.json();
}

async function createChallenge(payload){
  const res = await fetch(`${API_BASE}/challenges`, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  return res.json();
}

async function updateState(id, state){
  const res = await fetch(`${API_BASE}/challenges/${id}/state`,{
    method: 'PUT',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({state})
  });
  return res.json();
}

async function deleteChallenge(id){
  await fetch(`${API_BASE}/challenges/${id}`,{method:'DELETE'});
}

function renderChallenges(list){
  const container = document.getElementById('challenges-list');
  container.innerHTML = '';
  if(!list.length) { container.innerHTML = '<p>No hay retos.</p>'; return; }
  list.forEach(c => {
    const d = document.createElement('div'); d.className = 'challenge';
    d.innerHTML = `
      <h3>${c.title}</h3>
      <p>${c.short_description}</p>
      <div class="meta">Categoria: ${c.category} · Dificultad: ${c.difficulty} · Estado: <b>${c.state}</b></div>
      <div class="buttons">
        <select data-id="${c.id}" class="state-select">
          <option value="pendiente" ${c.state==='pendiente'?'selected':''}>pendiente</option>
          <option value="en proceso" ${c.state==='en proceso'?'selected':''}>en proceso</option>
          <option value="completado" ${c.state==='completado'?'selected':''}>completado</option>
        </select>
        <button data-id="${c.id}" class="btn-delete">Eliminar</button>
      </div>
    `;
    container.appendChild(d);
  });
}

async function loadAndRender(){
  const category = document.getElementById('filter-category').value.trim();
  const difficulty = document.getElementById('filter-difficulty').value;
  const filters = {};
  if(category) filters.category = category;
  if(difficulty) filters.difficulty = difficulty;
  const list = await fetchChallenges(filters);
  renderChallenges(list);
}

document.getElementById('challenge-form').addEventListener('submit', async (e)=>{
  e.preventDefault();
  const f = e.target;
  const payload = {
    title: f.title.value,
    short_description: f.short_description.value,
    category: f.category.value,
    difficulty: f.difficulty.value
  };
  await createChallenge(payload);
  f.reset();
  loadAndRender();
});

document.getElementById('btn-filter').addEventListener('click', ()=>loadAndRender());
document.getElementById('btn-clear').addEventListener('click', ()=>{
  document.getElementById('filter-category').value='';
  document.getElementById('filter-difficulty').value='';
  loadAndRender();
});

document.getElementById('challenges-list').addEventListener('change', async (e)=>{
  if(e.target.classList.contains('state-select')){
    const id = e.target.dataset.id;
    const state = e.target.value;
    await updateState(id, state);
    loadAndRender();
  }
});

document.getElementById('challenges-list').addEventListener('click', async (e)=>{
  if(e.target.classList.contains('btn-delete')){
    if(!confirm('Eliminar reto?')) return;
    const id = e.target.dataset.id;
    await deleteChallenge(id);
    loadAndRender();
  }
});

loadAndRender();
