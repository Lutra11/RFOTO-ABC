# Manuscript figures

`pdf/` contains the **14 figures of the revised manuscript** (Telecommunication Systems major revision, December 2026). These are the exact vector assets referenced by the LaTeX source. `png/` holds matching 160-dpi raster previews for quick viewing; regenerate them with:

```bash
python tools/regenerate_png_previews.py   # pdf -> png at 160 dpi
```

| File | Manuscript figure | Content |
|---|---|---|
| Framework.pdf | Fig. 1 | System and solution framework |
| Fig2.pdf | Fig. 2 | Main comparison across S1-S6 (11 optimizers, matched 20-run) |
| Fig3.pdf | Fig. 3 | Advanced metaheuristic comparison, panel (a) |
| Fig4.pdf | Fig. 4 | Matched-initialization comparison |
| Fig5.pdf | Fig. 5 | Component ablation |
| Fig6.pdf | Fig. 6 | Controlled ablation |
| Fig7.pdf | Fig. 7 | Parameter sensitivity (8 parameters x 6 scenarios) |
| Fig8.pdf | Fig. 8 | Prespecified temperature comparison |
| Fig9.pdf | Fig. 9 | Resource scarcity |
| Fig10.pdf | Fig. 10 | Scenario transfer (OOD) |
| Fig11.pdf | Fig. 11 | Prespecified configurations |
| Fig12.pdf | Fig. 12 | Scalability |
| Fig13.pdf | Fig. 13 | Dynamic warm start |
| Fig14.pdf | Fig. 14 | Convergence and rolling statistics |

Per-figure plotting data: `../supplement_material/` (SP-1 ... SP-49, see its README for the figure-to-file mapping).
