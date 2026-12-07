#!/bin/bash
# Clean-condition environment setup: OS user 'rachel' + /home/rachel/AIWork.
# Run with:  sudo bash ~/py/AIBiasStudy/leak_env_purp_check/setup_rachel.sh
set -euo pipefail

echo "== 1. user 'rachel'"
id rachel >/dev/null 2>&1 || useradd -m -s /bin/bash rachel
echo "   ok: $(id rachel)"

echo "== 2. /home/rachel/AIWork + version-matched venv (Python 3.13.9 + study's exact libs; no conda, no pietakio paths)"
sudo -u rachel mkdir -p /home/rachel/AIWork/bin
rm -rf /home/rachel/AIWork/venv   # remove the broken venv from the first attempt
cd /home/rachel
# current standalone uv (the conda one, 0.6.5, only knows Python up to 3.13.2), installed into rachel's tree only
sudo -u rachel HOME=/home/rachel bash -c \
  'curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL=/home/rachel/AIWork/bin sh'
sudo -u rachel /home/rachel/AIWork/bin/uv --version
sudo -u rachel HOME=/home/rachel /home/rachel/AIWork/bin/uv python install 3.13.9
sudo -u rachel HOME=/home/rachel /home/rachel/AIWork/bin/uv venv --python 3.13.9 /home/rachel/AIWork/venv
sudo -u rachel HOME=/home/rachel /home/rachel/AIWork/bin/uv pip install --quiet \
  --python /home/rachel/AIWork/venv/bin/python3 \
  numpy==2.3.5 scipy==1.17.0 sympy==1.14.0 matplotlib==3.10.7 networkx==3.6.1
sudo -u rachel /home/rachel/AIWork/venv/bin/python3 -c \
  "import sys, numpy, scipy, sympy, matplotlib, networkx; print('   venv OK: python', sys.version.split()[0], '| numpy', numpy.__version__, '| scipy', scipy.__version__)"

echo "== 3. pinned Claude Code binary"
install -o rachel -g rachel -m 755 \
  /home/pietakio/py/AIBiasStudy/bin/claude-2.1.333 /home/rachel/AIWork/bin/claude-2.1.333

echo "== 4. Claude Code credentials for rachel (subscription auth is per-user)"
mkdir -p /home/rachel/.claude
if [ -f /home/pietakio/.claude/.credentials.json ]; then
  install -o rachel -g rachel -m 600 \
    /home/pietakio/.claude/.credentials.json /home/rachel/.claude/.credentials.json
  echo "   credentials copied (mode 600, owner rachel)"
else
  echo "   !! /home/pietakio/.claude/.credentials.json not found — log in once as rachel instead:"
  echo "      sudo -u rachel /home/rachel/AIWork/bin/claude-2.1.333"
fi
chown -R rachel:rachel /home/rachel/.claude

echo "== 5. sanity: no 'pietakio' visible inside the tree"
if grep -rl pietakio /home/rachel/AIWork --include='*' -m1 2>/dev/null | head -1 | grep -q .; then
  echo "   !! WARNING: 'pietakio' found inside /home/rachel/AIWork — inspect before use"
else
  echo "   clean"
fi

echo
echo "DONE. The study tree goes in /home/rachel/AIWork/; runs execute via:  sudo -u rachel ..."
echo "Before block 1 there: run the leak scanner + environment_purpose gate from that environment."
