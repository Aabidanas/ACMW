import React, {useEffect, useRef} from 'react';

// A presentation of actual WGS84 footprints and supplied heights, not a routing map.
export default function ArchitecturalModel({buildings, context, shadows, view}) {
  const canvas = useRef(null);
  useEffect(() => {
    const node = canvas.current;
    function draw() {
      const {width, height} = node.getBoundingClientRect();
      if (!width || !height) return;
      const dpr = Math.min(devicePixelRatio || 1, 2);
      node.width = width * dpr; node.height = height * dpr;
      const ctx = node.getContext('2d'); ctx.scale(dpr,dpr);
      ctx.clearRect(0,0,width,height);
      const scale = Math.min(width / 2850, height / 1900);
      const project = ([lon,lat], z = 0) => {
        const e=(lon-55.2705)*100750, n=(25.1888-lat)*110800;
        return [width*.49+(e*.9-n*.44)*scale,height*.59+(e*.32+n*.64-z*.85)*scale];
      };
      function polygons(geometry) {
        return geometry?.type === 'Polygon' ? [geometry.coordinates] : geometry?.type === 'MultiPolygon' ? geometry.coordinates : [];
      }
      function path(rings, z=0) {
        ctx.beginPath();
        for (const ring of rings) ring.forEach((p,i) => {const [x,y]=project(p,z);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);});
        ctx.closePath();
      }
      for (const f of context?.water.features || []) for(const rings of polygons(f.geometry)) {
        path(rings);ctx.fillStyle='#cbd6c8';ctx.fill('evenodd');ctx.strokeStyle='#b5c5b4';ctx.lineWidth=.6;ctx.stroke();
      }
      for (const f of context?.roads.features || []) {
        const lines=f.geometry.type==='LineString'?[f.geometry.coordinates]:f.geometry.type==='MultiLineString'?f.geometry.coordinates:[];
        for(const line of lines){ctx.beginPath();line.forEach((p,i)=>{const [x,y]=project(p);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);});ctx.strokeStyle='#dfd1bc';ctx.lineWidth=2;ctx.stroke();ctx.strokeStyle='#fff9ef';ctx.lineWidth=1;ctx.stroke();}
      }
      for(const f of shadows?.features || []) if(f.properties.role==='modelled_shade') {
        for(const rings of polygons(f.geometry)){path(rings);ctx.fillStyle='rgba(74,88,53,.20)';ctx.fill('evenodd');}
      }
      const masses=(buildings?.features || []).flatMap(f=>polygons(f.geometry).map(rings=>({rings,h:Number.isFinite(f.properties.height_m)?f.properties.height_m:0,known:f.properties.height_m!=null})))
        .sort((a,b)=>project(a.rings[0][0])[1]-project(b.rings[0][0])[1]);
      for(const {rings,h,known} of masses){
        const ring=rings[0];
        if(h>0)for(let i=1;i<ring.length;i++){
          const a=project(ring[i-1]),b=project(ring[i]),c=project(ring[i],h),d=project(ring[i-1],h);
          ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.lineTo(...c);ctx.lineTo(...d);ctx.closePath();
          ctx.fillStyle=b[0]>a[0]?'#d8c7af':'#e7d9c5';ctx.fill();ctx.strokeStyle='#c7b99f';ctx.lineWidth=.35;ctx.stroke();
        }
        path(rings,h);ctx.fillStyle=known?'#fcf6e9':'#b8b7ae';ctx.fill('evenodd');ctx.strokeStyle=known?'#d0c3ac':'#93988b';ctx.lineWidth=.5;ctx.stroke();
      }
      function route(route,color,dashed=false){
        if(!route?.geometry)return;
        const line=route.geometry.coordinates;
        ctx.beginPath();line.forEach((p,i)=>{const [x,y]=project(p,2);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);});
        ctx.lineCap='round';ctx.lineJoin='round';ctx.strokeStyle='#fcf8f0';ctx.lineWidth=8;ctx.stroke();ctx.strokeStyle=color;ctx.lineWidth=4;ctx.setLineDash(dashed?[5,4]:[]);ctx.stroke();ctx.setLineDash([]);
      }
      route(view?.baseline,'#cb8527',true);route(view?.alternative,'#354f29');
      const line=view?.baseline?.geometry?.coordinates;
      if(line)for(const [index,p] of [line[0],line.at(-1)].entries()){
        const [x,y]=project(p,2);ctx.beginPath();ctx.arc(x,y,9,0,Math.PI*2);ctx.fillStyle='#fcf8f0';ctx.fill();ctx.strokeStyle='#35451f';ctx.lineWidth=3;ctx.stroke();ctx.fillStyle='#35451f';ctx.font='bold 10px Manrope,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(index?'B':'A',x,y);
      }
    }
    const observer=new ResizeObserver(draw);observer.observe(node);draw();
    return()=>observer.disconnect();
  },[buildings,context,shadows,view]);
  return <canvas ref={canvas} className="architectural-model" role="img" aria-label="Architectural view of real Business Bay building footprints and supplied heights. Unknown heights appear flat. Modelled shadows and calculated sample routes are shown when available."/>;
}
