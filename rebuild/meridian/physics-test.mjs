import assert from 'node:assert/strict';
import test from 'node:test';
import {createState,step,selectDirection} from './game/public/physics.mjs';
import {drivingPerformance} from './game/public/drive-modes.mjs';
import {CARS} from './game/public/world-data.mjs';
import {LICENCE_TESTS,beginLicenceTest,tickLicenceTest} from './game/public/driving-licence.mjs';
import {terrainPose} from './game/public/offroad.mjs';
import {shiftManual} from './game/public/transmission.mjs';

const car=id=>CARS.find(c=>c.id===id);
function options(id='starter', mode='city', suspension='stock'){
 const vehicle=car(id);
 const driveProfile=drivingPerformance({...vehicle,suspension},mode);
 return {vehicle,driveProfile,power:driveProfile.power,maxSpeed:driveProfile.maxSpeed};
}
function run(seconds,input,config={},initial={},hz=120){
 const s={...createState(),...initial};
 for(let i=0;i<Math.round(seconds*hz);i++)step(s,typeof input==='function'?input(i/hz,s):input,1/hz,config);
 return s;
}
test('braking and holding downhill, level and uphill',()=>{
 const length=env=>{
  const s=run(10,{brake:true},{...options('bmwm5'),...env},{v:100/3.6});
  assert.equal(Math.abs(s.v),0);
  return 30-s.z;
 };
 const dry=length({}),rain=length({wet:true}),down=length({grade:-.15}),up=length({grade:.15});
 console.log('100–0 km/h metres',{dry,rain,down,up});
 assert.ok(dry>27&&dry<43&&rain>dry&&down>dry&&up<dry);
 for(const grade of [-.15,.15]){
  const held=run(3,{hand:true},{grade,engineEnabled:false});
  assert.equal(held.z,30);
  const released=run(1,{},{grade,engineEnabled:false},held);
  assert.ok(released.v*grade<0);
 }
});
test('coasting in gear, neutral, manual shifting and reverse',()=>{
 const config=options();
 const manual=run(1,{},config,{v:8});
 const neutral=run(1,{},config,{v:8,selector:'N'});
 assert.ok(manual.v<neutral.v&&manual.v>0);
 assert.ok(shiftManual(manual,1,config.driveProfile.gearbox));
 assert.ok(shiftManual(manual,1,config.driveProfile.gearbox));
 const shifted=run(1,{gas:true},config,manual);
 assert.equal(shifted.gear,3);
 assert.equal(selectDirection(shifted,'R'),false);
 const stopped=run(3,{brake:true},config,shifted);
 assert.ok(selectDirection(stopped,'R'));
 assert.ok(run(2,{gas:true},config,stopped).v<0);
});
test('low-speed turns reverse yaw and steer around the rear axle without skidding',()=>{
 const f=run(1,{left:true},options(),{v:3}),r=run(1,{left:true},options(),{v:-3,selector:'R'});
 assert.ok(f.yaw>.25&&r.yaw<-.25);
 assert.ok(f.lateral<0&&r.lateral>0&&Math.abs(f.slip)<.05&&Math.abs(r.slip)<.05);
});
test('wet and loose surfaces limit cornering, brake and throttle share grip',()=>{
 const v={v:22,gear:3};
 const turn=(extra,k={})=>run(1,{left:true,...k},{...options('estate'),...extra},v);
 const dry=turn(),wet=turn({wet:true}),rough=turn({road:false});
 assert.ok(dry.yaw>wet.yaw&&wet.yaw>rough.yaw);
 assert.ok(Math.abs(wet.slip)>Math.abs(dry.slip));
 assert.ok(turn({},{brake:true}).v>run(1,{brake:true},options('estate'),v).v);
 assert.ok(turn({},{gas:true}).v<run(1,{gas:true},options('estate'),v).v);
});
test('traction recovers after sustained handbrake drift at 30/60/120/144 Hz',()=>{
 for(const hz of [30,60,120,144]){
  const drift=run(1,{left:true,hand:true},options('estate'),{v:28,gear:4},hz);
  assert.ok(drift.slip>.2&&Math.hypot(drift.v,drift.lateral)<28);
  const stop=run(6,{left:true,brake:true},options('estate'),drift,hz);
  assert.ok(Math.abs(stop.lateral)<.001&&Math.abs(stop.v)<.001&&Math.abs(stop.roll)<.001);
 }
});
test('position and heading agree across render rates at game physics substep',()=>{
 function render(fps){
  const s={...createState(),v:32,gear:4};
  const config=options('estate');
  for(let frame=0;frame<fps*4;frame++){
   const input={steering:frame<fps?.5:frame<3*fps?-.4:0};
   let dt=1/fps;
   while(dt>0){const h=Math.min(1/120,dt);step(s,input,h,config);dt-=h;}
  }
  return s;
 }
 const ref=render(120);
 for(const fps of [24,30,45,60,90,144,240]){
  const s=render(fps);
  assert.ok(Math.hypot(s.x-ref.x,s.z-ref.z)<.25);
  assert.ok(Math.abs(s.yaw-ref.yaw)<.01);
 }
});
test('sport suspension controls roll, rough terrain increases body travel',()=>{
 const test=(suspension,road)=>run(.9,{left:true},{...options('estate','city',suspension),road},{v:15,gear:2});
 assert.ok(Math.abs(test('sport',true).roll)<Math.abs(test('stock',true).roll));
 const rms=road=>{
  let sum=0;
  run(3,(_,s)=>{sum+=s.heave**2;return {}},{...options('estate'),road},{v:16,gear:3});
  return Math.sqrt(sum/360);
 };
 assert.ok(rms(false)>rms(true)*3);
});
test('wall, cone and garage contacts retain behavior',()=>{
 for(const kind of ['cone','wall','garageWall']){
  const o={x:-4.3,z:24,w:3,d:.25,[kind]:true};
  const s=run(.5,{}, {obstacles:[o]},{v:15});
  assert.equal(s.collisionEvent,1);
  assert.equal(s.collisionNoDamage,kind==='cone');
  if(kind==='cone')assert.ok(o.disabled&&s.v>10);
  else assert.ok(s.z>26&&s.v<=0);
 }
});
for(const t of LICENCE_TESTS)test('licence course '+t.id,()=>{
 const config=options();
 const s={...createState(),x:t.x,z:t.start,selector:t.gear};
 const exam=beginLicenceTest(t,s,config.vehicle);
 for(let i=0;i<120*40&&!exam.result;i++){
  const gap=(t.goal-s.z)*t.dir,brake=!exam.armed||gap<.85;
  const throttle=(!exam.armed&&i>60)||(!brake&&Math.abs(s.v)<2.5);
  const grade=terrainPose(s.x,s.z,s.yaw,config.vehicle).pitch;
  step(s,{brake,throttle:throttle?.65:0},1/120,{...config,grade});
  tickLicenceTest(exam,s,1/120);
 }
 assert.ok(exam.result?.pass,exam.result?.message);
});
test('all catalogue vehicles remain stable across shifts, coasting, skids, wet roads and rough surfaces',()=>{
 for(const vehicle of CARS){
  const env=options(vehicle.id,'sport');
  const s=createState();
  for(let i=0;i<120*12;i++){
   if(i%120===0&&Math.abs(s.v)>6)shiftManual(s,1,env.driveProfile.gearbox);
   step(s,{gas:i<720,hand:i>=720&&i<800,brake:i>980,steering:Math.sin(i/130)*.65},1/120,{...env,road:i<870,wet:i>400});
   for(const key of ['v','x','z','roll','pitch','heave','yaw','slip','rpm'])assert.ok(Number.isFinite(s[key]),vehicle.id+' '+key);
   assert.ok(Math.abs(s.roll)<.22&&Math.abs(s.pitch)<.17&&Math.abs(s.heave)<.09);
  }
 }
 console.log('Vehicles exercised',CARS.length);
});
