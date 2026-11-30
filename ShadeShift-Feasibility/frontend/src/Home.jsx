import React, {useEffect, useState} from 'react';
import ArchitecturalModel from './ArchitecturalModel.jsx';
import Icon from './Icons.jsx';
import {api} from './api.js';
import {dubaiISO, minutes, routeView, sunRange} from './model.js';

export default function Home({coverage,context,buildings,places,queue,onExplore,onAbout,bootError}) {
  const [minute,setMinute]=useState(720),[response,setResponse]=useState(null);
  const time=`${String(Math.floor(minute/60)).padStart(2,'0')}:${String(minute%60).padStart(2,'0')}`;
  const date='2026-11-30', timestamp=dubaiISO(date,time);
  const origin=places.find(p=>p.id==='place:13950306651'),destination=places.find(p=>p.id==='place:6513845885');
  useEffect(()=>{
    if(!coverage)return;
    const timer=setTimeout(()=>queue.submit('home',async()=>{
      let shadows=null,view=null,shadowError='',routeError='';
      try{shadows=await api(`/api/shadows?${new URLSearchParams({timestamp})}`);}catch(e){shadowError=e.message;}
      if(origin&&destination)try{view=routeView(await api('/api/routes/compare',{origin:origin.coordinate,destination:destination.coordinate,departure:timestamp,max_detour_seconds:120,mode:'screening'}));}catch(e){routeError=e.message;}
      return {timestamp,shadows,view,shadowError,routeError};
    },setResponse,error=>setResponse({timestamp,routeError:error.message})),400);
    return()=>{clearTimeout(timer);queue.invalidate('home');};
  },[timestamp,coverage,origin,destination,queue]);
  const result=response?.timestamp===timestamp?response:null;
  const view=result?.view, shortest=view?.baseline, alternative=view?.alternative;
  const improving=view?.status==='improvement_found';
  const reduction=improving?view.raw.minimum_conditional_sun_reduction_s:null;
  const headline = !result ? <>Comparing routes.<br/><em>At {time}.</em></>
    : result.routeError || !shortest ? <>This sample is<br/><em>unavailable.</em></>
    : improving ? <>{minutes(Math.max(0,alternative.walking_time_s-shortest.walking_time_s))} longer.<br/><em>At least {minutes(reduction)} less sun.</em></>
    : view.status === 'no_improvement' ? <>Keep the shortest.<br/><em>No clear shade gain.</em></>
    : alternative ? <>{minutes(Math.max(0,alternative.walking_time_s-shortest.walking_time_s))} longer.<br/><em>Shade benefit uncertain.</em></>
    : <>Your shortest walk.<br/><em>Exposure stays uncertain.</em></>;
  return <main id="main-content" tabIndex={-1} className="home-page">
    <section className="home-hero" aria-labelledby="home-title">
      <div className="model-stage"><ArchitecturalModel buildings={buildings} context={context} shadows={result?.shadows} view={view}/></div>
      <div className="hero-copy">
        <p className="hero-category">SMART CITIES <span>/</span> URBAN MOBILITY <i/></p>
        <h1 id="home-title">The city changes.<br/>So should<br className="hero-break"/> your route.</h1>
        <p className="hero-description">Climate-aware pedestrian routing using building shadows, sunlight exposure and smarter departure times.</p>
        <div className="hero-actions"><button className="primary-action" onClick={()=>onExplore()}>Explore Routes <Icon name="arrow" size={21}/></button><button className="secondary-action" onClick={onAbout}><Icon name="play" size={19}/> See How It Works</button></div>
        <p className="pilot-caption"><Icon name="pin" size={16}/> Business Bay, Dubai <span>6.57 km² pilot</span></p>
      </div>
      <div className="model-place"><Icon name="pin" size={19}/><span>BUSINESS BAY<small>DUBAI, UAE</small></span></div>
      <div className="hero-insights">
        <section className="sample-comparison" aria-label="Calculated sample journey">
          <div className="sample-topline"><span>CALCULATED SAMPLE</span><span>{time} UAE</span></div>
          <h2>{headline}</h2>
          <p className="sample-places">{origin&&destination?`${origin.name} to ${destination.name}`:'Loading mapped sample locations…'}</p>
          <div className="sample-route"><span className="route-dot amber"/><div><strong>Shortest route</strong><small>Estimated sunlight range</small></div><div><b>{shortest?minutes(shortest.walking_time_s):'—'}</b><small>{shortest?sunRange(shortest):'Calculating…'}</small></div></div>
          <div className="sample-route shade-choice"><span className="route-dot green"/><div><strong>{improving?'Less-sun route':'Evaluated alternative'}</strong><small>Estimated sunlight range</small></div><div><b>{alternative?minutes(alternative.walking_time_s):'—'}</b><small>{alternative?sunRange(alternative):result?'No alternative':'Calculating…'}</small></div></div>
          <p className="sample-truth" role="status">{bootError?`District unavailable: ${bootError}`:!coverage?'Loading the district…':!result?'Calculating this sample at the selected time…':result.routeError|| (improving?'Reduction under model assumptions; access and heights remain unverified.':view?.status==='trade_off_uncertain'?'Sunlight ranges overlap. No clear shade advantage is established.':view?.status==='no_improvement'?'No worthwhile shade improvement established. Keep the shortest route.':'Predicted exposure; some sections may remain unknown.')}</p>
          <button className="text-action" onClick={()=>onExplore({time,date,origin,destination})} disabled={!origin||!destination}>Open this walk <Icon name="arrow" size={17}/></button>
        </section>
      </div>
      <div className="hero-map-controls">
        <section className="home-scrubber" aria-label="Sample journey time"><Icon name="sun" size={29}/><div className="home-time-track"><div className="scrubber-title"><label htmlFor="home-sun-time">Move through the day</label><output htmlFor="home-sun-time">{time} <span>UAE</span></output></div><input id="home-sun-time" type="range" min="360" max="1080" step="15" value={minute} aria-valuetext={`${time} UAE, November 30, 2026`} onChange={e=>setMinute(Number(e.target.value))}/><div className="home-time-ticks"><span>6 AM</span><span>9 AM</span><span>12 PM</span><span>3 PM</span><span>6 PM</span></div></div></section>
      </div>
      <p className="model-caption">Real footprints & supplied heights · architectural view<br/>Unknown heights stay flat. Access remains unverified.</p>
    </section>
    <section className="home-features" id="how-it-works" aria-label="What ShadeShift does">
      <article><Icon name="route" size={42}/><div><h2>Route Optimisation</h2><p>Compare walking time and predicted sunlight on the paths ahead.</p></div></article>
      <article><Icon name="buildings" size={42}/><div><h2>Time-Aware Shadows</h2><p>See how building shadows shift as you move through the day.</p></div></article>
      <article><Icon name="clock" size={42}/><div><h2>A Better Time to Leave</h2><p>Explore departure times around your arrival deadline.</p></div></article>
    </section>
    <section className="urban-impact" id="urban-impact"><div><span className="section-caption">THE BUSINESS BAY PILOT</span><h2>A new perspective<br/>on the everyday walk.</h2></div><div><p>Distance tells part of the story. ShadeShift adds the buildings around you and the sun above you, then follows their shadows through your journey.</p><p>This pilot covers 6.57 km² of mapped Business Bay. Predictions depend on the available building heights and walking network; missing data and uncertain access stay visible.</p><button className="text-action" onClick={()=>onExplore()}>Explore the district <Icon name="arrow" size={20}/></button></div></section>
    <footer className="home-footer"><a className="brand" href="#home">shadeshift.</a><p>The city changes. So should your route.</p><small>© OpenStreetMap contributors · ODbL<br/>GBA, Zhu et al. 2025 · CC BY-NC 4.0 estimated heights</small></footer>
  </main>;
}
