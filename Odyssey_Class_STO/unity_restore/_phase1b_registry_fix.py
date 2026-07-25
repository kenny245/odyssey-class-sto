# Bake horizontally-flipped texwords for the starboard registry material, write its meta,
# and rewrite both registry .mat files with clean final state.
import os
from PIL import Image, ImageOps

PTEX = r"D:\unity\MCPSandbox\Assets\Odyssey\Textures"
PMAT = r"D:\unity\MCPSandbox\Assets\Odyssey\Materials"

src = Image.open(os.path.join(PTEX, "Ship_Fed_TexWords_type1_Odyssey_Repeat.png"))
flip = ImageOps.mirror(src)
flip.save(os.path.join(PTEX, "Ship_Fed_TexWords_type1_Odyssey_Flipped.png"))
print("flipped saved")

G_WR = "aa" + "0" * 26 + "a005"   # Repeat words
G_FL = "aa" + "0" * 26 + "a010"   # Flipped words
G_N  = "aa" + "0" * 26 + "a008"   # baked normal
G_L  = "aa" + "0" * 26 + "e004"   # emission
G_SHD = "cc" + "0" * 26 + "5a01"

meta = f"""fileFormatVersion: 2
guid: {G_FL}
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
    wrapU: 0
    wrapV: 0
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
with open(os.path.join(PTEX, "Ship_Fed_TexWords_type1_Odyssey_Flipped.png.meta"), "w", newline="\n") as f:
    f.write(meta)

def registry_mat(name, words_guid):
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
  m_Shader: {{fileID: 4800000, guid: {G_SHD}, type: 3}}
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
        m_Texture: {{fileID: 2800000, guid: {words_guid}, type: 3}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _BumpMap:
        m_Texture: {{fileID: 2800000, guid: {G_N}, type: 3}}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _EmissionMap:
        m_Texture: {{fileID: 2800000, guid: {G_L}, type: 3}}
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

# Registry  = starboard (+X) -> FLIPPED words (its UV island is U-mirrored in [0,1])
# RegistryR = port (-X)      -> normal Repeat words
with open(os.path.join(PMAT, "Odyssey_Registry.mat"), "w", newline="\n") as f:
    f.write(registry_mat("Odyssey_Registry", G_FL))
with open(os.path.join(PMAT, "Odyssey_RegistryR.mat"), "w", newline="\n") as f:
    f.write(registry_mat("Odyssey_RegistryR", G_WR))
print("registry mats rewritten")
