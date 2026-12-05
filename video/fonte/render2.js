const { chromium } = require('playwright');
(async () => {
  const v = process.argv[2]==='v', W=v?1080:1920, H=v?1920:1080, dir=v?'fv':'fh';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e=>console.log('ERR',e.message));
  await p.goto('file://'+__dirname+'/video2.html'+(v?'?v=1':'')); await p.evaluate(()=>window.ready);
  const fps=30, N=Math.round(await p.evaluate(()=>window.DURATION)*fps);
  for (let f=0; f<N; f++) {
    await p.evaluate(t=>render(t), f/fps);
    await p.screenshot({ path: `${dir}/f${String(f).padStart(5,'0')}.jpg`, type:'jpeg', quality:92 });
    if (f%150===0) console.log(dir,f,'/',N);
  }
  console.log('DONE',dir); await b.close();
})();
