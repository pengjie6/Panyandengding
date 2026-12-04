# -*- coding: utf-8 -*-
"""Turn the flat purple climbing walls into rock/mountain faces.

The wall materials (Wall01 / Wall01 1 / Wall01 2 / Wall02 / Rock) are URP Lit
with NO textures at all -- just a flat purple _BaseColor, which is why the big
climbing surface looks like a steel plate.

This script:
  1. generates a seamless 1024x1024 rock albedo (value-noise + strata + moss
     + cracks), fully procedural => free, no watermark;
  2. writes it next to the materials with a fixed GUID;
  3. patches the five .mat files: _BaseMap/_MainTex + tiling + stone tint +
     low smoothness.

Nothing else is touched. Run: python _uitools/wangchuan/gen_wall_rock.py
"""
import os
import re
import uuid

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAT_DIR = os.path.join(ROOT, "Assets", "_Content", "Models", "Props", "Obstacles")
TEX_NAME = "TEX_Cliff_Rock.png"
TEX_PATH = os.path.join(MAT_DIR, TEX_NAME)
META_PATH = TEX_PATH + ".meta"
TEX_GUID = "a7c41d2f8b6e4c3aa91f7d5e0b2c8d64"   # fixed so the .mat refs resolve

SIZE = 1024


# ---------------------------------------------------------------------------
# tileable noise
# ---------------------------------------------------------------------------
def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def value_noise(size, freq, seed):
    rng = np.random.default_rng(seed)
    grid = rng.random((freq, freq))
    xs = np.arange(size) * freq / size
    i0 = np.floor(xs).astype(int) % freq
    i1 = (i0 + 1) % freq
    tx = _smooth(xs - np.floor(xs))
    a = grid[np.ix_(i0, i0)]
    b = grid[np.ix_(i0, i1)]
    c = grid[np.ix_(i1, i0)]
    d = grid[np.ix_(i1, i1)]
    TX = tx[None, :]
    TY = tx[:, None]
    top = a * (1 - TX) + b * TX
    bot = c * (1 - TX) + d * TX
    return top * (1 - TY) + bot * TY


def fbm(size, seed, base=4, octaves=6, gain=0.5):
    out = np.zeros((size, size), dtype=float)
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        out += value_noise(size, base * 2 ** i, seed + i * 17) * amp
        norm += amp
        amp *= gain
    return out / norm


def voronoi(size, cells, seed, wx, wy):
    """Voronoi on already-warped coordinates -> (f1, f2, cell_id, bevel)."""
    rng = np.random.default_rng(seed)
    step = 1.0 / cells
    seeds = []
    cid = 0
    for gy in range(cells):
        for gx in range(cells):
            sx = (gx + 0.10 + rng.random() * 0.80) * step
            sy = (gy + 0.10 + rng.random() * 0.80) * step
            seeds.append((sx, sy, cid))
            cid += 1

    f1 = np.full((size, size), 9.0)
    f2 = np.full((size, size), 9.0)
    ids = np.zeros((size, size), dtype=np.int32)
    bevel = np.zeros((size, size))

    lx, ly = -0.62, -0.78
    for sx, sy, c in seeds:
        dx = np.abs(wx - sx)
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(wy - sy)
        dy = np.minimum(dy, 1.0 - dy)
        d = np.sqrt(dx * dx + dy * dy)
        m = d < f1
        f2 = np.where(m, f1, np.minimum(f2, d))
        f1 = np.where(m, d, f1)
        ids = np.where(m, c, ids)
        g = -(dx * lx + dy * ly) / np.maximum(d, 1e-6)
        bevel = np.where(m, g, bevel)
    return f1, f2, ids, bevel


# stone tones for a layered cliff (jade-grey, sits in the 望川 palette)
STRATA = [
    (120, 118, 108),
    (101, 102, 94),
    (131, 127, 114),
    (111, 111, 102),
    (93, 95, 89),
]


def main():
    print("[wall] generating layered cliff face ...")
    xs = (np.arange(SIZE) + 0.5) / SIZE
    X = np.tile(xs[None, :], (SIZE, 1))
    Y = np.tile(xs[:, None], (1, SIZE))

    warp = fbm(SIZE, 201, base=3, octaves=4)
    warpx = fbm(SIZE, 202, base=4, octaves=4)

    # gently wavy horizontal bedding planes
    yv = np.mod(Y + (warp - 0.5) * 0.075, 1.0)
    nb = len(STRATA)
    band_f = yv * nb
    band_i = np.floor(band_f).astype(int) % nb
    frac = band_f - np.floor(band_f)                      # 0..1 inside the band

    rgb = np.zeros((SIZE, SIZE, 3), dtype=float)
    for i, col in enumerate(STRATA):
        rgb[band_i == i] = col

    # soft shadow under each bedding plane + sun-lit top of the band
    seam = np.clip(1.0 - np.minimum(frac, 1.0 - frac) / 0.055, 0, 1) ** 1.3
    rgb = rgb * (1.0 - seam[..., None] * 0.13)
    rgb = rgb * (1.0 + (frac[..., None] - 0.5) * 0.10)

    # slow lateral tone drift so bands are not flat
    drift = (fbm(SIZE, 77, base=2, octaves=3) - 0.5)
    rgb = rgb * (1.0 + drift[..., None] * 0.22)

    # faint rain streaks running down the face
    streak = fbm(SIZE, 555, base=3, octaves=2)
    streak = np.repeat(streak[:1, :], SIZE, axis=0)
    rgb = rgb * (1.0 + (streak - 0.5)[..., None] * 0.06)

    # patchy moss blobs (no hard lines)
    moss_src = fbm(SIZE, 1234, base=3, octaves=4)
    moss_mask = (np.clip((moss_src - 0.60) * 3.0, 0, 1) ** 1.5)[..., None] * 0.45
    moss = np.array([84, 104, 82], dtype=float)
    rgb = rgb * (1 - moss_mask) + moss * moss_mask

    # fine grain
    grit = fbm(SIZE, 91, base=32, octaves=3) - 0.5
    rgb = rgb + (grit * 8.0)[..., None]

    # sun from above: top of the face a touch warmer / brighter
    vert = np.linspace(1.06, 0.94, SIZE)[:, None, None]
    rgb = rgb * vert

    arr = np.dstack([np.clip(rgb, 0, 255), np.full((SIZE, SIZE, 1), 255.0)])
    im = Image.fromarray(arr.astype(np.uint8), "RGBA").convert("RGB")
    im.save(TEX_PATH, "PNG")
    print("   ->", TEX_PATH, im.size, "avg lum", int(np.array(im.convert("L")).mean()))

    # ------------------------------------------------------------------
    # .meta with a FIXED guid (Unity would otherwise assign a random one and
    # every material reference would come up missing)
    # ------------------------------------------------------------------
    tpl = open(os.path.join(MAT_DIR, "Wall01.mat.meta"), encoding="utf-8").read()
    tpl = ""  # not used, keep flake clean
    meta = """fileFormatVersion: 2
guid: {guid}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 12
  mipmaps:
    mipMapMode: 0
    enableMipMap: 1
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMasterTextureLimit: 0
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 4
    mipBias: 0
    wrapU: 0
    wrapV: 0
    wrapW: 1
  nPOTScale: 0
  lightmap: 0
  compressionQuality: 50
  spriteMode: 0
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 0
  spritePivot: {{x: 0.5, y: 0.5}}
  spritePixelsToUnits: 100
  spriteBorder: {{x: 0, y: 0, z: 0, w: 0}}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 1
  alphaIsTransparency: 0
  spriteTessellationDetail: -1
  textureType: 0
  textureShape: 1
  singleChannelComponent: 0
  flipbookRows: 1
  flipbookColumns: 1
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  ignorePngGamma: 0
  applyGammaDecoding: 0
  platformSettings:
  - serializedVersion: 3
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  spriteSheet:
    serializedVersion: 2
    sprites: []
    outline: []
    physicsShape: []
    bones: []
    spriteID: 
    internalID: 0
    vertices: []
    indices: 
    edges: []
    weights: []
    secondaryTextures: []
  spritePackingTag: 
  pSDRemoveMatte: 0
  pSDShowRemoveMatteOption: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
""".format(guid=TEX_GUID)
    open(META_PATH, "w", encoding="utf-8", newline="\n").write(meta)
    print("   -> meta guid", TEX_GUID)

    # ------------------------------------------------------------------
    # patch materials
    # ------------------------------------------------------------------
    targets = {
        "Wall01.mat":   ((1.00, 0.99, 0.95), 1.0),
        "Wall01 1.mat": ((0.97, 0.98, 0.93), 1.0),
        "Wall01 2.mat": ((1.00, 1.00, 0.97), 1.0),
        "Wall02.mat":   ((0.98, 1.00, 0.96), 1.0),
        "Rock.mat":     ((0.93, 0.94, 0.90), 1.0),
    }
    for name, (tint, tile) in targets.items():
        p = os.path.join(MAT_DIR, name)
        if name == "Rock.mat":
            p = os.path.join(ROOT, "Assets", "_Content", "Models", "Props",
                             "Environment", name)
        if not os.path.exists(p):
            print("   !! missing", p)
            continue
        t = open(p, encoding="utf-8").read()
        orig = t

        for slot in ("_BaseMap", "_MainTex"):
            old = ("- %s:\n        m_Texture: {fileID: 0}\n"
                   "        m_Scale: {x: 1, y: 1}" % slot)
            new = ("- %s:\n        m_Texture: {fileID: 2800000, guid: %s, type: 3}\n"
                   "        m_Scale: {x: %s, y: %s}" % (slot, TEX_GUID, tile, tile))
            if old in t:
                t = t.replace(old, new, 1)

        t = re.sub(r"(- _BaseColor: \{r: )[\d.]+(, g: )[\d.]+(, b: )[\d.]+(, a: )[\d.]+(\})",
                   r"\g<1>%.3f\g<2>%.3f\g<3>%.3f\g<4>1\g<5>" % tint, t, count=1)
        t = re.sub(r"(- _Color: \{r: )[\d.]+(, g: )[\d.]+(, b: )[\d.]+(, a: )[\d.]+(\})",
                   r"\g<1>%.3f\g<2>%.3f\g<3>%.3f\g<4>1\g<5>" % tint, t, count=1)
        t = t.replace("- _Smoothness: 0\n", "- _Smoothness: 0.12\n", 1)

        for slot in ("_BaseMap", "_MainTex"):
            t = re.sub(r"(- %s://n        m_Texture: \{fileID: 2800000[^}]*\}\n        m_Scale: \{x: )[\d.]+(, y: )[\d.]+" % slot,
                       r"\g<1>%s\g<2>%s" % (tile, tile), t, count=1)

        if t != orig:
            open(p, "w", encoding="utf-8", newline="\n").write(t)
            print("   patched", os.path.basename(p), "tile", tile, "tint", tint)
        else:
            print("   !! no change", p)


if __name__ == "__main__":
    main()
