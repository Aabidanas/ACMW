import React from 'react';
import {minutes, statusText, sunRange} from './model.js';
import {sunlightPercentages, sunlightShareLabel, assessWalkingTradeoff} from './walk.js';
import Icon from './Icons.jsx';
import WalkPlayback from './WalkPlayback.jsx';

export const sunAssumption = 'Assumed sun exposure where building heights are unknown.';
export const isUnsupportedDaylight = code => code === 'unsupported_low_sun' || code === 'unsupported_cache_boundary';

export default function JourneyResults({view, date, onRouteHover, metricCRS, onWalkFrame, active}) {
  if (!view) return null;
  const {baseline, alternative, status, raw} = view;
  const percentages = sunlightPercentages(baseline, alternative);
  const tradeoff = assessWalkingTradeoff(baseline, alternative, {...raw,status});
  const showReduction = percentages.reduction !== null && Math.abs(percentages.reduction) >= .5
    && !['same_route','no_difference','unavailable','insufficient_data'].includes(tradeoff.decision);
  const extraWalking = baseline && alternative ? Math.max(0,alternative.walking_time_s-baseline.walking_time_s) : 0;
  const message = tradeoff.decision === 'same_route' ? 'Same route — keep the shortest'
    : tradeoff.decision === 'no_difference' ? 'No difference — keep the shortest'
    : tradeoff.decision === 'worthwhile' ? 'Worth the extra walk'
    : tradeoff.decision === 'keep_shortest' ? 'Keep the shortest route'
    : tradeoff.decision === 'insufficient_data' ? 'Shade benefit unclear — keep the shortest'
    : ['no_feasible_arrival','no_feasible_departure'].includes(status) ? statusText(status) : 'No route fits your limits';
  return <section className="results" aria-label="Journey results">
    {baseline && <div className="floating-comparison">
      {[{route:baseline,label:'Shortest route',key:'shortest'}, ...(alternative ? [{route:alternative,label:status === 'improvement_found' ? 'Less-sun route' : 'Evaluated alternative',key:'alternative'}] : [])].map(({route,label,key}) => <div className="comparison-line" key={key}
        tabIndex={0} role="group" aria-label={`${label}: highlight on map`}
        onPointerEnter={event => {if (event.pointerType !== 'touch') onRouteHover?.(key);}}
        onPointerLeave={event => {if (!event.currentTarget.contains(document.activeElement)) onRouteHover?.(null);}}
        onFocus={() => onRouteHover?.(key)}
        onBlur={event => {if (!event.currentTarget.matches(':hover')) onRouteHover?.(null);}}>
        <span className={`comparison-swatch ${key}`}/><strong>{label}</strong><b>{minutes(route.walking_time_s)}</b><span title={route.unmodelled_path_time_s>.001?'Whole-walk sunlight range, including sections with unknown exposure.':undefined}>{sunlightShareLabel(route,percentages[`${key === 'shortest' ? 'baseline' : 'alternative'}Share`])}<small>{sunRange(route)} range</small></span>
      </div>)}
    </div>}
    {showReduction && <div className={`reduction-summary${percentages.reduction < 0 ? ' increased-sun' : ''}`}>
      <span className="reduction-icon"><Icon name="sun" size={25}/></span>
      <p>{extraWalking > 3 ? `+${minutes(extraWalking)}` : 'Same walking time'} for <strong>≈{Math.round(Math.abs(percentages.reduction))}% {percentages.reduction > 0 ? 'less' : 'more'}</strong> estimated direct sunlight.</p>
    </div>}
    <p className="decision-status" role="status" title={tradeoff.confidence === 'low' ? 'Estimated trade-off; low confidence because building heights are unknown.' : 'Decision based on estimated sunlight and walking time.'}>{message}</p>
    <WalkPlayback view={view} metricCRS={metricCRS} onFrame={onWalkFrame} active={active}/>
  </section>;
}
