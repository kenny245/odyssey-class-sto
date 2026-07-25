# Odyssey phase-1: copy assets into MCPSandbox, bake Unity-ready maps, write .meta/.mat files.
import os, shutil, numpy as np
from PIL import Image

SRC = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
TEX = os.path.join(SRC, "textures_for_fbx")
PROJ = r"D:\unity\MCPSandbox\Assets\Odyssey"
PTEX = os.path.join(PROJ, "Textures")
PMAT = os.path.join(PROJ, "Materials")
PSHD = os.path.join(PROJ, "Shaders")
for d in (PROJ, PTEX, PMAT, PSHD):
    os.makedirs(d, exist_ok=True)

# ---------- 1. copy FBX + textures ----------
shutil.copy2(os.path.join(SRC, "Odyssey_Class_EnterpriseF.fbx"), os.path.join(PROJ, "Odyssey_Class_EnterpriseF.fbx"))
copies = {
    "Ship_Mat_Fed_Odyssey_Type1_D.png":  "Ship_Mat_Fed_Odyssey_Type1_D.png",
    "Ship_Mat_Fed_Odyssey_Type1_S.png":  "Ship_Mat_Fed_Odyssey_Type1_S.png",
    "Ship_Mat_Fed_Odyssey_Type1_L.png":  "Ship_Mat_Fed_Odyssey_Type1_L.png",
    "Ship_Mat_Fed_Odyssey_Type1_Nx.png": "Ship_Mat_Fed_Odyssey_Type1_Nx.png",
    "Ship_Fed_TexWords_type1_Odyssey.png": "Ship_Fed_TexWords_type1_Odyssey_Repeat.png",
}
for s, d in copies.items():
    shutil.copy2(os.path.join(TEX, s), os.path.join(PTEX, d))
shutil.copy2(os.path.join(TEX, "Ship_Fed_TexWords_type1_Odyssey.png"), os.path.join(PTEX, "Ship_Fed_TexWords_type1_Odyssey_Mirror.png"))
print("copied fbx + textures")

# ---------- 2. bake standard RGB tangent normal from GA-packed _Nx ----------
nx = np.asarray(Image.open(os.path.join(TEX, "Ship_Mat_Fed_Odyssey_Type1_Nx.png"))).astype(np.float32) / 255.0
x = nx[..., 3] * 2.0 - 1.0   # X stored in alpha
y = nx[..., 1] * 2.0 - 1.0   # Y stored in green
z = np.sqrt(np.clip(1.0 - x * x - y * y, 0.0, 1.0))
n_out = np.stack([(x + 1) / 2, (y + 1) / 2, (z + 1) / 2, np.ones_like(x)], axis=-1)
Image.fromarray((n_out * 255).astype(np.uint8), "RGBA").save(os.path.join(PTEX, "Ship_Mat_Fed_Odyssey_Type1_N.png"))
print("baked normal N.png (OpenGL +Y, RGB)")

# ---------- 3. bake metallic/smoothness map from _S ----------
s_img = np.asarray(Image.open(os.path.join(TEX, "Ship_Mat_Fed_Odyssey_Type1_S.png")).convert("RGB")).astype(np.float32) / 255.0
s = 0.2126 * s_img[..., 0] + 0.7152 * s_img[..., 1] + 0.0722 * s_img[..., 2]
smooth = 1.0 - (1.0 - s) ** 2.0                      # smoothness = 1-(1-S)^2  (Blender roughness=(1-S)^2)
metal = np.full_like(smooth, 0.10)                    # metallic ~0.1 in R
mg = np.stack([metal, np.zeros_like(smooth), np.zeros_like(smooth), smooth], axis=-1)
Image.fromarray((mg * 255).astype(np.uint8), "RGBA").save(os.path.join(PTEX, "Ship_Mat_Fed_Odyssey_Type1_MetalSmooth.png"))
print("baked MetalSmooth.png  smooth mean=%.3f" % float(smooth.mean()))

# ---------- 4. .meta files ----------
G = {
    "D":   "aa" + "0" * 26 + "d001",
    "S":   "aa" + "0" * 26 + "5003",
    "L":   "aa" + "0" * 26 + "e004",
    "Nx":  "aa" + "0" * 26 + "a009",
    "N":   "aa" + "0" * 26 + "a008",
    "MS":  "aa" + "0" * 26 + "a007",
    "WR":  "aa" + "0" * 26 + "a005",
    "WM":  "aa" + "0" * 26 + "a006",
    "FBX": "ff" + "0" * 26 + "fb01",
    "SHD": "cc" + "0" * 26 + "5a01",
    "MH":  "bb" + "0" * 26 + "aa01",
    "MR":  "bb" + "0" * 26 + "aa02",
    "MRR": "bb" + "0" * 26 + "aa03",
}
for _k, _v in G.items():
    assert len(_v) == 32 and all(c in "0123456789abcdef" for c in _v), (_k, _v)

def tex_meta(guid, texture_type=0, srgb=1, wrap_u=-1, wrap_v=-1):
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
  maxTextureSize: 2048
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
    maxTextureSize: 2048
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

def wmeta(folder, name, content):
    with open(os.path.join(folder, name + ".meta"), "w", newline="\n") as f:
        f.write(content)

wmeta(PTEX, "Ship_Mat_Fed_Odyssey_Type1_D.png", tex_meta(G["D"]))
wmeta(PTEX, "Ship_Mat_Fed_Odyssey_Type1_S.png", tex_meta(G["S"]))
wmeta(PTEX, "Ship_Mat_Fed_Odyssey_Type1_L.png", tex_meta(G["L"]))
wmeta(PTEX, "Ship_Mat_Fed_Odyssey_Type1_Nx.png", tex_meta(G["Nx"], texture_type=1))
wmeta(PTEX, "Ship_Mat_Fed_Odyssey_Type1_N.png", tex_meta(G["N"], texture_type=1))
wmeta(PTEX, "Ship_Mat_Fed_Odyssey_Type1_MetalSmooth.png", tex_meta(G["MS"], srgb=0))
wmeta(PTEX, "Ship_Fed_TexWords_type1_Odyssey_Repeat.png", tex_meta(G["WR"], wrap_u=0, wrap_v=0))
wmeta(PTEX, "Ship_Fed_TexWords_type1_Odyssey_Mirror.png", tex_meta(G["WM"], wrap_u=2, wrap_v=2))
print("texture metas written")

# ---------- 5. shader meta ----------
wmeta(PSHD, "OdysseyRegistry.shader", f"""fileFormatVersion: 2
guid: {G['SHD']}
ShaderImporter:
  externalObjects: {{}}
  defaultTextures: []
  nonModifiableTextures: []
  shaderOverrideFeatureSet: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
""")

# ---------- 6. FBX meta with material remap ----------
fbx_meta = f"""fileFormatVersion: 2
guid: {G['FBX']}
ModelImporter:
  serializedVersion: 22200
  internalIDToNameTable: []
  externalObjects:
  - first:
      type: UnityEngine:Material
      assembly: UnityEngine.CoreModule
      name: Hull
    second: {{fileID: 2100000, guid: {G['MH']}, type: 2}}
  - first:
      type: UnityEngine:Material
      assembly: UnityEngine.CoreModule
      name: Registry
    second: {{fileID: 2100000, guid: {G['MR']}, type: 2}}
  - first:
      type: UnityEngine:Material
      assembly: UnityEngine.CoreModule
      name: RegistryR
    second: {{fileID: 2100000, guid: {G['MRR']}, type: 2}}
  materials:
    materialImportMode: 2
    materialName: 0
    materialSearch: 1
    materialLocation: 1
  meshes:
    globalScale: 1
    useFileScale: 1
    useFileUnits: 1
    importCameras: 0
    importLights: 0
    importVisibility: 1
    importBlendShapes: 1
    generateSecondaryUV: 0
    weldVertices: 1
    bakeAxisConversion: 0
    preserveHierarchy: 0
  importAnimation: 0
"""
wmeta(PROJ, "Odyssey_Class_EnterpriseF.fbx", fbx_meta)
print("fbx meta written")

# ---------- 7. material .mat files + metas ----------
def mat_meta(guid):
    return f"""fileFormatVersion: 2
guid: {guid}
NativeFormatImporter:
  externalObjects: {{}}
  mainObjectFileID: 2100000
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""

def tex_ref(guid):
    return f"{{fileID: 2800000, guid: {guid}, type: 3}}"

hull_mat = f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: Odyssey_Hull
  m_Shader: {{fileID: 46, guid: 0000000000000000f000000000000000, type: 0}}
  m_Parent: {{fileID: 0}}
  m_ModifiedSerializedProperties: 0
  m_ValidKeywords:
  - _EMISSION
  - _METALLICGLOSSMAP
  - _NORMALMAP
  m_InvalidKeywords: []
  m_LightmapFlags: 2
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
    - _MainTex:
        m_Texture: {tex_ref(G['D'])}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _BumpMap:
        m_Texture: {tex_ref(G['N'])}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _MetallicGlossMap:
        m_Texture: {tex_ref(G['MS'])}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _EmissionMap:
        m_Texture: {tex_ref(G['L'])}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _OcclusionMap:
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
    - _ParallaxMap:
        m_Texture: {{fileID: 0}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    m_Floats:
    - _BumpScale: 1
    - _Cutoff: 0.5
    - _DstBlend: 0
    - _GlossMapScale: 1
    - _Glossiness: 0.5
    - _GlossyReflections: 1
    - _Metallic: 0.1
    - _Mode: 0
    - _OcclusionStrength: 1
    - _Parallax: 0.02
    - _SmoothnessTextureChannel: 0
    - _SpecularHighlights: 1
    - _SrcBlend: 1
    - _UVSec: 0
    - _ZWrite: 1
    m_Colors:
    - _Color: {{r: 1, g: 1, b: 1, a: 1}}
    - _EmissionColor: {{r: 2.5, g: 2.5, b: 2.5, a: 1}}
  m_BuildTextureStacks: []
"""

def registry_mat(name, words_guid, scale_x=1):
    return f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {name}
  m_Shader: {{fileID: 4800000, guid: {G['SHD']}, type: 3}}
  m_Parent: {{fileID: 0}}
  m_ModifiedSerializedProperties: 0
  m_ValidKeywords: []
  m_InvalidKeywords: []
  m_LightmapFlags: 2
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
    - _MainTex:
        m_Texture: {tex_ref(words_guid)}
        m_Scale: {{x: {scale_x}, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _BumpMap:
        m_Texture: {tex_ref(G['N'])}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _EmissionMap:
        m_Texture: {tex_ref(G['L'])}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    m_Floats:
    - _EmissionStrength: 2.5
    - _Glossiness: 0.35
    - _Metallic: 0.1
    m_Colors:
    - _HullGray: {{r: 0.71, g: 0.72, b: 0.74, a: 1}}
    - _TextColor: {{r: 0.02, g: 0.02, b: 0.025, a: 1}}
  m_BuildTextureStacks: []
"""

# Registry  = starboard (+X) -> FLIPPED words (guid a010, baked by _phase1b_registry_fix.py;
#             its UV island is U-mirrored inside [0,1] so a pre-mirrored texture is the deterministic fix)
# RegistryR = port (-X)      -> normal Repeat words
# NOTE: final on-disk state is produced by _phase1b_registry_fix.py (authoritative).
with open(os.path.join(PMAT, "Odyssey_Hull.mat"), "w", newline="\n") as f: f.write(hull_mat)
with open(os.path.join(PMAT, "Odyssey_Registry.mat"), "w", newline="\n") as f: f.write(registry_mat("Odyssey_Registry", G["WR"]))
with open(os.path.join(PMAT, "Odyssey_RegistryR.mat"), "w", newline="\n") as f: f.write(registry_mat("Odyssey_RegistryR", G["WR"]))
wmeta(PMAT, "Odyssey_Hull.mat", mat_meta(G["MH"]))
wmeta(PMAT, "Odyssey_Registry.mat", mat_meta(G["MR"]))
wmeta(PMAT, "Odyssey_RegistryR.mat", mat_meta(G["MRR"]))
print("materials written")
print("DONE phase1")
