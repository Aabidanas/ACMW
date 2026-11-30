import React, {useEffect,useMemo,useRef,useState} from 'react';
import Icon from './Icons.jsx';
import {clock} from './model.js';
import {buildPlayback,playbackFrame,playbackRoute,playbackTime} from './playback.js';

export default function WalkPlayback({view,metricCRS,onFrame,active=true}) {
  const choice=useMemo(()=>playbackRoute(view),[view]);
  const model=useMemo(()=>buildPlayback(choice?.route,metricCRS,view?.routeDeparture),[choice,metricCRS,view]);
  const [open,setOpen]=useState(false),[playing,setPlaying]=useState(false),[elapsed,setElapsed]=useState(0),[speed,setSpeed]=useState(40);
  const [reduced,setReduced]=useState(()=>matchMedia('(prefers-reduced-motion: reduce)').matches);
  const time=useRef(0),callback=useRef(onFrame);
  callback.current=onFrame;
  useEffect(()=>{
    const query=matchMedia('(prefers-reduced-motion: reduce)');
    const change=()=>{setReduced(query.matches);if(query.matches)setPlaying(false);};
    query.addEventListener('change',change);
    return()=>query.removeEventListener('change',change);
  },[]);
  useEffect(()=>{setOpen(false);setPlaying(false);setElapsed(0);time.current=0;callback.current?.(null);return()=>callback.current?.(null);},[model]);
  useEffect(()=>{
    if(!active){setPlaying(false);callback.current?.(null);}
    const hide=()=>{if(document.hidden)setPlaying(false);};
    document.addEventListener('visibilitychange',hide);
    return()=>document.removeEventListener('visibilitychange',hide);
  },[active]);
  useEffect(()=>{
    if(!open || !active || !model)return;
    callback.current?.({...playbackFrame(model,time.current),moving:playing && !reduced});
    if(!playing || reduced || document.hidden)return;
    let id,last=null,published=0;
    function step(now){
      if(last!==null) time.current=Math.min(model.duration,time.current+Math.min(now-last,100)*speed/1000);
      last=now;
      const frame=playbackFrame(model,time.current);
      callback.current?.({...frame,moving:!frame.done});
      if(now-published>=100 || frame.done){setElapsed(time.current);published=now;}
      if(frame.done)setPlaying(false);else id=requestAnimationFrame(step);
    }
    id=requestAnimationFrame(step);
    return()=>cancelAnimationFrame(id);
  },[model,open,active,playing,reduced,speed]);
  if(!model)return null;
  const frame=playbackFrame(model,elapsed);
  const seek=seconds=>{
    time.current=Math.max(0,Math.min(model.duration,seconds));setElapsed(time.current);
    callback.current?.({...playbackFrame(model,time.current),moving:false});
    if(time.current>=model.duration)setPlaying(false);
  };
  const start=()=>{setOpen(true);seek(0);setPlaying(!reduced && !document.hidden);};
  const close=()=>{setPlaying(false);setOpen(false);callback.current?.(null);};
  const status=frame.done?'Walk complete':frame.category==='unknown'?'Unknown exposure'
    : frame.category==='shade'?'Modelled shade':frame.category==='night'?'Night':'Modelled sunlight';
  return <div className="walk-playback">
    {!open ? <button type="button" className="animate-walk" onClick={start}><Icon name="play" size={16}/>Animate walk</button>
      : <div className="walk-controls" aria-label="Walk simulation">
        <div className="walk-heading"><strong>{choice.label}</strong><span>{frame.timestamp?`${clock(frame.timestamp)} UAE`:'Journey time'}</span><button type="button" onClick={close} aria-label="Close walk animation"><Icon name="close" size={14}/></button></div>
        <input type="range" aria-label="Walk progress" aria-valuetext={`${playbackTime(elapsed)} of ${playbackTime(model.duration)}`} min="0" max={model.duration} step="any" value={elapsed} onChange={e=>seek(Number(e.target.value))}/>
        <div className="walk-readout"><span className={`walk-exposure exposure-${frame.category}`} title={frame.heightUnknown?'Building heights are unknown here. Sunlight is assumed in the estimate.':undefined}>{status}</span><span>{playbackTime(elapsed)} / {playbackTime(model.duration)}</span></div>
        <div className="walk-sun-total" title="Predicted exposure along the journey, not live observations. Unknown heights contribute assumed sun.">Est. sun{model.hasUnmodelled?' (partial)':''} {playbackTime(frame.estimatedSun)}<span>{frame.assumed>0?`${playbackTime(frame.assumed)} assumed`:'Simulated exposure'}</span></div>
        <div className="walk-actions">
          {reduced ? <button type="button" onClick={()=>seek(time.current+30)} disabled={frame.done}>Next 30 sec</button>
            : <button type="button" onClick={()=>{if(frame.done)seek(0);setPlaying(!playing);}}>{playing?'Pause':frame.done?'Play again':'Play'}</button>}
          <button type="button" onClick={()=>{seek(0);setPlaying(false);}}>Reset</button>
          {!reduced && <label>Speed<select aria-label="Walk animation speed" value={speed} onChange={e=>setSpeed(Number(e.target.value))}><option value="20">20×</option><option value="40">40×</option><option value="80">80×</option></select></label>}
        </div>
      </div>}
  </div>;
}
