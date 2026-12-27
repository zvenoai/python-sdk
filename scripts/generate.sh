#!/usr/bin/env bash
# Перегенерирует SDK из OpenAPI-спеки ZvenoAI.
#   scripts/generate.sh [path/to/full/openapi.yaml]
# С аргументом сначала обновляет fern/openapi.yml из полной спеки api (только /v1).
# Нужны Docker и fern CLI (npm i -g fern-api).
set -euo pipefail
cd "$(dirname "$0")/.."
if [ $# -ge 1 ]; then python3 -I scripts/extract_spec.py "$1" fern/openapi.yml; fi
rm -rf build/python
version=$(python3 -c "import tomllib;print(tomllib.load(open('pyproject.toml','rb'))['project']['version'])")
fern generate --local --group python --force --version "$version"
rm -rf src/zvenoai.new && mv build/python src/zvenoai.new
mv src/zvenoai.new/reference.md REFERENCE.md
rm -rf tests/generated && mv src/zvenoai.new/tests tests/generated
rm -f src/zvenoai.new/README.md src/zvenoai.new/CONTRIBUTING.md
touch src/zvenoai.new/py.typed
python3 -I scripts/patch_generated.py src/zvenoai.new
rm -rf src/zvenoai && mv src/zvenoai.new src/zvenoai
rm -rf build
