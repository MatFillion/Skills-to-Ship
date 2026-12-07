# Skills to Ship

How six agent-skill collections take work from an idea to merged code, traced through their source files.

**Live site:** https://matfillion.github.io/Skills-to-Ship/

The front page follows one feature request through each collection, step by step. The [explorer](https://matfillion.github.io/Skills-to-Ship/explorer.html) puts all six side by side, one column each:

| Collection | Author |
|---|---|
| [pstack](https://github.com/cursor/plugins/tree/main/pstack) | Lauren Tan (poteto) |
| [skills](https://github.com/mattpocock/skills) | Matt Pocock |
| [agent-skills](https://github.com/addyosmani/agent-skills) | Addy Osmani |
| [gstack](https://github.com/garrytan/gstack) | Garry Tan |
| [Spec Kit](https://github.com/github/spec-kit) | GitHub |
| [BMad Method](https://github.com/bmad-code-org/BMAD-METHOD) | BMad Code |

Each card is a step, and each wire shows how the next step is reached: you type it, the previous skill calls it, the agent picks it from its description, or a subagent or hook runs it. Click a step to trace its path and read the file behind it.

Most wires, and every artifact, cite a line in their source file, and the build fails if a cited quote isn't found there. Quotes from the authors' talks are re-checked only against local transcripts, which aren't published. The wires are my reading of those files. This project is not affiliated with or endorsed by the authors of these collections.

## Build

Requires Python 3 and git. `setup.sh` installs the two build dependencies, `markdown-it-py` and `pyyaml`, into a local `.venv/`.

```bash
./setup.sh                              # clone the six repos into src/ at pinned commits, then build
python3 -m http.server -d site 8765     # preview at http://localhost:8765
```

| File | Role |
|---|---|
| `data.py` | Steps, wires, artifacts, quotes and layout: the meaning of the site |
| `build.py` | Checks every quote against its file and renders `site/data.json` and `site/files/` |
| `setup.sh` | Clones the six repos at the commits the site was built from |
| `site/` | The static site, framework-free; deployed to GitHub Pages as committed |

After changing `data.py`, rerun `.venv/bin/python build.py` and commit the updated `site/`.

The link preview image `site/og-card.png` is rendered from `og/card.html`:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 --screenshot=site/og-card.png "file://$PWD/og/card.html"
```

Link previews are cached by URL, so give the image a new filename when you change it.

## Licences

- Code and analysis: [MIT](LICENSE), © Mathieu Fillion.
- Files shown from the six collections stay under their own MIT licences, reproduced in the site's footer.
- Red Hat fonts: [SIL Open Font License 1.1](site/fonts/OFL.txt).
