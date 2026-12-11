import test from 'node:test'
import assert from 'node:assert/strict'
import {applyChanges,blank,documentFor} from '../frontend/src/builder.ts'
test('targeted patch preserves other sources',()=>{
 const files={...blank,'index.html':'<h1>Hello</h1>'}
 assert.deepEqual(applyChanges(files,{'app.js':'run()'}),{...files,'app.js':'run()'})
})
test('rejects invalid paths and empty entry',()=>{
 for(const patch of [{'../secret':'x'},{'app.js':5},{}]) assert.throws(()=>applyChanges(blank,patch))
})
test('preview has restrictive policy and export contains executable source',()=>{
 const f={...blank,'index.html':'<main>Hello</main>','app.js':'const end="</script>"'}
 assert.match(documentFor(f,true),/default-src 'none'/)
 assert.match(documentFor(f,false),/<main>Hello<\/main>/)
 assert.equal(documentFor(f,false).match(/<\/script>/g).length,1)
})
