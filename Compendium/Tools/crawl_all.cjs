const { chromium } = require('playwright');
const fs = require('fs');
const list = JSON.parse(fs.readFileSync('top100.json','utf8'));
(async () => {
  const b = await chromium.launch();
  const out = fs.existsSync('prompts_raw.json') ? JSON.parse(fs.readFileSync('prompts_raw.json','utf8')) : {};
  for (const pr of list) {
    if (out[pr.rank]) continue;
    const p = await b.newPage({ viewport: { width: 1440, height: 2400 } });
    const bodies = [];
    p.on('response', async r => { if (r.url().includes('/items/v2')) { try { bodies.push(await r.json()); } catch(e){} } });
    let status = 'ok';
    try {
      await p.goto(`https://higgsfield.ai/@${pr.creator}/projects/${pr.slug}`, { waitUntil: 'networkidle', timeout: 60000 });
      await p.waitForTimeout(2500);
    } catch(e) { status = 'err:' + e.message.slice(0,80); }
    out[pr.rank] = { ...pr, status, responses: bodies.length, items: bodies.flatMap(d => d.items || []) };
    fs.writeFileSync('prompts_raw.json', JSON.stringify(out));
    console.log(pr.rank, pr.title, status, bodies.length, out[pr.rank].items.length);
    await p.close();
    await new Promise(r => setTimeout(r, 1500));
  }
  await b.close();
  console.log('DONE');
})();
