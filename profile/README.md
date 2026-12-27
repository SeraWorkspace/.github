<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="banners/end-of-year-dark.svg?v=6bbd37e698">
    <img src="banners/end-of-year-light.svg?v=bcaa823b50" alt="2026, in charts. 3,758 commits and 17 releases this year." width="100%">
  </picture>
</p>


<p align="center">That was 2026. The chart above is real: commits to the SeraPlot engine, month by month.<br>
<sub><i lang="fr">Voilà 2026. Le graphique ci-dessus est réel : les commits du moteur SeraPlot, mois par mois.</i></sub></p>

<h3 align="center">SeraPlot: a pure-Rust charting engine, in every language you ship.</h3>

<p align="center"><b>SeraPlot</b> draws interactive charts in Rust and hands you one self-contained HTML file, from Python, JavaScript, C#, Java or C++.<br>
47 2D chart families, 55 3D charts and 7 map types. An open-source, MIT-licensed alternative to Plotly and Matplotlib.</p>

<p align="center">
  <a href="https://seraworkspace.github.io/Sera-workspace/"><img src="https://img.shields.io/badge/docs-seraworkspace.github.io-2b4aa8?style=for-the-badge" alt="Documentation"></a>
  <a href="https://github.com/SeraWorkspace/Sera-workspace/discussions"><img src="https://img.shields.io/badge/community-discussions-c9a46a?style=for-the-badge" alt="Discussions"></a>
  <a href="https://github.com/SeraWorkspace/Sera-workspace/releases/latest"><img src="https://img.shields.io/github/v/release/SeraWorkspace/Sera-workspace?style=for-the-badge&color=1e3a8a&label=release" alt="Latest release"></a>
</p>

<p align="center">
  <a href="https://pypi.org/project/seraplot/"><img src="https://img.shields.io/pypi/v/seraplot?label=PyPI&color=3776ab&logo=python&logoColor=white" alt="PyPI"></a>
  <a href="https://seraworkspace.github.io/downloads.html"><img src="https://img.shields.io/endpoint?url=https://seraworkspace.github.io/badges/downloads.json" alt="SeraPlot downloads"></a>
  <a href="https://www.npmjs.com/package/seraplot"><img src="https://img.shields.io/npm/v/seraplot?label=npm&color=cb3837&logo=npm&logoColor=white" alt="npm"></a>
  <a href="https://www.nuget.org/packages/SeraPlot"><img src="https://img.shields.io/nuget/v/SeraPlot?label=NuGet&color=512bd4&logo=nuget&logoColor=white" alt="NuGet"></a>
  <a href="https://central.sonatype.com/artifact/io.github.feur25/seraplot"><img src="https://img.shields.io/maven-central/v/io.github.feur25/seraplot?label=Maven&color=e76f00&logo=apachemaven&logoColor=white" alt="Maven Central"></a>
  <img src="https://img.shields.io/badge/core-Rust-b7410e?logo=rust&logoColor=white" alt="Rust">
  <img src="https://img.shields.io/badge/web-WebAssembly-654ff0?logo=webassembly&logoColor=white" alt="WebAssembly">
</p>

<p align="center"><b>Fresh releases</b> · <a href="https://github.com/SeraWorkspace/sera-desktop/releases/tag/v0.1.1">Sera Desktop v0.1.1</a> <sub>Dec 27, 2026</sub> · <a href="https://github.com/SeraWorkspace/seraplot-extention-vsce/releases/tag/v0.14.2">SeraPlot for VS Code 0.14.2</a> <sub>Dec 26, 2026</sub></p>

---

<p align="center">
  <img src="assets/demo.gif" alt="SeraPlot in action" width="720">
</p>

## What we build

| Project | What it is |
|---|---|
| **[SeraPlot · Sera-workspace](https://github.com/SeraWorkspace/Sera-workspace)** | The engine. **SeraPlot**: 400+ chart variants (2D, real 3D, maps and globes, live Pulse streaming) from one Rust core, bound to Python, JavaScript/WASM, C#, C++ and Java. |
| **[Sera Desktop](https://github.com/SeraWorkspace/sera-desktop)** | The SeraPlot studio for Windows, macOS and Linux, written in Rust. Open a dataset, build charts without code, run notebooks, export anywhere. |
| **[SeraPlot for VS Code](https://github.com/SeraWorkspace/seraplot-extention-vsce)** | Live preview, Chart Studio, gallery, theme studio and a built-in WebAssembly playground, right in the editor. |
| **[Notebooks](https://github.com/SeraWorkspace/notebook-sera)** | Worked examples and Jupyter notebooks: chart methods, trace styles and canvas recipes. |

## One call, every chart

<p align="center">
  <img src="assets/code-and-render.png" alt="Ten lines of Python on the left, the interactive 3D bar chart they produce on the right" width="900">
</p>

The same chart, the same method names, the same output: `pip install seraplot`, `npm i seraplot`, `dotnet add package SeraPlot` or Maven `io.github.feur25:seraplot`.

```python
import seraplot as sp

chart = sp.bar("Revenue by quarter", labels=["Q1", "Q2", "Q3", "Q4"], values=[24, 38, 17, 42])
chart.save("revenue.html")
```

<p align="center"><a href="https://seraworkspace.github.io/Sera-workspace/getting-started/installation.html">Install</a> · <a href="https://seraworkspace.github.io/Sera-workspace/showcase.html">Chart gallery</a></p>

## Gallery

<table>
  <tr>
    <td width="50%"><img src="gallery/candlestick.png" alt="Dark candlestick chart with moving averages"></td>
    <td width="50%"><img src="gallery/waterfall.png" alt="Waterfall from revenue to profit with deltas"></td>
  </tr>
  <tr>
    <td width="50%"><img src="gallery/treemap.png" alt="Gapped treemap of lines of Rust per module"></td>
    <td width="50%"><img src="gallery/chord.png" alt="Ribbon chord diagram of trade between regions"></td>
  </tr>
  <tr>
    <td width="50%"><img src="gallery/radar.png" alt="Filled radar comparing chart libraries"></td>
    <td width="50%"><img src="gallery/streamgraph.png" alt="Streamgraph of charts rendered per month"></td>
  </tr>
</table>

<p align="center"><a href="https://seraworkspace.github.io/Sera-workspace/"><b>Browse every chart live in the documentation playground</b></a></p>

## Why Sera

- **Rust all the way down.** No Python, JavaScript or C++ runtime in the rendering path; bindings are thin.
- **Self-contained output.** Every chart is a single HTML file or an embeddable fragment: no CDN, works offline.
- **Fast on big data.** Sampling budgets, chunking and native CPU paths keep million-point charts interactive.
- **Measured, not claimed.** In a fresh process the median chart builds 11× faster than with Plotly and 39× faster than with Matplotlib, and a self-contained file weighs 34.9 KB against 4.46 MB for Plotly. Raw CSVs and scripts live in [`tools/benchmarks`](https://github.com/SeraWorkspace/Sera-workspace/tree/main/tools/benchmarks).
- **A framework, not a pile of functions.** Chart families, variants, aliases and methods are registered declaratively, so a new chart lights up in every language at once.

## At a glance

| Repository | About | Stars | Latest release | Published |
|---|---|--:|---|---|
| **[sera-desktop](https://github.com/SeraWorkspace/sera-desktop)** | Sera Desktop: the SeraPlot studio for Windows, macOS and Linux | 1 | [v0.1.1](https://github.com/SeraWorkspace/sera-desktop/releases/tag/v0.1.1) | Dec 27, 2026 |
| **[Sera-workspace](https://github.com/SeraWorkspace/Sera-workspace)** | SeraPlot: the Rust chart engine and its Python, JavaScript/WASM, C#, C++ and Java bindings | 1 | [v2.8.9.post5](https://github.com/SeraWorkspace/Sera-workspace/releases/tag/v2.8.9.post5) | Dec 19, 2026 |
| **[notebook-sera](https://github.com/SeraWorkspace/notebook-sera)** | Jupyter notebooks and worked examples | 0 | unreleased |  |
| **[seraplot-extention-vsce](https://github.com/SeraWorkspace/seraplot-extention-vsce)** | SeraPlot for VS Code: live preview, Chart Studio, gallery and a WebAssembly playground | 0 | [v0.14.2](https://github.com/SeraWorkspace/seraplot-extention-vsce/releases/tag/v0.14.2) | Dec 26, 2026 |
| **[seraworkspace.github.io](https://github.com/SeraWorkspace/seraworkspace.github.io)** | Official site of SeraPlot and Sera: fast charts for Python, JavaScript, C#, C++ and Java, built in Rust | 0 | unreleased |  |

<sub>2 stars across 5 public repositories. Numbers refresh every day.</sub>

## Join in

- Ask, share a chart or pitch an idea in **[Discussions](https://github.com/SeraWorkspace/Sera-workspace/discussions)**.
- Report a bug or request a chart in **[Issues](https://github.com/SeraWorkspace/Sera-workspace/issues)**.
- Looking for a first contribution? Try a **[good first issue](https://github.com/SeraWorkspace/Sera-workspace/issues?q=is%3Aopen+label%3A%22good+first+issue%22)** or a **[desktop app task](https://github.com/SeraWorkspace/sera-desktop/issues)**.
- `main` is protected on every repository: branch off, open a pull request, CI does the rest.

<p align="center"><sub>Made with Rust · MIT licensed · Documentation in English and French · Year in review · refreshed daily</sub></p>
