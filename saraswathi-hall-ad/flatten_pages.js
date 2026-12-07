// Render each booklet page (220 x 290 mm incl. bleed) to a PNG at the given dpi (default 300).
const {chromium}=require('playwright');
(async()=>{
 const dir=process.argv[2], outdir=process.argv[3];
 const b=await chromium.launch();
 for (const [i,off] of [[1,0],[2,-210]]){
  const p=await b.newPage({viewport:{width:832,height:1096},deviceScaleFactor:(+process.argv[4]||300)/96});
  await p.goto('file://'+dir+'/ad.html'); await p.evaluate(()=>document.fonts.ready);
  const css = off===0
   ? '.spread{width:220mm!important;background-position:0 0!important} .page{flex:none!important} .page.right{display:none!important} .left .hero{width:220mm!important}'
   : '.spread{margin-left:'+off+'mm} .page.left{visibility:hidden!important}';
  await p.addStyleTag({content:'html,body{width:220mm!important;height:290mm!important;overflow:hidden!important} '+css});
  await p.waitForTimeout(800);
  await p.screenshot({path:`${outdir}/page${i}.png`,clip:{x:0,y:0,width:220*96/25.4,height:290*96/25.4}});
  await p.close();
 }
 await b.close();})();
