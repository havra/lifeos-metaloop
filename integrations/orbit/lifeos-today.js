/* LifeOS "Today" panel for Orbit (appended to static/extensions.js). Calls /lifeos-api/ (nginx -> lab-app.example:8787/api/). */
(() => {
  const API='/lifeos-api';
  const el=(t,c,x)=>{const n=document.createElement(t);if(c)n.className=c;if(x!==undefined)n.textContent=x;return n;};
  let open=false;
  async function post(path,body){const r=await fetch(API+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});if(!r.ok)throw Error('LifeOS '+r.status);return r.json();}
  async function render(){
    document.getElementById('lifeos-today')?.remove();if(!open)return;
    const box=el('section','lifeos-today');box.id='lifeos-today';box.setAttribute('aria-label','LifeOS Today');
    const head=el('div','lifeos-head');head.append(el('h2','','Today'));const close=el('button','orbit-ext-button','Close');close.type='button';close.onclick=()=>{open=false;render();};head.append(close);box.append(head);
    const list=el('ol','lifeos-list');box.append(list);document.body.append(box);
    try{const r=await fetch(API+'/opportunities/today');const d=await r.json();
      head.querySelector('h2').textContent=`Today · ${d.day||''}`;
      if(!(d.opportunities||[]).length)list.append(el('li','orbit-ext-muted','No opportunities yet.'));
      for(const o of d.opportunities||[]){const li=el('li','lifeos-item');li.append(el('strong','',o.title),el('p','orbit-ext-muted',`${o.source} · score ${o.score} · ${o.action||''}`));
        const acts=el('div','lifeos-acts'),msg=el('span','lifeos-msg','');
        for(const [label,status] of [['Accept','accepted'],['Dismiss','dismissed'],['Snooze','snoozed']]){const b=el('button','orbit-ext-button',label);b.type='button';b.onclick=async()=>{try{await post('/feedback',{opportunity_id:o.id,status,person:o.person||''});li.classList.add('lifeos-'+status);msg.textContent=label+'ed'.replace('eed','ed');acts.querySelectorAll('button').forEach(x=>x.disabled=true);}catch(e){msg.textContent=e.message;}};acts.append(b);}
        acts.append(msg);li.append(acts);list.append(li);}
    }catch(e){list.append(el('li','orbit-ext-error','LifeOS unavailable: '+e.message));}
  }
  function launcher(){if(document.getElementById('lifeos-launch'))return;const b=el('button','lifeos-launch','Today');b.id='lifeos-launch';b.type='button';b.title='LifeOS opportunities';b.onclick=()=>{open=!open;render();};document.body.append(b);}
  window.LifeOSToday={open:()=>{open=true;render();},close:()=>{open=false;render();}};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',launcher,{once:true});else launcher();
})();
