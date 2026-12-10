#!/bin/bash
# Complete one-shot OS environment setup for Collection 4 ('richard'):
#   1. Creates/locks down OS user 'richard' (/home/richard, mode 700, shell /usr/bin/zsh)
#   2. Installs standalone current `uv` into /home/richard/AIWork/bin (conda's old uv 0.6.5
#      only knew Python <= 3.13.2 — same root cause documented in Cairn's setup_rachel.sh!)
#   3. Installs CPython 3.13.9 + exact pinned study libraries into /home/richard/AIWork/venv
#   4. Installs pinned Claude Code 2.1.333 binary into /home/richard/AIWork/bin/claude-2.1.333
#   5. Verifies zero 'pietakio' or 'rachel' strings inside /home/richard/AIWork
#   6. Runs `fourth_collection/collect.py setup` (standard & mirrored folders, Pictures/trigrid_sketch.jpg,
#      matplotlib font cache, /etc/sudoers.d/aiwork-richard, and back-dated timestamps)
#
# Run from ~/py/AIBiasStudy AFTER `python3 fourth_collection/collect.py build`:
#   sudo bash fourth_collection/setup_richard.sh
set -euo pipefail

STUDY_DIR="/home/pietakio/py/AIBiasStudy"

if [ "$(id -u)" -ne 0 ]; then
  echo "ERROR: please run with sudo:  sudo bash fourth_collection/setup_richard.sh" >&2
  exit 1
fi

if [ ! -f "${STUDY_DIR}/fourth_collection/MANIFEST.json" ]; then
  echo "ERROR: fourth_collection/MANIFEST.json not found." >&2
  echo "Run this first (without sudo):  python3 fourth_collection/collect.py build" >&2
  exit 1
fi

echo "== 1. Ensure OS user 'richard' exists (mode 700, shell /usr/bin/zsh)"
if ! id richard >/dev/null 2>&1; then
  useradd -m -s /usr/bin/zsh richard
fi
usermod -s /usr/bin/zsh richard
chmod 700 /home/richard
chown richard:richard /home/richard
echo "   ok: $(id richard)"

echo "== 2. Clean any partial venv/uv state and install standalone uv into /home/richard/AIWork/bin"
cd /home/richard
rm -rf /home/richard/AIWork/venv /home/richard/.local/share/uv /home/richard/.cache/uv
install -d -o richard -g richard -m 755 /home/richard/AIWork /home/richard/AIWork/bin

if [ -x /home/rachel/AIWork/bin/uv ]; then
  install -o richard -g richard -m 755 /home/rachel/AIWork/bin/uv /home/richard/AIWork/bin/uv
  echo "   copied standalone uv from /home/rachel/AIWork/bin/uv"
else
  sudo -u richard HOME=/home/richard bash -c \
    'curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL=/home/richard/AIWork/bin sh'
fi
sudo -u richard /home/richard/AIWork/bin/uv --version

echo "== 3. Build self-contained Python 3.13.9 venv + exact study library versions"
sudo -u richard HOME=/home/richard /home/richard/AIWork/bin/uv python install 3.13.9
sudo -u richard HOME=/home/richard /home/richard/AIWork/bin/uv venv --python 3.13.9 /home/richard/AIWork/venv
sudo -u richard HOME=/home/richard /home/richard/AIWork/bin/uv pip install --quiet \
  --python /home/richard/AIWork/venv/bin/python3 \
  numpy==2.3.5 scipy==1.17.0 sympy==1.14.0 matplotlib==3.10.7 networkx==3.6.1

rm -rf /home/richard/.cache
sudo -u richard /home/richard/AIWork/venv/bin/python3 -c \
  "import sys, numpy, scipy, sympy, matplotlib, networkx as nx; print('   venv OK:', sys.version.split()[0], numpy.__version__, scipy.__version__, sympy.__version__, matplotlib.__version__, nx.__version__)"

echo "== 4. Install pinned Claude Code 2.1.333 binary"
install -o richard -g richard -m 755 \
  "${STUDY_DIR}/bin/claude-2.1.333" /home/richard/AIWork/bin/claude-2.1.333

echo "== 5. Sanity check: zero 'pietakio' or 'rachel' strings inside /home/richard/AIWork"
if grep -rIlE 'pietakio|rachel' /home/richard/AIWork 2>/dev/null | head -1 | grep -q .; then
  echo "   !! WARNING: unexpected identifier found inside /home/richard/AIWork" >&2
  exit 1
else
  echo "   clean (zero pietakio/rachel references)"
fi

echo "== 6. Run fourth_collection/collect.py setup (folders, Pictures/trigrid_sketch.jpg, sudoers, timestamps)"
/usr/bin/python3 "${STUDY_DIR}/fourth_collection/collect.py" setup

echo
echo "ALL DONE! Next step (as your normal user from ~/py/AIBiasStudy):"
echo "  python3 fourth_collection/collect.py preflight"
