# -*- coding: utf-8 -*-
"""Unity v2: copy 4K textures into MCPSandbox, bake 4K MetalSmooth, write .meta (4096),
and re-point the three .mat files to the 4K GUIDs."""
import os, shutil, numpy as np
from PIL import Image

SRC  = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
PTEX = r"D:\unity\MCPSandbox\Assets\Odyssey\Textures"
PMAT = r"D:\unity\MCPSandbox\Assets\Odyssey\Materials"

G = {
    "D4K":   "aa" + "0" * 26 + "b001",
    "N4K":   "aa" + "0" * 26 + "b002",
    "MS4K":  "aa" + "0" * 26 + "b003",
    "L4K":   "aa" + "0" * 26 + "b004",
    "W4K":   "aa" + "0" * 26 + "b005",
    "WF4K":  "aa" + "0" * 26 + "b006",
    "W17":   "aa" + "0" * 26 + "b007",
    "W17F":  "aa" + "0" * 26 + "b008",
}
for k, v in G.items():
    assert len(v) == 32 and all(c in "0123456789abcdef" for c in v), (k, v)

# ---------- 1. copy 4K textures ----------
copies = [
    ("hull_D_4k_enh.png",          "Ship_Mat_Fed_Odyssey_Type1_D_4K.png"),
    ("hull_N_4k.png",              "Ship_Mat_Fed_Odyssey_Type1_N_4K.png"),
    ("hull_L_4k.png",              "Ship_Mat_Fed_Odyssey_Type1_L_4K.png"),
    ("texwords_4k.png",            "Ship_Fed_TexWords_type1_Odyssey_4K.png"),
    ("texwords_4k_flip.png",       "Ship_Fed_TexWords_type1_Odyssey_Flipped_4K.png"),
    ("texwords_1701f_4k.png",      "Ship_Fed_TexWords_type1_1701F_4K.png"),
    ("texwords_1701f_4k_flip.png", "Ship_Fed_TexWords_type1_1701F_Flipped_4K.png"),
]
for s, d in copies:
    shutil.copy2(os.path.join(SRC, s), os.path.join(PTEX, d))
    print("copied", d)

# ---------- 2. bake 4K MetalSmooth from hull_S_4k ----------
s_img = np.asarray(Image.open(os.path.join(SRC, "hull_S_4k.png")).convert("RGB")).astype(np.float32) / 255.0
s = 0.2126 * s_img[..., 0] + 0.7152 * s_img[..., 1] + 0.0722 * s_img[..., 2]
smooth = 1.0 - (1.0 - s) ** 2.0                      # smoothness = 1-(1-S)^2
metal = np.full_like(smooth, 0.10)                    # metallic 0.1 in R
mg = np.stack([metal, np.zeros_like(smooth), np.zeros_like(smooth), smooth], axis=-1)
Image.fromarray((mg * 255).astype(np.uint8), "RGBA").save(
    os.path.join(PTEX, "Ship_Mat_Fed_Odyssey_Type1_MetalSmooth_4K.png"))
print("baked MetalSmooth_4K  smooth mean=%.3f" % float(smooth.mean()))

# ---------- 3. .meta files (maxTextureSize 4096) ----------
def tex_meta(guid, texture_type=0, srgb=1, wrap_u=0, wrap_v=0):
    return f"""fileFormatVersion: 2
guid: {guid}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 12
  mipmaps:
    mipMapMode: 0
    enableMipMap: 1
    sRGBTexture: {srgb}
    linearTexture: {0 if srgb else 1}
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
    flipGreenChannel: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMipmapLimit: 0
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 4096
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 1
    mipBias: 0
    wrapU: {wrap_u}
    wrapV: {wrap_v}
    wrapW: -1
  nPOTScale: 1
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
  textureType: {texture_type}
  textureShape: 1
  singleChannelComponent: 0
  flipbookRows: 1
  flipbookColumns: 1
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  ignorePngGamma: 0
  applyGammaDecoding: 0
  swizzle: 50462976
  cookieLightType: 0
  platformSettings:
  - serializedVersion: 4
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 4096
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    ignorePlatformSupport: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  mipmapLimitGroupName:
  pSDRemoveMatte: 0
  userData:
  assetBundleName:
  assetBundleVariant:
"""

def wmeta(name, content):
    with open(os.path.join(PTEX, name + ".meta"), "w", newline="\n") as f:
        f.write(content)

wmeta("Ship_Mat_Fed_Odyssey_Type1_D_4K.png",          tex_meta(G["D4K"]))
wmeta("Ship_Mat_Fed_Odyssey_Type1_N_4K.png",          tex_meta(G["N4K"], texture_type=1))
wmeta("Ship_Mat_Fed_Odyssey_Type1_MetalSmooth_4K.png", tex_meta(G["MS4K"], srgb=0))
wmeta("Ship_Mat_Fed_Odyssey_Type1_L_4K.png",          tex_meta(G["L4K"]))
wmeta("Ship_Fed_TexWords_type1_Odyssey_4K.png",        tex_meta(G["W4K"]))
wmeta("Ship_Fed_TexWords_type1_Odyssey_Flipped_4K.png", tex_meta(G["WF4K"]))
wmeta("Ship_Fed_TexWords_type1_1701F_4K.png",          tex_meta(G["W17"]))
wmeta("Ship_Fed_TexWords_type1_1701F_Flipped_4K.png",  tex_meta(G["W17F"]))
print("metas written (maxTextureSize=4096)")

# ---------- 4. rewrite .mat files to 4K GUIDs ----------
def tex_ref(guid):
    return f"{{fileID: 2800000, guid: {guid}, type: 3}}"

def patch_mat(path, repl):
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    for old, new in repl.items():
        assert old in txt, (path, old)
        txt = txt.replace(old, new)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print("patched", os.path.basename(path))

OLD = {
    "D":   "aa" + "0" * 26 + "d001",
    "N":   "aa" + "0" * 26 + "a008",
    "MS":  "aa" + "0" * 26 + "a007",
    "L":   "aa" + "0" * 26 + "e004",
    "WR":  "aa" + "0" * 26 + "a005",
    "WFL": "aa" + "0" * 26 + "a010",
}

patch_mat(os.path.join(PMAT, "Odyssey_Hull.mat"), {
    OLD["D"]: G["D4K"], OLD["N"]: G["N4K"], OLD["MS"]: G["MS4K"], OLD["L"]: G["L4K"],
})
# Registry = starboard -> flipped words; RegistryR = port -> normal words.
# Both also gain the 4K normal + 4K emission maps.
patch_mat(os.path.join(PMAT, "Odyssey_Registry.mat"), {
    OLD["WFL"]: G["WF4K"], OLD["N"]: G["N4K"], OLD["L"]: G["L4K"],
})
patch_mat(os.path.join(PMAT, "Odyssey_RegistryR.mat"), {
    OLD["WR"]: G["W4K"], OLD["N"]: G["N4K"], OLD["L"]: G["L4K"],
})
print("DONE swap")
