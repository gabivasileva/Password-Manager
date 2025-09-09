/* ===== helpers for showing modals by id (static demo) ===== */
function displayModal(id){
  const el = document.getElementById(id);
  if (!el) return;
  const m = new bootstrap.Modal(el);
  m.show();
}

/* ===== COPY (email / password) ===== */
document.addEventListener('click', async (e) => {
  // тригър е или [data-copy], или иконка fa-copy
  const btn = e.target.closest('[data-copy]') || (e.target.closest('i.fa-copy') ? e.target.closest('i.fa-copy') : null);
  if (!btn) return;

  const input = btn.closest('.input-group')?.querySelector('input.form-control');
  if (!input) return;

  try {
    await navigator.clipboard.writeText(input.value);
    const old = btn.title || 'Copy';
    btn.title = 'Copied!';
    const icon = btn.querySelector('i') || btn; // ако е самата иконка
    if (icon) {
      const prev = icon.className;
      icon.className = 'fas fa-check';
      setTimeout(() => { icon.className = prev; btn.title = old; }, 1200);
    } else {
      setTimeout(() => { btn.title = old; }, 1200);
    }
  } catch {}
});

/* ===== SHOW/HIDE password ===== */
document.addEventListener('click', (e) => {
  // тригър е или [data-toggle-pass], или иконки fa-eye / fa-eye-slash
  const btn = e.target.closest('[data-toggle-pass]') || e.target.closest('i.fa-eye, i.fa-eye-slash');
  if (!btn) return;

  const input = btn.closest('.input-group')?.querySelector('input.form-control');
  if (!input) return;

  const now = input.type === 'password' ? 'text' : 'password';
  input.type = now;

  const icon = btn.querySelector('i') || btn;
  if (icon) icon.className = now === 'password' ? 'fas fa-eye' : 'fas fa-eye-slash';
});

/* ===== Strength bar (Add modal) ===== */
function scorePassword(pw){
  if(!pw) return {pct:0,label:'Empty'};
  let s=0, L=pw.length;
  if(L>=8) s++; if(L>=12) s++; if(L>=16) s++;
  if(/[a-z]/.test(pw)) s++; if(/[A-Z]/.test(pw)) s++;
  if(/\d/.test(pw)) s++; if(/[^A-Za-z0-9]/.test(pw)) s++;
  if(/password|1234|qwerty|letmein|admin/i.test(pw)) s-=2;
  if(/(.)\1\1\1/.test(pw)) s-=1;
  s=Math.max(0,Math.min(7,s));
  const pct=Math.round(s/7*100);
  let label=pct>=75?'Strong':pct>=50?'Good':pct>=30?'Fair':'Weak';
  return {pct,label};
}
(function(){
  const inp=document.getElementById('new-password');
  const bar=document.getElementById('strength-bar');
  const txt=document.getElementById('strength-text');
  if(inp&&bar&&txt){
    inp.addEventListener('input',()=>{
      const {pct,label}=scorePassword(inp.value);
      bar.style.width=pct+'%'; txt.textContent=label;
    });
  }
})();

/* ===== Generator (Generator modal) ===== */
(function(){
  const len=document.getElementById('gen-length');
  const lenVal=document.getElementById('len-val');
  const out=document.getElementById('gen-output');
  const bar=document.getElementById('gen-strength-bar');
  const txt=document.getElementById('gen-strength-text');

  function generate(){
    const L=parseInt(len?.value||'16',10);
    const sets=[];
    if(document.getElementById('use-lower')?.checked) sets.push('abcdefghijklmnopqrstuvwxyz');
    if(document.getElementById('use-upper')?.checked) sets.push('ABCDEFGHIJKLMNOPQRSTUVWXYZ');
    if(document.getElementById('use-digits')?.checked) sets.push('0123456789');
    if(document.getElementById('use-symbols')?.checked) sets.push('!@#$%^&*()_+-=[]{}|;:,.<>?');
    if(!sets.length) return '';
    const all=sets.join('');
    let pw=sets.map(s=>s[Math.floor(Math.random()*s.length)]).join('');
    for(let i=pw.length;i<L;i++) pw+=all[Math.floor(Math.random()*all.length)];
    return pw.split('').sort(()=>Math.random()-0.5).join('');
  }

  document.getElementById('btn-gen')?.addEventListener('click', ()=>{
    const pw=generate();
    if(!out) return;
    out.value=pw;
    const {pct,label}=scorePassword(pw);
    if(bar) bar.style.width=pct+'%';
    if(txt) txt.textContent=label;
  });

  document.getElementById('btn-copy')?.addEventListener('click', async()=>{
    if(!out?.value) return;
    try { await navigator.clipboard.writeText(out.value); } catch {}
  });

  len?.addEventListener('input',()=>{ if(lenVal) lenVal.textContent=len.value; });
})();

/* ===== Confirm Delete / Edit (demo) ===== */
const deleteModalEl = document.getElementById('confirmDeleteModal');
const editModalEl   = document.getElementById('confirmEditModal');
const deleteModal   = deleteModalEl ? new bootstrap.Modal(deleteModalEl) : null;
const editModal     = editModalEl ? new bootstrap.Modal(editModalEl) : null;

let pendingAction = null;

document.addEventListener('click', (e)=>{
  const del = e.target.closest('[data-action="delete"]');
  const edit= e.target.closest('[data-action="edit"]');

  if (del){
    pendingAction = {type:'delete', name: del.dataset.name || 'this item'};
    const span = document.getElementById('confirmDeleteName');
    if (span) span.textContent = pendingAction.name;
    deleteModal?.show();
  }
  if (edit){
    pendingAction = {type:'edit', name: edit.dataset.name || 'this item'};
    const span = document.getElementById('confirmEditName');
    if (span) span.textContent = pendingAction.name;
    editModal?.show();
  }
});

document.getElementById('confirmDeleteBtn')?.addEventListener('click', ()=>{ deleteModal?.hide(); });
document.getElementById('confirmEditBtn')?.addEventListener('click', ()=>{ editModal?.hide(); });

/* ===== Improve body class on modal show/hide (optional hook) ===== */
document.querySelectorAll('.modal').forEach(m => {
  m.addEventListener('shown.bs.modal', () => document.body.classList.add('modal-opened'));
  m.addEventListener('hidden.bs.modal', () => document.body.classList.remove('modal-opened'));
});

/* ===== Enable Bootstrap tooltips if needed ===== */
(() => {
  const t = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
  t.map(el => new bootstrap.Tooltip(el));
})();
