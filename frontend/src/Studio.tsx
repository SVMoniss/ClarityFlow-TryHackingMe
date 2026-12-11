import {useState,useEffect,useRef} from 'react'
import {applyChanges,blank,documentFor,paths} from './builder'
import type {Files,Path} from './builder'
import App from './App'
import './studio.css'
type Version={request:string,files:Files,plan:string[]}
type Project={id:string,name:string,versions:Version[],files:Files}
const fresh=():Project=>({id:crypto.randomUUID(),name:'Untitled project',versions:[],files:{...blank}})
const sample:Files={'index.html':'<main><small>FIELD NOTES</small><h1>My reading list</h1><form><label>Book title <input required></label><button>Add book</button></form><ul></ul></main>','style.css':'body{font:17px system-ui;background:#f5f0e5;color:#24372e}main{max-width:540px;margin:10vh auto;padding:30px}h1{font:48px Georgia}button,input{padding:10px}button{background:#24372e;color:white}','app.js':"document.querySelector('form').onsubmit=e=>{e.preventDefault();const input=document.querySelector('input');const item=document.createElement('li');item.textContent=input.value;document.querySelector('ul').append(item);input.value=''}"}
export default function Studio(){
 const [projects,setProjects]=useState<Project[]>(()=>{const s=localStorage.getItem('cf.projects.v1');return s?JSON.parse(s):[fresh()]})
 const [id,select]=useState(projects[0].id),[path,setPath]=useState<Path>('index.html'),[request,setRequest]=useState(''),[message,status]=useState(''),[mobile,setMobile]=useState(false),[brief,setBrief]=useState(false),[busy,setBusy]=useState(false)
 const abort=useRef<AbortController|null>(null)
 const project=projects.find(p=>p.id===id)!
 useEffect(()=>{try{localStorage.setItem('cf.projects.v1',JSON.stringify(projects))}catch{status('Browser storage full. Export your changes before closing.')}},[projects])
 const change=(next:Project)=>setProjects(ps=>ps.map(p=>p.id===next.id?next:p))
 function commit(files:Files,label:string,plan:string[]){change({...project,files,versions:[...project.versions,{files,request:label,plan}]});status('Checkpoint saved')}
 async function build(){
   if (!request.trim()||busy)return
   if(!window.confirm('Send this request and current project files to the configured model? Provider usage charges may apply.'))return
   const controller=new AbortController();abort.current=controller;setBusy(true);status('Generating changes…')
   const timer=setTimeout(()=>controller.abort(),65000)
   try{const r=await fetch('/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:request,files:project.files}),signal:controller.signal})
     if(!r.headers.get('content-type')?.includes('application/json'))throw Error('AI requires the local ClarityFlow server. The sample, editor and export work offline.')
     const result=await r.json();if(!r.ok)throw Error(result.error||'Generation failed')
     if(!Array.isArray(result.plan)||!result.plan.every((x:unknown)=>typeof x==='string'))throw Error('Invalid model plan')
     commit(applyChanges(project.files,result.changes),request,result.plan);setRequest('')
   }catch(e){status(e instanceof Error?e.message:'Generation failed')}finally{clearTimeout(timer);setBusy(false)}
 }
 function download(){const url=URL.createObjectURL(new Blob([documentFor(project.files,false)],{type:'text/html'}));const a=document.createElement('a');a.href=url;a.download='application.html';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
 if(brief)return <><button className="return" onClick={()=>setBrief(false)}>← Builder</button><App/></>
 return <main className="studio"><header><strong>ClarityFlow</strong><button onClick={()=>setBrief(true)}>Brief workspace · café demo</button></header>
 <fieldset disabled={busy}><nav><label>Project <select value={id} onChange={e=>{select(e.target.value);status('');setRequest('')}}>{projects.map(p=><option value={p.id} key={p.id}>{p.name}</option>)}</select></label><button onClick={()=>{const p=fresh();setProjects([...projects,p]);select(p.id);status('');setRequest('')}}>New project</button></nav>
 <input className="title" aria-label="Project name" value={project.name} onChange={e=>change({...project,name:e.target.value})}/>
 <div className="panels"><section><h2>Build request</h2><textarea aria-label="Build request" placeholder="Build a reading tracker with a searchable shelf…" value={request} onChange={e=>setRequest(e.target.value)}/><div><button className="primary" disabled={!request.trim()} onClick={build}>Generate changes</button> <button disabled={Object.values(project.files).some(Boolean)} onClick={()=>commit(sample,'Reading list sample',['Add books to a list'])}>Load sample</button></div>
 <h2>Source files</h2><div>{paths.map(p=><button key={p} aria-pressed={p===path} onClick={()=>setPath(p)}>{p}</button>)}</div><textarea className="code" aria-label={path} spellCheck={false} value={project.files[path]} onChange={e=>change({...project,files:{...project.files,[path]:e.target.value}})}/><button onClick={()=>commit(project.files,'Manual checkpoint',[])}>Save checkpoint</button></section>
 <section><div className="bar"><h2>Live preview</h2><button onClick={()=>setMobile(!mobile)}>{mobile?'Desktop width':'Mobile width'}</button><button disabled={!project.files['index.html']} onClick={download}>Export HTML</button></div>{project.files['index.html']?<iframe title="Generated application" sandbox="allow-scripts" style={{width:mobile?'min(375px,100%)':'100%'}} srcDoc={documentFor(project.files,true)}/>:<p className="empty">Generate a project or load the reading list to see it here.</p>}
 <h2>Version history</h2>{project.versions.map((v,i)=><details key={i}><summary>{i+1}. {v.request}</summary><p>{v.plan.join(' · ')}</p>{paths.filter(k=>v.files[k]!== (project.versions[i-1]?.files[k]??'')).map(k=><details key={k}><summary>{k}</summary><pre>{v.files[k]}</pre></details>)}<button onClick={()=>{if(confirm('Restore this version over current edits?'))commit(v.files,'Restored version '+(i+1),v.plan)}}>Restore</button></details>)}</section></div></fieldset>
 <p role="status">{message}</p>{busy&&<button onClick={()=>abort.current?.abort()}>Cancel request</button>}</main>
}
