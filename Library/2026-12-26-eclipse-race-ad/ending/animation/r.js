const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:924,height:1746}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+__dirname+'/a.html');await p.evaluate(()=>ready());
 const stills=process.argv[2];
 if(stills){for(const t of stills.split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`s${t}.jpg`,quality:80,type:'jpeg'})}await b.close();return}
 const F=30,N=9*F,K=16, fast=t=>(t>1.5&&t<2.85)||(t>3.6&&t<4.15)||(t>7.1&&t<7.75);
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(F*K),'-i','-','-vf',`tmix=frames=${K},select='eq(mod(n\\,${K})\\,${K-1})',setpts=N/${F}/TB`,'-r',String(F),'-c:v','libx264','-pix_fmt','yuv420p','-crf','20','out.mp4'],{stdio:['pipe','inherit','inherit']});
 const put=async j=>{if(!ff.stdin.write(j))await new Promise(r=>ff.stdin.once('drain',r))};
 for(let i=0;i<N;i++){const t=i/F;let j;for(let k=0;k<K;k++){if(k==0||fast(t)){await p.evaluate(t=>seek(t),t+k/K*.55/F);j=await p.screenshot({type:'jpeg',quality:94})}await put(j)}}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done')})();
