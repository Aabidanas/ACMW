# ShadeShift

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

People planning pedestrian journeys in Business Bay, Dubai; the immediate demonstration audience is the hackathon judges. Desktop projector presentation is primary, with usable laptop, tablet and mobile layouts.

## Product Purpose

Compare mapped walking routes and departure times using predicted sunlight exposure as well as walking time. Beyond the shortest route

## Positioning

Real building footprints, sourced heights and sun position feed time-dependent shadows and constrained route/departure comparisons. The product considers where and when to walk.

## Operating Context

Full mapped Business Bay pilot, approximately 6.57 km². React, Leaflet and Vite frontend; existing single-worker FastAPI backend, cached district assets and real uncertainty-aware calculations. See CONTEXT.md and ShadeShift-Feasibility/docs/BACKEND_API.md for authoritative engineering detail.

## Capabilities and Constraints

Origin/destination search and map picking, current-location detection, shadow-time preview, shortest/alternative route comparison, detour budget, arrive-by planning, exposure fingerprints and data provenance. Sunlight-only scope reconfirmed by the owner for this redesign. Weather, wind, air quality and dust are deferred. No fabricated weather values, route benefits, connections or building heights. Keep null recommendations, unknown exposure, partial results and unsupported conditions visible. Actual entrance access and sidewalk alignment remain unverified.

## Brand Commitments

Name shadeshift.; tagline supplied above. Owner supplied a warm architectural Dubai reference and explicitly chose to build directly from it. Factual copy must remain plain and credible. No browser chrome in the website. Preserve geographic attribution.

## Evidence on Hand

Existing geographic data, API reports and executed tests under ShadeShift-Feasibility/. The reference image is aesthetic authority, not evidence of its numerical sunlight statistics. No field-validated improvement or medical safety claim. Owner requests background browser QA and concise output.

## Product Principles

- Keep the real map and calculations central to the explorer.
- Distinguish modelled shade, assumed sunlight and unmodelled exposure.
- Make building-to-path gaps explicit.
- Preserve user choices and recover from unavailable requests.

## Accessibility & Inclusion

Keyboard-accessible forms, visible focus, readable controls, responsive layouts and reduced-motion support are required by the brief.

Owner-approved scope addition (December1): a small explorer-header UV/cloud-cover forecast badge for today in Business Bay. This is informational context only and independent of route/shadow computations and selected map time. Wind, dust and air-quality features remain deferred.
