import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import assert from 'node:assert/strict';

const root=path.dirname(fileURLToPath(import.meta.url));
const require=createRequire(process.env.PLAYWRIGHT_MODULE_PATH || import.meta.url);
const {chromium}=require('playwright');
const executable=['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p=>fs.existsSync(p));
console.log('Launching browser checks');
const browser=await chromium.launch({headless:true,timeout:15000,...(executable?{executablePath:executable}:{})});
const checks=[],errors=[];
const check=(condition,label)=>{assert.ok(condition,label);checks.push(label);};
const out=path.join(root,'output');
fs.mkdirSync(out,{recursive:true});
const context=await browser.newContext({viewport:{width:1280,height:1050},acceptDownloads:true});
const page=await context.newPage();
page.on('pageerror',e=>errors.push(e.message));
try{
  const showcaseFiles=['index.html','viewer.html',...['output/index.html','output/AeroMath_Showcase.html'].filter(name=>fs.existsSync(path.join(root,name)))];
  for(const name of showcaseFiles){
    console.log('Checking',name);
    await page.goto(pathToFileURL(path.join(root,name)).href);
    await page.locator('#runs .run').first().waitFor({timeout:10000});
    check(await page.locator('#runs .run').count()===6,name+': all six demos load');
    check(await page.locator('#run-title').innerText()==='Gentle flapping',name+': first experiment is selected');
    check(await page.locator('#startup').count()===0,name+': startup completed');
  }
  await page.locator('#play').click();
  await page.waitForFunction(()=>window.aeromathState().time>.2,{},{timeout:5000});
  await page.locator('#play').click();
  check((await page.evaluate(()=>window.aeromathState())).time>0,'Play advances calculated simulation time');
  check(!(await page.evaluate(()=>window.aeromathState())).playing,'Pause stops playback');
  await page.locator('#runs .run').nth(1).click();
  check(await page.locator('#angle').innerText()==='35.0','Release demo starts at 35 degrees');
  await page.locator('#timeline').press('End');
  check(Math.abs(Number(await page.locator('#angle').innerText()))<.2,'Scrubbing shows the decayed release result');
  for(let i=0;i<6;i++){
    await page.locator('#runs .run').nth(i).click();
    check((await page.evaluate(()=>window.aeromathState())).selected===i,'Demo '+(i+1)+' can be selected');
  }
  await page.locator('[data-plot="phase"]').click();
  check((await page.locator('#plot .ytitle').textContent()).includes('Angular speed'),'Phase graph has the correct units');
  await page.locator('[data-plot="speed"]').click();
  check((await page.locator('#plot .xtitle').textContent()).includes('Time'),'Speed graph uses time');
  await page.locator('[data-plot="angle"]').click();
  await page.locator('#open-guide').click();
  check(await page.locator('#create-guide').getAttribute('open')!==null,'Create your own motion guide opens');
  check((await page.locator('#create-guide').innerText()).includes('0.18 to 0.40'),'Guide includes a concrete editable experiment');
  await page.locator('#try-release').click();
  check(await page.locator('#run-title').innerText()==='Release & decay','Guide button loads a working release demo');
  const settingsPromise=page.waitForEvent('download',{timeout:5000});
  await page.locator('#json').click();
  const settings=await settingsPromise;const settingsPath=await settings.path();
  check(JSON.parse(fs.readFileSync(settingsPath,'utf8')).parameters.mode==='free','Browser settings download matches the selected experiment');
  const csvPromise=page.waitForEvent('download',{timeout:5000});await page.locator('#csv').click();
  const csv=await csvPromise;const rows=fs.readFileSync(await csv.path(),'utf8').trim().split(/\r?\n/);
  check(rows.length===1922&&rows[1].split(',')[1]==='35','Browser CSV contains the selected run and every sample');
  await page.locator('#runs .run').first().click();await page.locator('#timeline').press('End');
  await page.screenshot({path:path.join(out,'AeroMath_Desktop.png'),fullPage:true});
  await page.setViewportSize({width:390,height:844});
  await page.waitForFunction(()=>document.documentElement.scrollWidth<=window.innerWidth,{}, {timeout:5000});
  check(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'390px layout has no horizontal overflow');
  await page.screenshot({path:path.join(out,'AeroMath_Mobile.png'),fullPage:true});
  await context.setOffline(true);await page.reload();
  check(await page.locator('#runs .run').count()===6,'Offline reload retains all six experiments');
  check(errors.length===0,'No uncaught browser errors during the working flows');
  if(fs.existsSync(path.join(out,'Notebook_Output_Preview.html'))){
    await context.setOffline(false);await page.goto(pathToFileURL(path.join(out,'Notebook_Output_Preview.html')).href);
    const frame=page.frameLocator('iframe');
    await frame.locator('#runs .run').first().waitFor({timeout:10000});
    check(await frame.locator('#runs .run').count()===6,'Saved notebook iframe includes six working demos');
  }
  const noScript=await browser.newContext({javaScriptEnabled:false});const blocked=await noScript.newPage();
  await blocked.goto(pathToFileURL(path.join(root,'index.html')).href);
  check(await blocked.locator('#startup').isVisible(),'Blocked scripts show browser-opening guidance');
  await noScript.close();
  const report={checks:checks.length,passed:checks,errors};
  fs.writeFileSync(path.join(out,'browser-validation.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify({checks:checks.length,errors},null,2));
}finally{await browser.close();}
