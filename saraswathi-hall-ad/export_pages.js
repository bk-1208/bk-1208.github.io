const {chromium}=require('playwright');
(async()=>{
 const dir=process.argv[2], outdir=process.argv[3];
 const b=await chromium.launch();
 for (const [i,off] of [[1,0],[2,-210]]){
  const p=await b.newPage({viewport:{width:832,height:1096}});
  await p.goto('file://'+dir+'/ad.html'); await p.evaluate(()=>document.fonts.ready);
  await p.addStyleTag({content:`@page{size:220mm 290mm;margin:0} html,body{width:220mm!important;height:290mm!important;overflow:hidden!important} ${off===0?'.spread{width:220mm!important;background-position:0 0!important} .page{flex:none!important} .page.right{display:none!important} .left .hero{width:220mm!important}':'.spread{margin-left:'+off+'mm} .page.left{visibility:hidden!important}'}`});
  await p.waitForTimeout(500);
  await p.pdf({path:`${outdir}/p${i}.pdf`,preferCSSPageSize:true,printBackground:true});
  await p.close();
 }
 await b.close();})();
