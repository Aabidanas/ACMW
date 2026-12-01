import React from 'react';

export default function Icon({name, size = 24, ...props}) {
  const paths = {
    arrow: <path d="M4 12h16m-6-6 6 6-6 6"/>,
    play: <path d="m9 5 11 7-11 7Z"/>,
    moon: <path d="M20.7 13.1A8.8 8.8 0 0 1 10.9 3.3a8.8 8.8 0 1 0 9.8 9.8Z"/>,
    cloud: <path d="M7 18a4 4 0 1 1 .5-8 5.5 5.5 0 0 1 10.7 1.5A3.3 3.3 0 1 1 18 18Z"/>,
    route: <><path d="M7 5h7a4 4 0 0 1 0 8H9a4 4 0 0 0 0 8h8"/><circle cx="6" cy="5" r="2"/><circle cx="18" cy="21" r="2"/></>,
    buildings: <><path d="M3 22V10l7-3v15M10 22V5l7-3v20M17 22V9l4 2v11"/></>,
    sun: <><circle cx="12" cy="12" r="4"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/></>,
    clock: <><circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/></>,
    pin: <><path d="M19 10c0 5-7 12-7 12S5 15 5 10a7 7 0 0 1 14 0Z"/><circle cx="12" cy="10" r="2"/></>,
    swap: <><path d="M8 3v16m-4-4 4 4 4-4M16 21V5m-4 4 4-4 4 4"/></>,
    fit: <><path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/><circle cx="12" cy="12" r="3"/></>,
    chevron: <path d="m6 9 6 6 6-6"/>,
    close: <path d="m6 6 12 12M6 18 18 6"/>,
    compass: <><path d="m12 2 7 19-7-4-7 4Z"/><path d="M12 2v15"/></>,
  };
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>{paths[name] || paths.sun}</svg>;
}
