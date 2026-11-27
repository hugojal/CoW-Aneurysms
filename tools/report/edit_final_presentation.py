"""Rebuild slides 10-13 of the final presentation with figures instead of numbers (27/11/2026).

Usage: python tools/report/edit_final_presentation.py <input.pptx> <output.pptx>
 slides 10, 11, 12: left card = 3D wall WSS at the site in four models (one shared 0-16 Pa bar), right card = rank of the site
                    within each model (heatmap); number cards removed; no "11 mm" statement.
 slide 13:          the trajectory text card is replaced by the neck-inflow plot (which inlet feeds the aneurysm neck).
 slide 9 caption and slide 16 notes: the "11 mm" proxy wording removed.
Figures: results/comparison/final_presentation/ (tools/postproc/final_presentation_figures.py). Shape ids are those of the
Google-Slides export of 27/11/2026; the script stops if a shape it expects is missing.
"""
import sys, copy
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor

REPO = Path(__file__).resolve().parents[2]; FIG = REPO / "results/comparison/final_presentation"
src, dst = sys.argv[1], sys.argv[2]
P = Presentation(src)


def shapes(slide):
    return {sh.shape_id: sh for sh in slide.shapes}


def set_text(sh, text):
    """replace the text but keep the formatting of the first run"""
    tf = sh.text_frame; p0 = tf.paragraphs[0]
    r0 = p0.runs[0] if p0.runs else p0.add_run()
    r0.text = text
    for r in p0.runs[1:]: r._r.getparent().remove(r._r)
    for p in tf.paragraphs[1:]: p._p.getparent().remove(p._p)


def place(sh, x, y, w, h):
    sh.left, sh.top, sh.width, sh.height = Pt(x), Pt(y), Pt(w), Pt(h)


def delete(sl, ids):
    S = shapes(sl)
    for i in ids:
        assert i in S, f"shape {i} missing"
        el = S[i]._element; el.getparent().remove(el)


def white(sh):
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def label_colour(sh, rgb):
    for p in sh.text_frame.paragraphs:
        for r in p.runs: r.font.color.rgb = rgb


TEAL = RGBColor(0x17, 0x6C, 0x73)


def two_cards(sl, card_l, lab_l, card_r, lab_r, txt_l, txt_r, img_l, img_r):
    S = shapes(sl)
    place(S[card_l], 49, 145, 392, 345); place(S[card_r], 456, 145, 450, 345)
    white(S[card_l]); white(S[card_r])
    place(S[lab_l], 66, 154, 360, 18.7); place(S[lab_r], 473, 154, 420, 18.7)
    set_text(S[lab_l], txt_l); set_text(S[lab_r], txt_r); label_colour(S[lab_r], TEAL)
    sl.shapes.add_picture(str(FIG / img_l), Pt(59), Pt(178), Pt(372), Pt(300))
    sl.shapes.add_picture(str(FIG / img_r), Pt(466), Pt(178), Pt(430), Pt(300))


def one_card(sl, card, lab, other_card, other_lab, txt, img):
    """one full-width card with one figure (v2 layouts, 27/11/2026)"""
    S = shapes(sl)
    place(S[card], 49, 145, 857, 345); white(S[card])
    place(S[lab], 66, 154, 820, 18.7); set_text(S[lab], txt)
    for i in (other_card, other_lab):
        el = S[i]._element; el.getparent().remove(el)
    sl.shapes.add_picture(str(FIG / img), Pt(59), Pt(176), Pt(837), Pt(306))


def notes(sl, text):
    sl.notes_slide.notes_text_frame.text = text


s9, s10, s11, s12, s13, s16 = (P.slides[i - 1] for i in (9, 10, 11, 12, 13, 16))

# ---- slide 9: caption without the proxy wording
cap = [sh for sh in s9.shapes if sh.has_text_frame and sh.text_frame.text.startswith("Figure 6:")]
assert cap; set_text(cap[0], "Figure 6: Whole-CoW WSS maps on a shared 0–16 Pa scale. Red circles mark the aneurysm locations in D1 and D2.")

# ---- slide 10: D2 site
S = shapes(s10)
set_text(S[238], "D2: the right MCA split is loaded in every model")
set_text(S[239], "Within each model it ranks first for WSS and apex speed – with or without the aneurysm, and in both healthy controls.")
delete(s10, list(range(244, 260)) + list(range(262, 268)))
one_card(s10, 242, 243, 260, 261, "WSS ON THE WALL AT THE RIGHT MCA SPLIT · RANK OF THE SITE IN ITS OWN MODEL (1 = HIGHEST OF 5)", "slide10_spotlight.png")
notes(s10, "~50 s. Left: WSS on the 3D wall at the right MCA split, same 0–16 Pa scale in all four. Point to the bright band on the daughters next to the apex. "
           "Right: each cell ranks this bifurcation among the five of its own model (1 = highest), so models are not compared on absolute values. "
           "It ranks 1 for WSS and apex speed in D2 with and without the aneurysm, and also in H1 and H2: a loaded site, but not specific to the aneurysm.")

# ---- slide 11: D1 site
S = shapes(s11)
set_text(S[274], "D1: the left ICA site is not a WSS hotspot")
set_text(S[275], "Within each model the left ICA end ranks low for WSS – in D1 with and without the aneurysm, and in the healthy controls.")
delete(s11, list(range(280, 298)) + [300, 301, 302])
one_card(s11, 278, 279, 298, 299, "WSS ON THE WALL AT THE LEFT ICA · WHERE THE SITE RANKS IN EACH MODEL", "slide11_ladder.png")
notes(s11, "~45 s. Left: WSS on the 3D wall of the left ICA (healthy: ICA end; D1: around the aneurysm), same 0–16 Pa scale. "
           "The D1 sac itself is low-WSS (pale), the parent artery carries the load. Right: within each model the left ICA end ranks 4–5 of 5 for WSS, "
           "in D1 as in H1 and H2. So this site is not a WSS maximum in any model.")

# ---- slide 12: A vs R
S = shapes(s12)
set_text(S[309], "Virtual removal barely changes how each site ranks")
set_text(S[310], "WSS at the site moves by about 1 Pa or less, in opposite directions in D1 and D2; its WSS and speed ranks do not change.")
delete(s12, [316, 317, 318, 319, 320, 322, 323, 324, 325, 326, 327, 328])
one_card(s12, 313, 315, 314, 321, "WITH AND WITHOUT THE ANEURYSM · SAME VIEW, SAME SCALE · RANK OF THE SITE BEFORE AND AFTER", "slide12_pairs.png")
notes(s12, "~45 s. Left: the same camera with and without the aneurysm (D1 top, D2 bottom), same 0–16 Pa scale. The sac is low-WSS; "
           "removing it changes the wall near the neck only. Right: the WSS ranks of the site do not move between A and R. "
           "Takeaway: aneurysm presence alone does not explain the local WSS pattern. Do not claim that removal always raises wall stress.")

# ---- slide 13: neck inflow plot instead of the text card
S = shapes(s13)
set_text(S[336], "The aneurysm neck is fed by a single ICA – the largest inflow branch of each patient.")
set_text(S[342], "WHICH INLET FEEDS THE ANEURYSM NECK?")
delete(s13, [343, 344, 345])
s13.shapes.add_picture(str(FIG / "neck_inflow.png"), Pt(545), Pt(196), Pt(340), Pt(272))
notes(s13, "~45 s. Left (Fig. 8): colours = inlet of origin, black = paths that cross the aneurysm neck. Right: bars = share of the total inflow "
           "carried by each inlet; the black-outlined bar is the inlet all black paths come from. In D1 it is the left ICA (52 % of the inflow, the "
           "largest inlet; 14–16 % of its flow crosses the neck); in D2 the right ICA (43 %, largest; 43–50 % crosses the neck). "
           "Inlet flows are split by inlet area, so 'largest branch' also means the widest inlet in our setup.")

# ---- slide 16 notes without the proxy wording
n16 = s16.notes_slide.notes_text_frame
n16.text = n16.text.replace(" D1 proxy is 11mm from site, one source caveat.", " One source caveat.")
P.save(dst); print("saved", dst)
