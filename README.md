# Circle of Willis aneurysm haemodynamics

This Universitat Pompeu Fabra course project uses computational fluid dynamics (CFD) to compare flow at five Circle of Willis bifurcations. We studied two reference anatomies and two patient cases from [IntrA](https://github.com/intra3d2019/IntrA). For each patient, we compared the original anatomy with a reconstruction after virtual aneurysm removal. D1 has a left internal carotid artery (ICA) sidewall aneurysm, and D2 has a right middle cerebral artery (MCA) bifurcation aneurysm.

[Read the final report and annex](report/CoW_Final_Report_20261206.pdf) · [Browse the plot gallery](results/plots/README.md) · [Build the report from LaTeX](report/CoW_Final_Report_20261202/README.md)

![Steady streamlines in the two patient pairs and two reference models](report/CoW_Final_Report_20261202/figures/overview.png)

*Steady streamlines from the three inlets of each model. All six panels share the same 0–0.8 m/s speed scale.*

## What we found

- **The two sacs interacted differently with the incoming flow.** The estimated share of ipsilateral ICA inflow carried by streamlines reaching the sac was about 4% in D1 and 24% in D2.
- **The D2 bifurcation remained a region of relatively high wall shear stress (WSS).** Mean WSS at the right MCA split rose from 8.30 to 9.18 Pa after reconstruction. That split also ranked highest for mean WSS in both reference models.
- **Outlet flow shares changed little after virtual removal.** Both patient pairs sent a larger share of total outlet flow to the MCAs than either reference model under the same boundary conditions.

![Wall shear stress and nearby velocity streamlines before and after virtual aneurysm removal](report/CoW_Final_Report_20261202/figures/site_fields.png)

*Wall shear stress near each neck is shown in the top row. The lower row adds velocity-coloured streamlines. Circles mark the neck centres.*

![Outlet flow shares through the anterior, middle and posterior cerebral arteries](docs/figures/outlet-shares.png)

*Outlet flow grouped by arterial territory. Each bar is normalised by that model’s total outlet flow.*

## Methods and files

The six steady simulations used Ansys Fluent 2026 R1, a Carreau viscosity model, rigid no-slip walls, and a total inflow of 9.9 mL/s split by inlet area. All outlets used 0 Pa gauge pressure. The results describe four anatomies under those modelling assumptions. They do not establish a general predictor of aneurysm formation.

- [Model directory](models/README.md) gives the per-model file layout and preparation notes.
- [Simulation parameters](docs/03-parameters.md) and [boundary conditions](BC/velocity-profile.md) document how the cases were set up.
- [Mesh-quality and convergence records](docs/17-mesh-quality-sensitivity-all-models-20261202.md) link the final solver summaries and comparison data.
- [Python and Fluent tools](tools/README.md) lists the dependencies and scripts for geometry preparation, meshing, solving, and post-processing.

## Data provenance

The repository includes processed vascular models used in the project. Original scans and unprocessed dataset downloads belong in the Git-ignored data directory. See the [geometry notes](docs/06-geometries.md) for preparation details.

- **D1 and D2** use cases AN208 and AN213. The aneurysm-bearing and virtually reconstructed models are derived from those cases. Cite Xi Yang, Ding Xia, Taichi Kin, and Takeo Igarashi. *IntrA: 3D Intracranial Aneurysm Dataset for Deep Learning*. CVPR, 2020, pp. 2653–2663. [Paper](https://openaccess.thecvf.com/content_CVPR_2020/html/Yang_IntrA_3D_Intracranial_Aneurysm_Dataset_for_Deep_Learning_CVPR_2020_paper.html) · [Dataset](https://github.com/intra3d2019/IntrA)
- **H1** was reconstructed from IXI subject 072. Credit the Biomedical Image Analysis Group, Imperial College London. [IXI Dataset](https://brain-development.org/ixi-dataset/)
- **H2** was prepared from an MR angiography segmentation supplied to the project. Its input and preparation history are recorded in the [H2 geometry notes](models/H2/0_input/NOTES.md).
