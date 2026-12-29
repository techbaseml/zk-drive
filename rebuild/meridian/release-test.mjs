import assert from 'node:assert/strict';
import test from 'node:test';
import {engineCharacter,engineFrame} from './game/public/engine-audio.mjs';
import {CARS} from './game/public/world-data.mjs';
import {cycleAtmosphere} from './game/public/day-cycle.mjs';
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
const {pickRelease}=createRequire(import.meta.url)('./app/update.cjs');
test('Engine firing frequency and stopped ignition across catalogue',()=>{
 for(const car of CARS){
  const p=engineCharacter(car);
  for(const rpm of [850,2500,6000]){
   const a=engineFrame(p,{rpm,active:true}),b=engineFrame(p,{rpm,active:false});
   assert.ok(Object.values(a).every(Number.isFinite));assert.equal(b.gain,0);
   if(p.type!=='electric')assert.ok(Math.abs(a.hz-rpm*(p.family==='rotary'?4:p.cyl)/120)<.0001);
  }
 }
});
test('Sun vector, disc and environment through full day in all weather',()=>{
 for(const w of ['Clear','Rain','Fog','Snow'])for(let t=0;t<1440;t++){
  const p=cycleAtmosphere(t/60,w);
  assert.ok(p.solarVector.every(Number.isFinite)&&p.sunDisc>=0&&p.sunDisc<=1);
  if(t<300||t>1140)assert.equal(p.sunDisc,0);
 }
});
test('All five update targets match the desktop updater',()=>{
 const tag_name='v62.0.20';
 for(const [platform,arch,deb,suffix] of [['linux','x64',false,'linux-x64.tar.gz'],['linux','x64',true,'ubuntu-amd64.deb'],['win32','x64',false,'win-x64-Setup.exe'],['darwin','x64',false,'macOS-intel-x64.zip'],['darwin','arm64',false,'macOS-apple-silicon-arm64.zip']]){
  const name='ZK-DRIVE-62.0.20-'+suffix;
  const data=process.env.RELEASE?JSON.parse(readFileSync(process.env.RELEASE)):{tag_name,assets:[{name,digest:'sha256:'+'a'.repeat(64),size:210000000,browser_download_url:'https://github.com/techbaseml/zk-drive/releases/download/'+tag_name+'/'+name}]};
  assert.equal(pickRelease(data,'62.0.19',{platform,arch,deb})?.name,name);
  assert.equal(pickRelease(data,'62.0.20',{platform,arch,deb}),null);
 }
});
