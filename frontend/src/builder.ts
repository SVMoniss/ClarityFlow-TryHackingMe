export const paths = ['index.html','style.css','app.js'] as const
export type Path = string
export type Files = Record<Path,string>
export const blank:Files = {'index.html':'','style.css':'','app.js':''}
export const validPath = (path:string) => /^(?:[a-zA-Z0-9_-]+\/)*[a-zA-Z0-9_-]+\.(?:html|css|js)$/.test(path) && path.length <= 160
export type Blueprint = {pages:string[],components:string[],files:string[]}
export function parseBlueprint(value:unknown):Blueprint {
  if (!value || typeof value !== 'object') throw Error('Invalid blueprint')
  const {pages,components,files} = value as Blueprint
  if (![pages,components,files].every(list=>Array.isArray(list)&&list.length<=64&&list.every(item=>typeof item==='string'&&item.trim()&&item.length<=160))
      || !pages.length || !files.includes('index.html') || files.some(file=>!validPath(file)) || new Set(files).size!==files.length) {
    throw Error('Include at least one page and a unique, valid tree containing index.html')
  }
  return {pages,components,files}
}
export function applyChanges(files:Files, input:unknown):Files {
  if (!input || typeof input !== 'object' || Array.isArray(input)) throw Error('Invalid file changes')
  const next = {...files}
  for (const [key,value] of Object.entries(input)) {
    if (!validPath(key) || typeof value !== 'string' || value.length > 80000) throw Error('Unsupported file or size')
    next[key as Path] = value
  }
  if (Object.keys(next).length > 64 || !next['index.html']?.trim()) throw Error('index.html is empty')
  return next
}
export function documentFor(f:Files,preview:boolean, entry='index.html') {
  const styles = Object.entries(f).filter(([name])=>name.endsWith('.css')).map(([,source])=>source).join('\n')
  const scripts = Object.entries(f).filter(([name])=>name.endsWith('.js'))
  const policy = "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; form-action 'none'; base-uri 'none'"
  const monitor = preview ? `<script>
    (() => {
      const report = (message, file) => parent.postMessage({type:'clarityflow-preview-error', message:String(message).slice(0,1000), file}, '*');
      const locate = (stack) => String(stack || '').match(/clarityflow-source:([\\w./-]+)/)?.[1];
      addEventListener('error', event => {
        if (event.message) report(event.message, locate(event.filename) || locate(event.error?.stack) || document.currentScript?.dataset.file);
      });
      addEventListener('unhandledrejection', event => report(event.reason?.message || event.reason, locate(event.reason?.stack)));
    })();
  </script>` : ''
  return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'+
    (preview ? '<meta http-equiv="Content-Security-Policy" content="'+policy+'">' : '')+
    '<title>Generated application</title><style>'+styles.replace(/<\/style/gi,'<\\/style')+'</style>'+monitor+'</head><body>'+(f[entry]??'')+
    scripts.map(([name,source])=>'<script data-file="'+name+'">'+source.replace(/<\/script/gi,'<\\/script')+(preview?'\n//# sourceURL=clarityflow-source:'+name:'')+'</script>').join('')+'</body></html>'
}
