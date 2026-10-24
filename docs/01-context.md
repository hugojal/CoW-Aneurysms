# 01 — Context

## Clinical background
- The Circle of Willis (CoW) distributes blood to the brain. Intracranial aneurysms form preferentially at bifurcations of the ICA, MCA, ACA/AComA and basilar artery. AComA aneurysms alone are about 25–35 % of the total (A1, A2 in [04-literature.md](04-literature.md)).
- Haemodynamics, especially wall shear stress (WSS), is linked to wall remodelling and aneurysm initiation.

## Research question
Which CoW bifurcations show haemodynamic conditions associated with a greater susceptibility to aneurysm formation? Which flow and geometric features accompany this?

## Objective
1. Simulate six CoW models (2 healthy, 2 diseased with the aneurysm, the same 2 diseased with the aneurysm removed) with steady CFD.
2. Quantify WSS, pressure, velocity and flow at each bifurcation.
3. Compare bifurcations, and the future aneurysm site against its healthy equivalent, and interpret against the literature (2022–2026).

## Corrections to the original brief
1. **Meng 2014 is in *AJNR*, not *Stroke*.**
2. **Fixed WSS thresholds are dropped.** The 0.4 Pa and 10–15 Pa values were not confirmed in any source, and no 2022+ paper gives a validated cut-off. Bifurcations are compared with each other and with straight arteries instead.
3. **The gap is narrower than stated.** A1 (2023) already compared the four major bifurcations between aneurysm and control patients. What remains is a within-one-anatomy comparison of all CoW bifurcations, which is what this project does.
4. The older papers (Meng 2007, Kulcsár 2011, Alnæs 2007, Malek 1999) are over 4 years old and are background only.

## Design (20/10/2026)
Six models in three states: **H** (healthy, 2 models), **A** (diseased, with the aneurysm, 2 models) and **R** (the same 2 diseased anatomies with the **aneurysm virtually removed**, i.e. the pre-aneurysm estimate). The R models test whether the place where an aneurysm formed already shows a distinct flow signature, and whether the healthy models show the same at the equivalent bifurcations; the A models only describe what the flow does after the aneurysm exists. Full plan: [08-model-matrix-and-aneurysm-removal.md](08-model-matrix-and-aneurysm-removal.md). Studies that use the same design: A1, A11, A12, A13 in [04-literature.md](04-literature.md).

## Scope (kept simple, as in the plan)
Rigid walls, no-slip, laminar, **non-Newtonian (Carreau) blood**, velocity inlets, pressure outlets, steady. Six models from four anatomies: 2 healthy and 2 diseased, the diseased ones with and without the aneurysm ([06-geometries.md](06-geometries.md), [models/README.md](../models/README.md)). Out of scope: fluid–structure interaction, aneurysm growth and rupture.
