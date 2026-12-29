// Rendu des planches : node rendu.js <dossier des données> <dossier three> <specs.json> <dossier de sortie>
const http=require('http'),fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const [data,three,specs,out]=process.argv.slice(2);
const T={'.html':'text/html','.js':'text/javascript','.json':'application/json'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);let f=u==='/'?path.join(__dirname,'page.html'):u.startsWith('/three/')?path.join(three,u.slice(7)):path.join(data,u.slice(6));
  fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(0,async()=>{
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()==='error'&&console.log(m.text()));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ready',null,{timeout:60000});
  for(const s of JSON.parse(fs.readFileSync(specs))){
    try{const t=Date.now(),r=await p.evaluate(s=>window.render(s),s);
      fs.writeFileSync(`${out}/${s.id}.png`,Buffer.from(r.color.split(',')[1],'base64'));fs.writeFileSync(`${out}/${s.id}.id`,Buffer.from(r.id,'base64'));fs.writeFileSync(`${out}/${s.id}.z`,Buffer.from(r.depth,'base64'));
      fs.writeFileSync(`${out}/${s.id}.meta`,JSON.stringify({w:s.w,h:s.h,ids:r.ids,boxes:r.boxes,mm:r.mm,box:r.box}));console.log(s.id,(Date.now()-t)+'ms')}catch(e){console.log('ECHEC',s.id,e.message.split('\n')[0])}
  }
  await b.close();srv.close();});
