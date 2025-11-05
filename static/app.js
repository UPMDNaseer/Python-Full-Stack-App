const apiBase = "/api";

function $(id){return document.getElementById(id);}

function setToken(token){
  if(token) localStorage.setItem("demo_token", token);
  else localStorage.removeItem("demo_token");
  toggleUI();
}
function getToken(){return localStorage.getItem("demo_token");}

async function api(path, method='GET', body=null){
  const headers = {'Content-Type':'application/json'};
  const token = getToken();
  if(token) headers['Authorization'] = 'Bearer ' + token;
  const res = await fetch(apiBase + path, {method, headers, body: body? JSON.stringify(body): null});
  const data = await res.json().catch(()=>({}));
  if(!res.ok) throw {status: res.status, data};
  return data;
}

async function register(){
  try{
    const u = $('reg_user').value, p=$('reg_pass').value;
    const r = await api('/register','POST',{username:u,password:p});
    alert('Registered. Now login.');
  }catch(e){ alert(JSON.stringify(e)); }
}
async function login(){
  try{
    const u = $('login_user').value, p=$('login_pass').value;
    const r = await api('/login','POST',{username:u,password:p});
    setToken(r.token);
  }catch(e){ alert('Login failed'); }
}
async function logout(){ setToken(null); }

async function createNote(){
  const title=$('note_title').value, content=$('note_content').value;
  await api('/notes','POST',{title,content});
  $('note_title').value=''; $('note_content').value='';
  loadNotes();
}
async function loadNotes(){
  try{
    const notes = await api('/notes','GET');
    const container = $('notes');
    container.innerHTML='';
    notes.forEach(n=>{
      const el = document.createElement('div');
      el.className='note';
      el.innerHTML = `<h3>${n.title||''}</h3><p>${n.content||''}</p>
        <button onclick="edit(${n.id})">Edit</button>
        <button onclick="del(${n.id})">Delete</button>`;
      container.appendChild(el);
    });
  }catch(e){
    console.error(e);
    if(e.status===401) { setToken(null); }
  }
}
async function del(id){
  if(!confirm('Delete?')) return;
  await api('/notes/'+id,'DELETE');
  loadNotes();
}
async function edit(id){
  const notes = await api('/notes','GET');
  const n = notes.find(x=>x.id===id);
  const newTitle = prompt('Title', n.title);
  const newContent = prompt('Content', n.content);
  await api('/notes/'+id,'PUT',{title:newTitle, content:newContent});
  loadNotes();
}

function toggleUI(){
  const token = getToken();
  if(token){
    $('auth').style.display='none';
    $('app').style.display='block';
    loadNotes();
  }else{
    $('auth').style.display='block';
    $('app').style.display='none';
  }
}

// wire buttons
window.addEventListener('DOMContentLoaded', ()=>{
  $('btn_register').onclick = register;
  $('btn_login').onclick = login;
  $('btn_logout').onclick = logout;
  $('btn_create').onclick = createNote;
  toggleUI();
});
