const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e=>console.log('ERR',e.message));
  await p.goto('file://'+__dirname+'/video.html'); await p.evaluate(()=>window.ready);
  const fps=30, D=await p.evaluate(()=>window.DURATION), N=Math.round(D*fps);
  for (let f=0; f<N; f++) {
    await p.evaluate(t=>render(t), f/fps);
    await p.screenshot({ path: `frames/f${String(f).padStart(5,'0')}.jpg`, type:'jpeg', quality:92 });
    if (f%150===0) console.log(f,'/',N);
  }
  console.log('DONE');
  await b.close();
})();
