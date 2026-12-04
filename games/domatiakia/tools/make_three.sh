#!/bin/sh
# Rebuilds lib/three.min.js: three.js (MIT, version in lib/three-version.txt) and the add-ons the game uses, as one global THREE.
# Needs Node; run from this game's folder: sh tools/make_three.sh
set -e
tmp=$(mktemp -d); cd "$tmp"
npm init -y >/dev/null; npm install --silent three@"$(cat "$OLDPWD/lib/three-version.txt")" esbuild
cat > entry.js <<'JS'
import * as THREE_CORE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { OutlinePass } from "three/addons/postprocessing/OutlinePass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
window.THREE = { ...THREE_CORE, GLTFLoader, EffectComposer, RenderPass, OutlinePass, OutputPass, ShaderPass, UnrealBloomPass, GTAOPass };
JS
npx esbuild entry.js --bundle --format=iife --minify --legal-comments=none --outfile="$OLDPWD/lib/three.min.js"
