// Supervisor update deck, version 2 (18/11/2026, after the supervisor's feedback): flow properties and blood trajectories first,
// no pressure figures, no Spearman correlations; flow-impact videos at the two aneurysm sites embedded.
// Run from this folder: NODE_PATH=<node_modules> PPTX_SKILL=<pptx skill dir> node build_v2.js  -> CoW_Supervisor_Update_v2_20261118.pptx
const pptxgen = require("pptxgenjs"); const sharp = require("sharp"); const path = require("path"); const fs = require("fs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");
const R = path.resolve(__dirname, "../..") + "/";
const J = JSON.parse(fs.readFileSync(R + "results/comparison/flow/site_flow.json"));
const pc = (m, b, k) => (100 * J[m][b][k]).toFixed(0);
const THEME = { name: "CoW update", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1F2A33", lt1: "FFFFFF", dk2: "2E3F4C", lt2: "EEF1F3", accent1: "B5323A", accent2: "0072B2", accent3: "D55E00",
            accent4: "009E73", accent5: "CC79A7", accent6: "6B7A86", hlink: "0072B2", folHlink: "6B7A86" } };
const pres = new pptxgen(); pres.layout = "LAYOUT_WIDE"; pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };
pres.title = "Circle of Willis CFD - supervisor update (flow)"; const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "TITLE", background: { color: "1F2A33" }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.3, w: 11.7, h: 1.4, fontSize: 40, bold: true, color: "FFFFFF" }, text: "" } },
  { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.8, w: 11.7, h: 1.6, fontSize: 18, color: "CFD8DE" }, text: "" } } ] });
pres.defineSlideMaster({ title: "SECTION", background: { color: "2E3F4C" }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.9, w: 11.7, h: 1.2, fontSize: 36, bold: true, color: "FFFFFF" }, text: "" } } ] });
for (const nm of ["FIGURE", "TEXT"])
  pres.defineSlideMaster({ title: nm, background: { color: "FFFFFF" }, slideNumber: { x: 12.5, y: 7.05, fontSize: 10, color: "6B7A86" }, objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.25, w: 12.3, h: 0.75, fontSize: 28, bold: true, color: "1F2A33", valign: "middle" }, text: "" } } ] });

async function fit(file, bx, by, bw, bh) { const m = await sharp(R + file).metadata(); const k = Math.min(bw / m.width, bh / m.height); const w = m.width * k, h = m.height * k; return { x: bx + (bw - w) / 2, y: by + (bh - h) / 2, w, h }; }
async function fig(title, file, sec, caption) {
  const s = pres.addSlide({ masterName: "FIGURE", sectionTitle: sec }); s.addText(title, { placeholder: "title" });
  s.addImage({ path: R + file, ...(await fit(file, 0.5, 1.1, 12.3, caption ? 5.5 : 5.95)), altText: title });
  if (caption) s.addText(caption, { x: 0.5, y: 6.65, w: 11.8, h: 0.4, fontSize: 13, italic: true, color: C.text2, isTextBox: true, margin: 0 });
  return s;
}
async function video(title, mp4, still, sec, notes) {
  const s = pres.addSlide({ masterName: "FIGURE", sectionTitle: sec }); s.addText(title, { placeholder: "title" });
  const box = await fit(still, 0.5, 1.1, 7.2, 6.0);
  s.addMedia({ type: "video", path: R + mp4, ...box, cover: "image/png;base64," + fs.readFileSync(R + still).toString("base64") });
  s.addText(notes.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < notes.length - 1 } })),
    { x: 8.0, y: 1.4, w: 4.8, h: 5.2, fontSize: 15, color: C.text1, valign: "top", isTextBox: true, paraSpaceAfter: 8 });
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
// big-number callouts: [[value, label, colour]]
function stats(title, sec, items, foot) {
  const s = pres.addSlide({ masterName: "TEXT", sectionTitle: sec }); s.addText(title, { placeholder: "title" });
  const n = items.length, g = 0.3, cw = (12.3 - g * (n - 1)) / n;
  items.forEach(([v, lab, col], i) => {
    const x = 0.5 + i * (cw + g);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.4, w: cw, h: 4.3, fill: { color: "EEF1F3" }, line: { color: "EEF1F3" }, rectRadius: 0.08 });
    s.addText(v, { x: x + 0.2, y: 1.7, w: cw - 0.4, h: 1.5, fontSize: 54, bold: true, color: col, align: "center", valign: "middle", margin: 0, isTextBox: true, fontFace: "Cambria" });
    s.addText(lab, { x: x + 0.3, y: 3.35, w: cw - 0.6, h: 2.2, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true });
  });
  if (foot) s.addText(foot, { x: 0.5, y: 6.0, w: 12.3, h: 0.8, fontSize: 13, italic: true, color: C.text2, isTextBox: true, margin: 0 });
}

(async () => {
  const L = "ICA terminus L", M = "MCA bifurcation R";
  pres.addSection({ title: "Intro" });
  const s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Intro" }); s.addText("Circle of Willis CFD: where the blood goes", { placeholder: "title" });
  s.addText("Six models: D1 and D2 with and without the aneurysm, healthy H1 and H2. Steady Carreau flow, rigid wall.\nUpdate after the supervisor's feedback: flow properties and trajectories instead of pressure. 18/11/2026", { placeholder: "body" });
  cards("What changed since the last update", "Intro", [
    ["Flow, not pressure", "Pressure figures and the Spearman correlations are out. The bifurcation ranking now uses geometry, WSS and velocity only.", "B5323A"],
    ["Blood trajectories", "Streamlines from every inlet in all six models: which inlet feeds each territory and each aneurysm site.", "0072B2"],
    ["Flux to the sites", "How much of the inflow passes through each aneurysm site, how much hits the apex and how fast, with and without the aneurysm and in the healthy models.", "D55E00"],
    ["Videos", "ParaView animations of the flow hitting both sites in H1, H2 and the patient models with (A) and without (R) the aneurysm.", "009E73"]], 2);

  const S1 = "Models and flow split"; sect(S1);
  await fig("The six models", "report/CoW_Final_Report_20261116/figures/fig0_models.png", S1);
  await fig("Centrelines of H1", "results/comparison/fig_centrelines_H1_tube-rebuild_mca-split_20261116.png", S1);
  await fig("Centrelines of H2", "results/comparison/fig_centrelines_H2_mca-split_20261116.png", S1);
  await fig("Outflow split per territory", "results/comparison/manuscript/fig_flow_split_20261116.png", S1, "H2's MCA share is low: with 0 Pa outlets the split follows the vessel sizes (see open questions)");

  const S2 = "Where the blood goes"; sect(S2);
  await fig("Streamlines of the six models", "results/comparison/flow/pv/pv_streamlines_all_20261117.png", S2, "Seeded at the three inlets, coloured by speed; same colour range in every model");
  await fig("Streamlines coloured by the inlet they come from", "results/comparison/flow/fig_flow_paths_20261117.png", S2, "Black: paths that pass the aneurysm neck (same stretch of artery in A and R)");
  await fig("Which inlet feeds each territory", "results/comparison/flow/fig_flow_territories_20261117.png", S2, "With and without the aneurysm the split is almost the same; H2's right PCA takes 22\u00A0% of the right ICA flow through the PCom");

  const S3 = "Flow reaching the aneurysm sites"; sect(S3);
  stats("How much of the inflow reaches each site", S3, [
    [pc("D1_R", L, "site_flux_share") + "\u00A0%", `of D1's inflow passes the left ICA end (the D1 site), against ${pc("H1", L, "site_flux_share")}\u00A0% in H1, ${pc("H2", L, "site_flux_share")}\u00A0% in H2 and ${pc("D2_R", L, "site_flux_share")}\u00A0% in D2`, "D55E00"],
    [pc("D2_R", M, "site_flux_share") + "\u00A0%", `of D2's inflow passes the right MCA split (the D2 site), against ${pc("H1", M, "site_flux_share")}\u00A0% in H1, ${pc("H2", M, "site_flux_share")}\u00A0% in H2 and ${pc("D1_R", M, "site_flux_share")}\u00A0% in D1`, "0072B2"],
    [pc("D2_A", M, "site_flux_entering_sac") + "\u00A0%", `of the flow through the D2 site enters the sac; at the D1 site only ${pc("D1_A", L, "site_flux_entering_sac")}\u00A0% does`, "B5323A"]],
    "All of it comes from the same-side ICA. D1's sac lies on the left ICA 11 mm before its end, so this flow also passes the D1 neck. D1's site carries twice the healthy share because D1's basilar inlet takes only 7\u00A0% of the inflow (inlets split by area), so both ICAs carry more.");
  await fig("Flux through the site and onto the apex", "results/comparison/flow/fig_site_flow_20261118.png", S3, "Apex flux = inflow passing within 0.75 mm of the apex point; speed is the flow-weighted speed there");
  await video("Flow at D1's aneurysm (left ICA)", "results/comparison/flow/video/site_flow_d1_20261118.mp4", "results/comparison/flow/video/site_flow_d1_20261118_still.png", S3,
    ["D1's sac sits on the left ICA about 11 mm before its end; H1 and H2 are shown at the ICA end", "Seeds: ParaView point cloud at the aneurysm neck (radius = parent radius), traced both ways; healthy: 2.5 mm before the bifurcation", "A pulse every 25 ms, played 100 times slower; tubes coloured by speed", "With the aneurysm the jet keeps its path; a slow vortex fills the sac"]);
  await video("Flow at D2's aneurysm (right MCA split)", "results/comparison/flow/video/site_flow_d2_20261118.mp4", "results/comparison/flow/video/site_flow_d2_20261118_still.png", S3,
    ["Same seeding and camera for D2 R and D2 A", "With the aneurysm, part of the M1 jet enters the sac at the neck and swirls back", "Without it, the same flow turns into both daughters", "In H1 almost all the flow takes the larger daughter: the second one is about 1 mm wide"]);

  const S4 = "Flow inside the sacs"; sect(S4);
  await fig("Flow inside the sacs, with and without the aneurysm", "results/comparison/flow/pv/pv_sac_all_20261117.png", S4, "D1: one slow vortex fills the dome. D2: a jet enters at the neck and swirls back from the dome");
  await fig("Flow near the neck with and without the aneurysm", "results/comparison/flow/fig_flow_sac_20261117.png", S4, "The D1 sac receives 1.6\u00A0% of the inflow, D2 10.9\u00A0%; time near the neck is up to about 20 times longer with the aneurysm");

  const S5 = "Flow at the wall and at the bifurcations"; sect(S5);
  await fig("Wall shear stress", "results/comparison/manuscript/fig_map_wss_20261116.png", S5);
  await fig("WSS relative to the parent artery", "results/comparison/manuscript/fig_map_wssrel_20261116.png", S5);
  await fig("Near-wall velocity", "results/comparison/manuscript/fig_map_velocity_20261116.png", S5);
  await fig("Geometry, WSS and velocity at the five bifurcations", "results/comparison/manuscript/fig_bifurcation_variables_nopressure_20261118.png", S5);
  await fig("Where the aneurysm sites rank (flow variables only)", "results/comparison/manuscript/fig_site_ranking_flow_20261118.png", S5, "Rank 1 = highest of the five bifurcations of the model; pressures removed, jet speed and velocity ratios added");
  await fig("Bifurcation angle against relative WSS", "results/comparison/cow_map/fig_bifurcation_scatter_20261116.png", S5);

  const S6 = "Open questions"; sect(S6);
  cards("Where we need your help", S6, [
    ["0 Pa at every outlet", "The split follows vessel size only. Outlets about 1 mm wide take 3-4\u00A0% of the flow, and H2's MCA gets 43\u00A0% instead of about 50\u00A0%. This also sets how much flow reaches each site. Resistance or Windkessel outlets, or a Murray-law split?", "B5323A"],
    ["Vessels missing from the meshes", "H1 has no left PCom in its MRA, and D2's ring is also open. H2's right MCA ends in one 1.9 mm outlet. D1's basilar is cut below the tip and carries 7\u00A0% of the inflow. Reconstruct or report?", "D55E00"],
    ["Inflow split by area", "Which inlet feeds a site depends on the inlet flows, which we split by inlet area. Should we use measured ICA/basilar flows from the literature instead?", "0072B2"],
    ["Steady flow and checks", "No pulsatile run (no OSI or residence time in the sac), no mesh-independence study, left/right assigned by position. What is the minimum you expect?", "009E73"]], 2);

  const out = __dirname + "/CoW_Supervisor_Update_v2_20261118.pptx";
  await pres.writeFile({ fileName: out }); await applyTheme(out, THEME); console.log("ok");
})();
