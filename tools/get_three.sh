#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# web/home/three.js: the parts of three.js (https://threejs.org, MIT) the root's cover needs (web/home/fm1-3d.js), in
# one small file of the site's own. It is checked in; run this only to move to another version or to add a part.
#   sh tools/get_three.sh          (needs Node.js)
set -e
cd "$(dirname "$0")/.."
OUT="$PWD/web/home/three.js"; V=0.160.0
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cd "$T"
echo '{ "private": true }' > package.json
npm install --silent --no-audit --no-fund --ignore-scripts=false "three@$V" esbuild@0.21.5
cat > in.js <<'JS'
export { WebGLRenderer, Scene, Group, Mesh, PerspectiveCamera, DirectionalLight, PMREMGenerator, Shape, Path, ShapeGeometry,
  ExtrudeGeometry, CylinderGeometry, PlaneGeometry, BoxGeometry, MeshStandardMaterial, MeshBasicMaterial,
  ShadowMaterial, CanvasTexture, Raycaster, Vector2, SRGBColorSpace, PCFSoftShadowMap } from 'three'
export { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
JS
npx esbuild in.js --bundle --minify --format=esm --target=es2020 --legal-comments=none --outfile=out.js --log-level=warning
{ echo "/*! three.js $V, the parts AISLING's cover uses (tools/get_three.sh). https://github.com/mrdoob/three.js"; sed 's/^/ * /' node_modules/three/LICENSE; echo " */"; cat out.js; } > "$OUT"
echo "three: web/home/three.js ($(wc -c < "$OUT") B, $(gzip -9c "$OUT" | wc -c) B gzipped)"
