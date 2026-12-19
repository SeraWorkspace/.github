<p align="center">
  <img src="assets/banner.png" alt="SeraPlot" width="460">
</p>

<h3 align="center">A pure-Rust data ecosystem — charts, machine learning and dataframes, in every language you ship.</h3>

<p align="center">
  <a href="https://seraworkspace.github.io/Sera-workspace/"><img src="https://img.shields.io/badge/docs-seraworkspace.github.io-2b4aa8?style=for-the-badge" alt="Documentation"></a>
  <a href="https://github.com/SeraWorkspace/Sera-workspace/discussions"><img src="https://img.shields.io/badge/community-discussions-c9a46a?style=for-the-badge" alt="Discussions"></a>
  <a href="https://github.com/SeraWorkspace/Sera-workspace/releases/latest"><img src="https://img.shields.io/github/v/release/SeraWorkspace/Sera-workspace?style=for-the-badge&color=1e3a8a&label=release" alt="Latest release"></a>
</p>

<p align="center">
  <a href="https://pypi.org/project/seraplot/"><img src="https://img.shields.io/pypi/v/seraplot?label=PyPI&color=3776ab&logo=python&logoColor=white" alt="PyPI"></a>
  <a href="https://www.npmjs.com/package/seraplot"><img src="https://img.shields.io/npm/v/seraplot?label=npm&color=cb3837&logo=npm&logoColor=white" alt="npm"></a>
  <a href="https://www.nuget.org/packages/SeraPlot"><img src="https://img.shields.io/nuget/v/SeraPlot?label=NuGet&color=512bd4&logo=nuget&logoColor=white" alt="NuGet"></a>
  <a href="https://central.sonatype.com/artifact/io.github.feur25/seraplot"><img src="https://img.shields.io/maven-central/v/io.github.feur25/seraplot?label=Maven&color=e76f00&logo=apachemaven&logoColor=white" alt="Maven Central"></a>
  <img src="https://img.shields.io/badge/core-Rust-b7410e?logo=rust&logoColor=white" alt="Rust">
  <img src="https://img.shields.io/badge/web-WebAssembly-654ff0?logo=webassembly&logoColor=white" alt="WebAssembly">
</p>

---

<p align="center">
  <img src="assets/demo.gif" alt="SeraPlot in action" width="720">
</p>

## What we build

| | Project | What it is |
|:-:|---|---|
| 📊 | **[Sera-workspace](https://github.com/SeraWorkspace/Sera-workspace)** | The engine. **SeraPlot** (400+ chart variants: 2D, real 3D, maps and globes, live Pulse streaming), **SeraML** and **SeraDFrame** — one Rust core, bound to Python, JavaScript/WASM, C#, C++ and Java. |
| 🧩 | **[seraplot-extention-vsce](https://github.com/SeraWorkspace/seraplot-extention-vsce)** | SeraPlot for VS Code — live preview, Chart Studio, gallery, theme studio and a built-in WebAssembly playground. |
| 🖥️ | **[sera-desktop](https://github.com/SeraWorkspace/sera-desktop)** | *In design.* A native desktop studio for Windows, macOS and Linux, written in Rust — open a dataset, build charts without code, export anywhere. |
| 📓 | **[notebook-sera](https://github.com/SeraWorkspace/notebook-sera)** | Notebooks and worked examples. |

## One call, every chart

```python
import seraplot as sp

sp.bar_3d("Revenue", labels=["Q1", "Q2", "Q3", "Q4"], values=[42, 58, 51, 77]).show()
sp.globe("Offices", lat=[48.85, 40.71, 35.68], lon=[2.35, -74.0, 139.69], values=[12, 30, 21]).save("offices.html")
```

The same chart, the same method names, the same output — from `pip install seraplot`, `npm i seraplot`, `dotnet add package SeraPlot` or Maven `io.github.feur25:seraplot`.

## Gallery

<table>
  <tr>
    <td><img src="gallery/bar_3d.png" alt="3D bars" width="260"></td>
    <td><img src="gallery/globe.png" alt="Globe" width="260"></td>
    <td><img src="gallery/sankey.png" alt="Sankey" width="260"></td>
  </tr>
  <tr>
    <td><img src="gallery/sunburst.png" alt="Sunburst" width="260"></td>
    <td><img src="gallery/scatter_3d.png" alt="3D scatter" width="260"></td>
    <td><img src="gallery/choropleth.png" alt="Choropleth" width="260"></td>
  </tr>
  <tr>
    <td><img src="gallery/chord.png" alt="Chord" width="260"></td>
    <td><img src="gallery/heatmap3d.png" alt="3D heatmap" width="260"></td>
    <td><img src="gallery/violin.png" alt="Violin" width="260"></td>
  </tr>
  <tr>
    <td><img src="gallery/wordcloud.png" alt="Word cloud" width="260"></td>
    <td><img src="gallery/candlestick.png" alt="Candlestick" width="260"></td>
    <td><img src="gallery/parallel.png" alt="Parallel coordinates" width="260"></td>
  </tr>
</table>

<p align="center"><a href="https://seraworkspace.github.io/Sera-workspace/"><b>Browse every chart live in the documentation playground →</b></a></p>

## Why Sera

- **Rust all the way down** — no Python, JavaScript or C++ runtime in the rendering path; bindings are thin.
- **Self-contained output** — every chart is a single HTML file or an embeddable fragment, no CDN, works offline.
- **Fast on big data** — sampling budgets, chunking and native CPU paths keep million-point charts interactive.
- **A framework, not a pile of functions** — chart families, variants, aliases and methods are registered declaratively, so adding a chart is a few lines that light up in every language at once.

## Join in

- 💬 Ask, share a chart or pitch an idea in **[Discussions](https://github.com/SeraWorkspace/Sera-workspace/discussions)**.
- 🐛 Report a bug or request a chart in **[Issues](https://github.com/SeraWorkspace/Sera-workspace/issues)**.
- 🌱 Looking for a first contribution? Try a **[good first issue](https://github.com/SeraWorkspace/Sera-workspace/issues?q=is%3Aopen+label%3A%22good+first+issue%22)** or a **[desktop app task](https://github.com/SeraWorkspace/sera-desktop/issues)**.
- 🔀 `main` is protected on every repository: branch off, open a pull request, CI does the rest.

<p align="center"><sub>Made with Rust · MIT licensed · Documentation in English and French</sub></p>
