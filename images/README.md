# Manuscript figures

`pdf/` contains the **14 figures of the revised manuscript** (Telecommunication Systems major revision, December 2026). These are the exact vector assets referenced by the LaTeX source. `png/` holds matching 160-dpi raster previews for quick viewing; regenerate them from `pdf/` with PyMuPDF:

```bash
python -c "import pymupdf,pathlib; [pymupdf.open(f)[0].get_pixmap(dpi=160).save('png/'+f.stem+'.png') for f in sorted(pathlib.Path('pdf').glob('*.pdf'))]"
```

| File | Manuscript figure | Content |
|---|---|---|
| Framework.pdf | Fig. 1 | System and solution framework |
| Fig2.pdf | Fig. 2 | Workload mapping: Alibaba CPU utilization to generated tasks |
| Fig3.pdf | Fig. 3 | Main comparison across S1-S6 (11 optimizers, matched 20-run) |
| Fig4.pdf | Fig. 4 | Advanced metaheuristic comparison |
| Fig5.pdf | Fig. 5 | Matched initialization comparison (S2/S4/S6) |
| Fig6.pdf | Fig. 6 | Component ablation |
| Fig7.pdf | Fig. 7 | Controlled ablation (no-risk sampling, no fair selection, etc.) |
| Fig8.pdf | Fig. 8 | Parameter sensitivity (population, limit, init, etc.) |
| Fig9.pdf | Fig. 9 | Prespecified temperature comparison (theta=0.8/1.6) |
| Fig10.pdf | Fig. 10 | Resource scarcity (bandwidth/compute scale) |
| Fig11.pdf | Fig. 11 | Scenario transfer: bursty load, server heterogeneity, channel shift |
| Fig12.pdf | Fig. 12 | Prespecified configurations, paired relative gain |
| Fig13.pdf | Fig. 13 | Scalability (20-200 tasks) |
| Fig14.pdf | Fig. 14 | Dynamic warm start: rolling decisions and computation time |

Per-figure plotting data: `../supplement_material/` (SP-1 ... SP-49, see its README for the figure-to-file mapping).
