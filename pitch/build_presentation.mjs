// Presentation-skill authoring source. Requires bundled @oai/artifact-tool.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Presentation, PresentationFile, registerPdfFontFace } from '@oai/artifact-tool';

const repo = process.env.SHADESHIFT_REPO || path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.join(repo, 'tmp/presentation-build');
await fs.mkdir(out,{recursive:true});
for (const [family,file,weight] of [['Arial','arial.ttf',400],['Arial','arialbd.ttf',700],['Georgia','georgia.ttf',400],['Georgia','georgiab.ttf',700]]) {
  registerPdfFontFace({family,weight,source:new Uint8Array(await fs.readFile(path.join('C:/Windows/Fonts',file)))});
}
const p = Presentation.create({slideSize:{width:1280,height:720}});
const c = {cream:'#f7f1e7',olive:'#35451f',ink:'#20241d',muted:'#64695d',amber:'#bc7d22'};
function text(s,value,x,y,w,h,size=28,color=c.ink,font='Arial',bold=false){
  const sh=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  sh.text=value;
  sh.text.style={fontSize:size,typeface:font,color,bold,verticalAlignment:'top',wrap:'square',insets:{left:0,right:0,top:0,bottom:0}};
  return sh;
}
function slide(n,title,notes=''){
  const s=p.slides.add();s.background.fill=c.cream;
  text(s,'shadeshift.',64,35,400,45,28,c.olive,'Arial',true);
  text(s,String(n).padStart(2,'0'),1170,38,70,32,18,c.muted);
  if(title)text(s,title,64,114,1152,125,52,c.ink,'Georgia');
  s.speakerNotes.text=notes;return s;
}
let s=slide(1,'','LaunchPad. Smart Cities / Urban Mobility. Aabid Anas owns backend/data/integration. Jay Rana owns frontend.');
text(s,'The city changes.\nSo should your route.',64,203,1130,230,76,c.olive,'Georgia');
text(s,'Walking routes that account for moving building shadows',68,465,1070,80,29,c.muted);
text(s,'LaunchPad',68,625,220,35,22,c.olive,'Arial',true);
text(s,'Aabid Anas and Jay Rana',300,625,720,35,22,c.muted);

s=slide(2,'Sunlight changes the walking decision','Target users: commuters, residents and visitors. Sunlight exposure is a model objective, not a medical safety metric. No measured heat/UV benefit is claimed.');
text(s,'The shortest route can mean\nmore time in direct sunlight.',68,265,1080,140,43,c.olive,'Georgia');
text(s,'Building shade moves throughout the day.\nA useful alternative must also fit the time someone can spare.',68,467,1060,125,30,c.muted);

s=slide(3,'The working map','Actual prototype capture from this project. © OpenStreetMap contributors, ODbL 1.0: https://www.openstreetmap.org/copyright. Supplemental GlobalBuildingAtlas LoD1 heights, CC BY-NC 4.0: https://github.com/zhu-xlab/GlobalBuildingAtlas. The screenshot includes an uncertain model estimate.');
s.images.add({blob:new Uint8Array(await fs.readFile(path.join(repo,'pitch/assets/explorer.jpg'))),contentType:'image/jpeg',alt:'Actual ShadeShift Business Bay route explorer',fit:'contain',position:{left:64,top:225,width:855,height:430}});
text(s,'Pick two places',956,255,265,65,30,c.olive,'Georgia');
text(s,'Set departure time\nand an extra-walk limit',956,351,260,100,25,c.muted);
text(s,'Compare predicted\nsunlight exposure',956,492,260,100,25,c.muted);
text(s,'Map: © OpenStreetMap contributors. Supplemental heights: GlobalBuildingAtlas.',64,678,1140,24,15,c.muted);

s=slide(4,'The calculation behind the map','Sources: ShadeShift-Feasibility/docs/BACKEND_API.md, PARTIAL_EXPOSURE.md and DISTRICT_DATA_REPORT.md. Core analytics: solar geometry, shadow intersections, time-dependent exposure and constrained graph search. No trained ML model or global optimum is claimed.');
const rows=[['01','City geometry','Real footprints, walking graph and height provenance'],['02','Moving shadows','Solar position determines projected building shade'],['03','Timed exposure','Evaluate sunlight as the walker progresses'],['04','Constrained routing','Compare candidates within detour and arrival limits']];
rows.forEach(([n,h,b],i)=>{let y=254+i*99;text(s,n,68,y,65,45,26,c.amber);text(s,h,154,y,365,55,31,c.olive,'Georgia');text(s,b,558,y+4,645,65,26,c.muted);});

s=slide(5,'A real route comparison','Real calculation: 30 November 2026, 12:00 UAE. Origin lon/lat 55.2614374,25.1910917. Destination 55.2668184,25.1927499. Hard detour budget 120 seconds. Evidence: ShadeShift-Feasibility/outputs/reports/judge_audit_light_checks.json. Baseline walking807.500845819s, alternative834.907849459s. Estimated sun501.017105202s versus245.857952935s, a50.928% reduction. Known-model sun38.293550916s versus40.292872951s. Assumed sun from unknown heights462.723554286s versus205.565079984s. Conditional bounds overlap. Backend recommendation is null.');
text(s,'~51%',64,250,420,130,101,c.olive,'Georgia');
text(s,'less estimated sunlight',68,390,415,75,29,c.olive);
text(s,'+0.46 min walking',68,475,430,60,31,c.ink);
text(s,'13.46 min to 13.92 min',68,535,430,45,24,c.muted);
text(s,'Estimated sunlight, minutes',550,225,660,45,24,c.muted);
const chart=s.charts.add('bar',{
 position:{left:535,top:278,width:675,height:275},
 categories:['Shortest','Alternative'],
 series:[{name:'Known-building model',values:[0.638,0.672],fill:c.olive},{name:'Assumed: unknown heights',values:[7.712,3.426],fill:'#e7b46a'}],
 barOptions:{direction:'bar',grouping:'stacked',gapWidth:130,overlap:100},
 hasLegend:true,legend:{position:'bottom',textStyle:{typeface:'Arial',fontSize:18,fill:c.muted}},
 chartFill:c.cream,plotAreaFill:c.cream,
 xAxis:{textStyle:{typeface:'Arial',fontSize:21,fill:c.ink}},
 yAxis:{textStyle:{typeface:'Arial',fontSize:18,fill:c.muted},numberFormatCode:'0.0'},
});
text(s,'Unknown-height assumptions dominate. Bounds overlap, so the backend leaves the recommendation unset.',64,612,1150,77,25,c.amber);

s=slide(6,'A full district pilot','Sources: district report, access-routing report and executed test reports in ShadeShift-Feasibility/outputs/reports/. Python89tests and frontend22tests passed on1December2026; production build passed. Access graph availability improved43/80to71/80on identical named-location pairs. Nine pairs remained disconnected. Prior27-case exposure replay produced20uncertain,2partial shortest fallbacks,5no improvement; no positive reduction established through separated conditional bounds. These are computational checks, not field accuracy validation.');
text(s,'6.57 km²',64,260,560,125,88,c.olive,'Georgia');
text(s,'Business Bay, Dubai',68,400,560,55,31,c.olive);
text(s,'89 Python tests\n22 frontend tests\nProduction build passed',710,265,510,175,32,c.ink);
text(s,'Reliable routing still depends on missing heights, entrances, sidewalks and bridge data. Some journeys remain unsupported.',68,540,1120,102,29,c.muted);

s=slide(7,'Where to walk. When to leave.','Current UI supports fixed-time route comparison and shadow time control. Backend bounded departure optimisation exists but the compact results UI omits its detailed schedule output. Next steps are proposed, not implemented. Sunlight-only scope; weather, wind and dust remain deferred. Team size exception reported by owner. Repository: https://github.com/Aabidanas/hah26-LaunchPad.');
text(s,'Today',68,264,500,55,32,c.olive,'Georgia');
text(s,'Dynamic building shadows\nConstrained route comparisons\nBackend departure search',68,342,535,180,29,c.ink);
text(s,'Next',710,264,500,55,32,c.olive,'Georgia');
text(s,'Verify high-impact data gaps\nSurface departure plans in the UI\nCompare predictions with observations',710,342,510,180,29,c.muted);
text(s,'Aabid Anas  /  Backend and integration\nJay Rana  /  Frontend',68,577,1110,73,25,c.olive);
text(s,'github.com/Aabidanas/hah26-LaunchPad',68,671,1100,28,18,c.muted);

for(let i=0;i<p.slides.items.length;i++){
 const blob=await p.export({slide:p.slides.items[i],format:'png',scale:2});
 await fs.writeFile(path.join(out,`slide-${i+1}.png`),new Uint8Array(await blob.arrayBuffer()));
}
await (await PresentationFile.exportPptx(p)).save(path.join(out,'candidate.pptx'));
console.log('Rendered seven slides at 2x and exported editable presentation.');
// build_pitch.py packages these renders into PDF.
