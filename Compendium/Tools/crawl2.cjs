const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 2000 } });
  const pages = {};
  p.on('response', async r => {
    const u = r.url();
    if (u.includes('/project-publications/trending') && u.includes('sort=most_liked')) {
      try { pages[u] = await r.json(); } catch(e) {}
    }
  });
  await p.goto('https://higgsfield.ai/community/projects?sort=most_liked', { waitUntil: 'networkidle', timeout: 60000 }).catch(()=>{});
  await p.waitForTimeout(3000);
  for (let i=0;i<4;i++){ await p.mouse.wheel(0,4000); await p.waitForTimeout(1500); }
  fs.writeFileSync('pages.json', JSON.stringify(pages));
  console.log(Object.keys(pages));
  await b.close();
})();
