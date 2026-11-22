// Supervisor update deck: all final figures (title + figure) and the open questions.
// Run from this folder: PPTX_SKILL=<pptx skill dir> node build.js  -> CoW_Supervisor_Update_20261118.pptx
const pptxgen = require("pptxgenjs"); const sharp = require("sharp"); const path = require("path");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");
const R = path.resolve(__dirname, "../..") + "/";
const THEME = { name: "CoW update", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1F2A33", lt1: "FFFFFF", dk2: "2E3F4C", lt2: "EEF1F3", accent1: "B5323A", accent2: "0072B2", accent3: "D55E00",
            accent4: "009E73", accent5: "CC79A7", accent6: "6B7A86", hlink: "0072B2", folHlink: "6B7A86" } };
const pres = new pptxgen(); pres.layout = "LAYOUT_WIDE"; pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };
pres.title = "Circle of Willis CFD - supervisor update"; const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "TITLE", background: { color: "1F2A33" }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.3, w: 11.7, h: 1.4, fontSize: 40, bold: true, color: "FFFFFF" }, text: "" } },
  { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.8, w: 11.7, h: 1.6, fontSize: 18, color: "CFD8DE" }, text: "" } } ] });
pres.defineSlideMaster({ title: "SECTION", background: { color: "2E3F4C" }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.9, w: 11.7, h: 1.2, fontSize: 36, bold: true, color: "FFFFFF" }, text: "" } } ] });
for (const nm of ["FIGURE", "TEXT"])
  pres.defineSlideMaster({ title: nm, background: { color: "FFFFFF" }, slideNumber: { x: 12.5, y: 7.05, fontSize: 10, color: "6B7A86" }, objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.25, w: 12.3, h: 0.75, fontSize: 28, bold: true, color: "1F2A33", valign: "middle" }, text: "" } } ] });

async function fig(title, file, sec, caption) {
  const s = pres.addSlide({ masterName: "FIGURE", sectionTitle: sec }); s.addText(title, { placeholder: "title" });
  const m = await sharp(R + file).metadata(); const bx = 0.5, by = 1.1, bw = 12.3, bh = caption ? 5.5 : 5.95;
  const k = Math.min(bw / m.width, bh / m.height); const w = m.width * k, h = m.height * k;
  s.addImage({ path: R + file, x: bx + (bw - w) / 2, y: by + (bh - h) / 2, w, h, altText: title });
  if (caption) s.addText(caption, { x: 0.5, y: 6.65, w: 11.8, h: 0.4, fontSize: 13, italic: true, color: C.text2, isTextBox: true, margin: 0 });
}
function sect(t) { pres.addSection({ title: t }); const s = pres.addSlide({ masterName: "SECTION", sectionTitle: t }); s.addText(t, { placeholder: "title" }); }
function cards(title, sec, items, cols) {
  const s = pres.addSlide({ masterName: "TEXT", sectionTitle: sec }); s.addText(title, { placeholder: "title" });
  const rows = Math.ceil(items.length / cols), g = 0.3, x0 = 0.5, y0 = 1.25, cw = (12.3 - g * (cols - 1)) / cols, ch = (5.6 - g * (rows - 1)) / rows;
  items.forEach(([hd, tx, col], i) => {
    const x = x0 + (i % cols) * (cw + g), y = y0 + Math.floor(i / cols) * (ch + g);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: cw, h: ch, fill: { color: "EEF1F3" }, line: { color: "EEF1F3" }, rectRadius: 0.08 });
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.25, w: 0.42, h: 0.42, fill: { color: col }, line: { color: col } });
    s.addText(String(i + 1), { x: x + 0.25, y: y + 0.25, w: 0.42, h: 0.42, fontSize: 14, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(hd, { x: x + 0.85, y: y + 0.18, w: cw - 1.05, h: 0.56, fontSize: 18, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    s.addText(tx, { x: x + 0.3, y: y + 0.9, w: cw - 0.6, h: ch - 1.05, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true });
  });
}

(async () => {
  pres.addSection({ title: "Intro" });
  const s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Intro" }); s.addText("Circle of Willis CFD: where we are", { placeholder: "title" });
  s.addText("Six models: D1 and D2 with and without the aneurysm, healthy H1 and H2. Steady Carreau flow, rigid wall.\nUpdate for the supervisor, with the questions where we need help. 18/11/2026", { placeholder: "body" });
  cards("Status in one slide", "Intro", [
    ["Done", "All six models meshed and solved (steady, Carreau, 9.900A0mL/s, 0 Pa outlets). Wall maps, 30 bifurcations measured, final report and manuscript drafted.", "009E73"],
    ["New since last time", "Streamlines of all six models, and the flow inside both sacs with and without the aneurysm (ParaView).", "0072B2"],
    ["Main result", "The aneurysm sites rank high on the declared variables in D2, less clearly in D1. The healthy models show similar patterns, so the signal does not discriminate.", "D55E00"],
    ["Need help with", "Outlet boundary conditions (0 Pa), vessels missing from the meshes, steady vs pulsatile, mesh independence.", "B5323A"]], 2);

  const S1 = "Models and flow split"; sect(S1);
  await fig("The six models", "report/CoW_Final_Report_20261116/figures/fig0_models.png", S1);
  await fig("Centrelines of H1", "results/comparison/fig_centrelines_H1_tube-rebuild_mca-split_20261116.png", S1);
  await fig("Centrelines of H2", "results/comparison/fig_centrelines_H2_mca-split_20261116.png", S1);
  await fig("Outflow split per territory", "results/comparison/manuscript/fig_flow_split_20261116.png", S1, "H2's MCA share is low: with 0 Pa outlets the split follows the vessel sizes (see open questions)");

  const S2 = "Wall maps"; sect(S2);
  await fig("Wall maps of the four ring models", "report/CoW_Final_Report_20261116/figures/fig1_maps.png", S2);
  await fig("Wall shear stress", "results/comparison/manuscript/fig_map_wss_20261116.png", S2);
  await fig("WSS relative to the parent artery", "results/comparison/manuscript/fig_map_wssrel_20261116.png", S2);
  await fig("Near-wall velocity", "results/comparison/manuscript/fig_map_velocity_20261116.png", S2);
  await fig("Wall static pressure", "results/comparison/manuscript/fig_map_pressure_20261116.png", S2);
  await fig("With minus without the aneurysm", "results/comparison/manuscript/fig_map_diff_20261116.png", S2);
  await fig("WSS around the ring: H1 against H2", "results/comparison/fig_wss_ring_compare_h1-h2_mca-split_20261116.png", S2);

  const S3 = "Bifurcations"; sect(S3);
  await fig("Variables at the five bifurcations", "report/CoW_Final_Report_20261116/figures/fig2_bifurcations.png", S3);
  await fig("All bifurcation variables", "results/comparison/manuscript/fig_bifurcation_variables_20261116.png", S3);
  await fig("Where the aneurysm sites rank", "results/comparison/manuscript/fig_site_ranking_20261116.png", S3);
  await fig("Ranking with the declared variables only", "results/comparison/manuscript/fig_site_ranking_declared_H2only_20261116.png", S3);
  await fig("H1 and H2 bifurcations compared", "results/comparison/fig_bifurcation_compare_h1-h2_mca-split_20261116.png", S3);
  await fig("Bifurcation angle against relative WSS", "results/comparison/cow_map/fig_bifurcation_scatter_20261116.png", S3);
  await fig("Relationships between variables", "report/CoW_Final_Report_20261116/figures/fig3_relationships.png", S3);
  await fig("Velocity and pressure along the routes", "results/comparison/manuscript/fig_routes_20261116.png", S3);

  const S4 = "Flow paths and the sac"; sect(S4);
  await fig("Streamlines of the six models", "results/comparison/flow/pv/pv_streamlines_all_20261117.png", S4);
  await fig("Where each inlet's flow goes", "results/comparison/flow/fig_flow_territories_20261117.png", S4, "The split per territory barely changes when the aneurysm is removed");
  await fig("Streamlines coloured by inlet", "results/comparison/flow/fig_flow_paths_20261117.png", S4);
  await fig("Flow inside the sacs, with and without the aneurysm", "results/comparison/flow/pv/pv_sac_all_20261117.png", S4, "D1: one slow vortex fills the dome. D2: a jet enters at the neck and swirls back from the dome");
  await fig("Flow near the neck with and without the aneurysm", "results/comparison/flow/fig_flow_sac_20261117.png", S4, "The D1 sac receives 1.600A0% of the flow, D2 10.900A0%; time near the neck is up to about 20 times longer with the aneurysm");

  const S5 = "Open questions"; sect(S5);
  cards("Where we need your help", S5, [
    ["0 Pa at every outlet", "The split follows vessel size only. Outlets about 1 mm wide take 3-400A0% of the flow, and H2's MCA gets 4300A0% instead of about 5000A0%. Should we use resistance or Windkessel outlets, or a Murray-law split?", "B5323A"],
    ["Vessels missing from the meshes", "H1 has no left PCom in its MRA, and D2's ring is also open. H2's right MCA ends in one 1.9 mm outlet. D1's basilar is cut below the tip and carries 700A0% of the inflow. Reconstruct or report?", "D55E00"],
    ["Steady instead of pulsatile", "We have no OSI, residence time or systolic peaks, and the sac flow is oscillatory. Is one pulsatile run on D1 and D2 worth the time?", "0072B2"],
    ["Checks still missing", "No mesh-independence study. Inlet flows split by area, not measured. Left/right and vessel names assigned by position. What is the minimum you expect?", "009E73"]], 2);
  cards("Questions for the meeting", S5, [
    ["Outlets", "Which outflow condition do you recommend for the final version, and where can we take the resistances from?", "B5323A"],
    ["Missing segments", "Can we compare models whose rings are incomplete, or should we add the missing PCom with diameters from the literature?", "D55E00"],
    ["Scope", "Is the bifurcation ranking enough as the answer, or should the streamline and sac results go into the main text?", "0072B2"]], 3);

  const out = __dirname + "/CoW_Supervisor_Update_20261118.pptx";
  await pres.writeFile({ fileName: out }); await applyTheme(out, THEME); console.log("ok");
})();
