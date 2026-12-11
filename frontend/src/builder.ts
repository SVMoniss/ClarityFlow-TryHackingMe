export const paths = ['index.html','style.css','app.js'] as const
export type Path = typeof paths[number]
export type Files = Record<Path,string>
export const blank:Files = {'index.html':'','style.css':'','app.js':''}
export function applyChanges(files:Files, input:unknown):Files {
  if (!input || typeof input !== 'object' || Array.isArray(input)) throw Error('Invalid file changes')
  const next = {...files}
  for (const [key,value] of Object.entries(input)) {
    if (!paths.includes(key as Path) || typeof value !== 'string' || value.length > 80000) throw Error('Unsupported file or size')
    next[key as Path] = value
  }
  if (!next['index.html'].trim()) throw Error('index.html is empty')
  return next
}
export function documentFor(f:Files,preview:boolean) {
  const policy = "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; form-action 'none'; base-uri 'none'"
  return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'+
    (preview ? '<meta http-equiv="Content-Security-Policy" content="'+policy+'">' : '')+
    '<title>Generated application</title><style>'+f['style.css'].replace(/<\/style/gi,'<\\/style')+'</style></head><body>'+f['index.html']+
    '<script>'+f['app.js'].replace(/<\/script/gi,'<\\/script')+'</script></body></html>'
}
