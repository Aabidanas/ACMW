# ShadeShift pitch

- [Pitch PDF](ShadeShift-LaunchPad-Pitch.pdf): seven slides in the app's cream and olive palette.
- [Editable presentation](ShadeShift-LaunchPad-Pitch.pptx): text, chart and speaker notes.
- [Speaking notes](SPEAKING_NOTES.md): suggested five-minute delivery and reproducible demo.

`build_presentation.mjs` authors the deck with the Presentations skill's bundled `@oai/artifact-tool`. Run with that runtime and set `SHADESHIFT_REPO` to the checkout. It writes reviewed slide PNGs and a candidate presentation under ignored `tmp/presentation-build/`. `build_pitch.py` then packages the high-resolution slide renders into the PDF using ReportLab. The editable presentation retains the native chart and source data.

The PDF embeds slide images for reliable appearance. Use the editable presentation to change text or chart values. The example shows predicted exposure with overlapping bounds, not a measured shade improvement. Local screenshot assets retain OpenStreetMap and GlobalBuildingAtlas attribution in the slide and notes.
