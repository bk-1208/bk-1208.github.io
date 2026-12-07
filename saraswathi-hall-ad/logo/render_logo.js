// Export the logo: PNG on the maroon background, transparent PNG, and a PDF.
const {chromium}=require('playwright');
(async()=>{
 const dir=process.argv[2]; const mm=96/25.4;
 const b=await chromium.launch();
 const p=await b.newPage({viewport:{width:480,height:480},deviceScaleFactor:5});
 await p.goto('file://'+dir+'/logo.html'); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(400);
 await p.screenshot({path:dir+'/SaraswathiHall-Logo-Square-MaroonBG.png'});
 await p.pdf({path:dir+'/SaraswathiHall-Logo-Square-MaroonBG.pdf',preferCSSPageSize:true,printBackground:true});
 await p.goto('file://'+dir+'/logo.html#transparent'); await p.reload(); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(400);
 await p.screenshot({path:dir+'/SaraswathiHall-Logo-Square-Transparent.png',omitBackground:true});
 await b.close();})();
