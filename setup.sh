#!/usr/bin/env bash
# Clone the six skill repos at the commits the current site was built from, then rebuild data.json.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p src
clone() { # dir repo sha
  if [ ! -d "src/$1" ]; then
    git init -q "src/$1" && git -C "src/$1" remote add origin "https://github.com/$2.git"
    git -C "src/$1" fetch -q --depth 1 origin "$3" && git -C "src/$1" checkout -q FETCH_HEAD
  fi
}
clone cursor_plugins           cursor/plugins           dc596cc050ee187d0a3d67360e764e4c8238f543  # pstack is its pstack/ folder
clone mattpocock_skills        mattpocock/skills        fe3b143d813e0d9f0b22531e4e4c5f239745d643
clone addyosmani_agent-skills  addyosmani/agent-skills  e997ac5b9a74eab332d5e9793bb38a38c8cfdd74
clone garrytan_gstack          garrytan/gstack          02c2f7ac17b0b05176b5a9ef71d31df6cb376ae7
clone github_spec-kit          github/spec-kit          3d9842e879af5fd0ecc7fca373cb963dab0834a6
clone bmad_BMAD-METHOD         bmad-code-org/BMAD-METHOD 6f79ae327c59d65be3ee502c0fd0fd625caa7978
# Build dependencies go in a local venv: system Pythons (Homebrew, Debian) refuse a bare pip install.
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install -q --disable-pip-version-check markdown-it-py pyyaml
.venv/bin/python build.py
echo "Preview: python3 -m http.server -d site 8765  →  http://localhost:8765"
