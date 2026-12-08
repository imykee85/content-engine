const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 2000 } });
  const calls = [];
  p.on('response', r => { const u = r.url(); if (u.includes('fnf-api-gw')) calls.push(r.status()+' '+u.slice(0,200)); });
  await p.goto('https://higgsfield.ai/community/projects?sort=most_liked', { waitUntil: 'networkidle', timeout: 60000 }).catch(e=>console.log('goto',e.message));
  await p.waitForTimeout(4000);
  console.log(await p.title());
  console.log(calls.join('\n'));
  await p.screenshot({ path: 'crawl1.png' });
  const txt = await p.evaluate(() => document.body.innerText.slice(0, 1500));
  console.log(txt);
  await b.close();
})();
