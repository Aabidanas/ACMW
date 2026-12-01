import React, {useEffect,useState} from 'react';
import {api} from './api.js';
import Icon from './Icons.jsx';
import {clock,dubaiFields} from './model.js';

export default function CurrentConditions(){
  const [data,setData]=useState(null),[loaded,setLoaded]=useState(false);
  useEffect(()=>{
    let active=true;
    const refresh=()=>{
      if(document.hidden)return;
      api('/api/conditions').then(result=>{if(active){setData(result);setLoaded(true);}})
        .catch(()=>{if(active){setData(null);setLoaded(true);}});
    };
    refresh();
    const timer=setInterval(refresh,60*1000);
    const visible=()=>{if(!document.hidden)refresh();};
    document.addEventListener('visibilitychange',visible);
    return()=>{active=false;clearInterval(timer);document.removeEventListener('visibilitychange',visible);};
  },[]);
  const available=data?.status==='available' && data.date===dubaiFields().date;
  const uv=available && Number.isFinite(data.uv_index_max)?data.uv_index_max.toFixed(1):'—';
  const sky=available?data.sky:loaded?'Conditions unavailable':'Loading conditions…';
  const icon=available && !data.is_day?'moon':available && data.cloud_cover_percent>=20?'cloud':'sun';
  const detail=available?`Business Bay forecast for ${data.date}. Current sky: ${data.cloud_cover_percent}% cloud cover, valid ${clock(data.valid_at)} UAE. UV ${uv} is today's forecast maximum, not the current UV level. Independent of map time. Data by Open-Meteo (CC BY 4.0).`
    :'Current forecast could not be loaded. Routing and shadow calculations remain available. Data source: Open-Meteo.';
  return <a className="header-conditions" href="https://open-meteo.com/" target="_blank" rel="noreferrer" title={detail} aria-label={`${sky}. UV max today ${uv}. Forecast by Open-Meteo.`}>
    <Icon name={icon} size={21}/><span><span className="condition-values">{sky}<span className="condition-divider">·</span><strong>UV max {uv}</strong></span><small>Today · Business Bay · Open-Meteo</small></span>
  </a>;
}
