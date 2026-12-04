# -*- coding: utf-8 -*-
"""给默认皮肤换一身"登山者"行头 —— 这次是真的会生效。

上一轮为什么没变化：
  `_Content/Prefab/CharacterSkins/Default/Skin_*.mat` 这 5 个材质在整个工程里
  没有任何地方引用。角色真正用的是 `_Content/Skins.asset` 里 "default" 那一条，
  它指向 Char_Full.fbx 的**内嵌材质**（guid: d7d51f0c..., type: 3），
  内嵌材质没法单独改。所以只改那 5 个 orphan .mat，画面一点变化都没有。

这一轮的做法：
  1. 新建 5 个独立 .mat（固定 GUID），带一张极轻的布料细节贴图；
  2. 备份 Skins.asset，只把 "default" 这一条的材质引用换掉；
  3. 其他皮肤（cat/dino/panda/...）一个字都不动。

部位映射来自 FBX 的 Connections：
  Body_Full  <- Jeans, Tshirt      => BodyMaterials[0]=Jeans, [1]=Tshirt
  L/R_Arm    <- Skin,  Tshirt      => ArmMaterials[0]=Skin,   [1]=Tshirt
  L/R_Leg    <- ?,     Jeans, ?    => LegMaterials[0]=Jeans, [1]/[2]=鞋

配色（sRGB）：
  上衣  深岳青  #1D5F57
  长裤  石板蓝  #62748A
  皮肤  保持原色 #DE8B55（要跟没被换掉的头/手一致）
  鞋面  皮革棕  #5A3A26
  鞋底  近黑    #241A13

运行： python _uitools/wangchuan/gen_char_outfit.py
"""
import os
import re
import shutil

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.join(ROOT, "Assets/_Content/Prefab/CharacterSkins/WangChuan")
SKINS_ASSET = os.path.join(ROOT, "Assets/_Content/Skins.asset")
BACKUP_DIR = os.path.join(ROOT, "_uitools/wangchuan/_bak_skin_asset")

TEX_GUID = "b2c3d4e5f60718293a4b5c6d7e8f9012"
TEX_NAME = "TEX_Outfit_Detail.png"

URP_LIT = "933532a4fcc9baf4fa0491de14d08ed7"

# name, guid, sRGB hex, smoothness
MATS = [
    ("WC_Tshirt", "a1b2c3d4e5f607182930000000000001", "#1D5F57", 0.18),
    ("WC_Jeans",  "a1b2c3d4e5f607182930000000000002", "#62748A", 0.12),
    ("WC_Shoe",   "a1b2c3d4e5f607182930000000000003", "#5A3A26", 0.26),
    ("WC_Sole",   "a1b2c3d4e5f607182930000000000004", "#241A13", 0.30),
]

# Skins.asset 里 "default" 那一条的旧引用 -> 新材质
SWAP = {
    "4889210747406939824": MATS[0][1],    # Tshirt（body[1] + arm[1]）
    "-6614231756092104008": MATS[1][1],   # Jeans（body[0] + leg[0]）
    "-5243988174349660497": MATS[2][1],   # 鞋 A
    "-1580535799172915004": MATS[3][1],   # 鞋 B
}

MAT_TMPL = """%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {name}
  m_Shader: {{fileID: 4800000, guid: {shader}, type: 3}}
  m_Parent: {{fileID: 0}}
  m_ModifiedSerializedProperties: 0
  m_ValidKeywords: []
  m_InvalidKeywords: []
  m_LightmapFlags: 4
  m_EnableInstancingVariants: 0
  m_DoubleSidedGI: 0
  m_CustomRenderQueue: -1
  stringTagMap:
    RenderType: Opaque
  disabledShaderPasses: []
  m_LockedProperties: 
  m_SavedProperties:
    serializedVersion: 3
    m_TexEnvs:
    - _BaseMap:
        m_Texture: {{fileID: 2800000, guid: {tex}, type: 3}}
        m_Scale: {{x: 3, y: 3}}
        m_Offset: {{x: 0, y: 0}}
    - _BumpMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _DetailAlbedoMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _DetailMask:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _DetailNormalMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _EmissionMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _MainTex:
        m_Texture: {{fileID: 2800000, guid: {tex}, type: 3}}
        m_Scale: {{x: 3, y: 3}}
        m_Offset: {{x: 0, y: 0}}
    - _MetallicGlossMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _OcclusionMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _ParallaxMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _SpecGlossMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - unity_Lightmaps:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - unity_LightmapsInd:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - unity_ShadowMasks:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    m_Ints: []
    m_Floats:
    - _AlphaClip: 0
    - _AlphaToMask: 0
    - _Blend: 0
    - _BlendModePreserveSpecular: 1
    - _BumpScale: 1
    - _ClearCoatMask: 0
    - _ClearCoatSmoothness: 0
    - _Cull: 2
    - _Cutoff: 0.5
    - _DetailAlbedoMapScale: 1
    - _DetailNormalMapScale: 1
    - _DstBlend: 0
    - _DstBlendAlpha: 0
    - _EnvironmentReflections: 1
    - _GlossMapScale: 0
    - _Glossiness: 0
    - _GlossyReflections: 0
    - _Metallic: 0
    - _OcclusionStrength: 1
    - _Parallax: 0.005
    - _QueueOffset: 0
    - _ReceiveShadows: 1
    - _Smoothness: {smooth}
    - _SmoothnessTextureChannel: 0
    - _SpecularHighlights: 1
    - _SrcBlend: 1
    - _SrcBlendAlpha: 1
    - _Surface: 0
    - _WorkflowMode: 1
    - _ZWrite: 1
    m_Colors:
    - _BaseColor: {{r: {r}, g: {g}, b: {b}, a: 1}}
    - _Color: {{r: {r}, g: {g}, b: {b}, a: 1}}
    - _EmissionColor: {{r: 0, g: 0, b: 0, a: 1}}
    - _SpecColor: {{r: 0.19999996, g: 0.19999996, b: 0.19999996, a: 1}}
  m_BuildTextureStacks: []
--- !u!114 &5679338191734242897
MonoBehaviour:
  m_ObjectHideFlags: 11
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: d0353a89b1f911e48b9e16bdc9f2e058, type: 3}}
  m_Name: 
  m_EditorClassIdentifier: 
  version: 7
"""

MAT_META = """fileFormatVersion: 2
guid: {guid}
NativeFormatImporter:
  externalObjects: {{}}
  mainObjectFileID: 2100000
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""

TEX_META = """fileFormatVersion: 2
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
  maxTextureSize: 512
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 2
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
    maxTextureSize: 512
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
"""


def s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex2lin(h):
    h = h.lstrip("#")
    return [round(s2l(int(h[i:i + 2], 16) / 255.0), 8) for i in (0, 2, 4)]


def make_detail_texture(path):
    """极轻的布料/皮革细节：均值接近白，起伏只有 ±6%，不会脏、不会抢色。"""
    n = 256
    rng = np.random.default_rng(7)
    xs = np.arange(n) / n

    # 双向细纹（斜纹布）
    weave = (np.sin(xs[None, :] * np.pi * 128) *
             np.sin(xs[:, None] * np.pi * 128) * 0.5 + 0.5)
    # 低频色斑
    low = rng.random((16, 16))
    low = np.array(Image.fromarray((low * 255).astype(np.uint8)).resize(
        (n, n), Image.BICUBIC), dtype=float) / 255.0
    # 高频颗粒（用小网格放大，避免逐像素随机导致 PNG 压不下去）
    g0 = rng.random((n // 4, n // 4))
    grain = np.array(Image.fromarray((g0 * 255).astype(np.uint8)).resize(
        (n, n), Image.BICUBIC), dtype=float) / 255.0

    v = 0.94 + weave * 0.030 + (low - 0.5) * 0.045 + (grain - 0.5) * 0.05
    v = np.clip(v, 0, 1)
    gray = (v * 255).astype(np.uint8)
    img = Image.merge("RGB", [Image.fromarray(gray)] * 3)
    img.save(path, "PNG", optimize=True)
    print("  贴图 ->", os.path.basename(path), img.size,
          "mean=%.1f" % float(gray.mean()))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---------------- 1. 细节贴图 ----------------
    tex_path = os.path.join(OUT_DIR, TEX_NAME)
    make_detail_texture(tex_path)
    with open(tex_path + ".meta", "w", encoding="utf-8", newline="\n") as f:
        f.write(TEX_META.format(guid=TEX_GUID))

    # ---------------- 2. 材质 ----------------
    for name, guid, hexcol, smooth in MATS:
        r, g, b = hex2lin(hexcol)
        p = os.path.join(OUT_DIR, name + ".mat")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(MAT_TMPL.format(name=name, shader=URP_LIT, tex=TEX_GUID,
                                    r=r, g=g, b=b, smooth=smooth))
        with open(p + ".meta", "w", encoding="utf-8", newline="\n") as f:
            f.write(MAT_META.format(guid=guid))
        print("  材质 ->", name, hexcol, "linear=(%.4f, %.4f, %.4f)" % (r, g, b))

    # ---------------- 3. 改 Skins.asset 的 default 条目 ----------------
    txt = open(SKINS_ASSET, encoding="utf-8").read()
    os.makedirs(BACKUP_DIR, exist_ok=True)
    shutil.copy2(SKINS_ASSET, os.path.join(BACKUP_DIR, "Skins.asset.bak"))

    start = txt.index("- SkinId: default")
    end = txt.index("- SkinId: cat")
    block = txt[start:end]
    new_block = block
    changed = 0
    for old_id, new_guid in SWAP.items():
        pat = "{fileID: %s, guid: d7d51f0c054bb3940adb7a75f38dcbb8, type: 3}" % old_id
        rep = "{fileID: 2100000, guid: %s, type: 2}" % new_guid
        n = new_block.count(pat)
        new_block = new_block.replace(pat, rep)
        changed += n
        print("  替换 %-24s x%d" % (old_id, n))
    txt = txt[:start] + new_block + txt[end:]
    open(SKINS_ASSET, "w", encoding="utf-8", newline="\n").write(txt)
    print("  Skins.asset default 条目替换 %d 处（备份在 %s）"
          % (changed, os.path.relpath(BACKUP_DIR, ROOT)))


if __name__ == "__main__":
    main()
