# Odyssey Class Starship — STO Asset Restoration

A comprehensive restoration of the **Odyssey Class Star Cruiser** from *Star Trek Online*, featuring extracted game assets rebuilt in **Blender** and **Unity** with 4K PBR textures and the ship's bridge interior.

![Odyssey Class Preview](Odyssey_Class_STO/models/odyssey_wireframe_preview.png)

---

## Project Structure

```
├── Odyssey_Class_STO/
│   ├── models/                  # 3D model exports
│   │   ├── obj/                 # OBJ format (LOD0 high / LOD1 low)
│   │   ├── ply/                 # PLY format
│   │   └── bridge/              # Bridge interior OBJ parts
│   ├── raw/                     # Original game assets (.mset, .wtex, .htex)
│   │   ├── models/              # MSET model containers
│   │   └── textures/            # DXT-compressed textures (hull, winpods, UI, bridge)
│   ├── textures/                # Decoded PNG textures
│   │   ├── hull/                # Hull PBR maps (D/Nx/L/S)
│   │   ├── winpods/             # Window pod textures
│   │   └── bonus/               # Bridge & UI textures
│   └── unity_restore/           # Restoration workspace
│       ├── Odyssey_Class_EnterpriseF.blend   # ⬇ Blender scene
│       ├── Odyssey_Class_EnterpriseF.fbx     # ⬇ FBX export
│       ├── Odyssey_Class_EnterpriseF.fbm/    # ⬇ FBX embedded textures
│       ├── tex_4k/              # 4K upscaled PBR textures
│       │   └── intermediate/    # 8K intermediates & enhancement candidates
│       ├── reverse/             # Reverse-engineering scripts & docs
│       │   ├── mset/            # MSET format parser
│       │   └── texwords/        # Registry text decoder
│       ├── realesrgan/          # Real-ESRGAN upscaling toolchain
│       ├── refs360/             # Reference images (game, show, wiki)
│       └── *.py                 # Blender/Unity MCP automation scripts
├── odyssey_tex_work/
│   ├── scripts/                 # Texture processing utilities
│   └── previews/                # Texture preview renders
└── sto_research/
    ├── MSET-Decompiler-master/  # Original MSET decompiler source
    └── *.jpg                    # Reference screenshots
```

---

## Downloadable Model Files

### Blender Scene
| File | Size | Description |
|------|------|-------------|
| [`unity_restore/Odyssey_Class_EnterpriseF.blend`](Odyssey_Class_STO/unity_restore/Odyssey_Class_EnterpriseF.blend) | 957 KB | Full Blender scene with PBR materials, lighting, and camera setup |

### FBX (Universal 3D Exchange)
| File | Size | Description |
|------|------|-------------|
| [`unity_restore/Odyssey_Class_EnterpriseF.fbx`](Odyssey_Class_STO/unity_restore/Odyssey_Class_EnterpriseF.fbx) | 1.2 MB | FBX export with applied transforms (+Y up) |
| `unity_restore/Odyssey_Class_EnterpriseF.fbm/` | ~57 MB | Embedded texture folder for the FBX |

### OBJ (Wavefront)
| File | Size | Description |
|------|------|-------------|
| [`models/obj/Odyssey_Class_LOD0_high.obj`](Odyssey_Class_STO/models/obj/Odyssey_Class_LOD0_high.obj) | 3.9 MB | High-detail mesh (~25K vertices) |
| [`models/obj/Odyssey_Class_LOD1_low.obj`](Odyssey_Class_STO/models/obj/Odyssey_Class_LOD1_low.obj) | 2.1 MB | Game LOD1 mesh |

### PLY (Stanford Polygon)
| File | Size | Description |
|------|------|-------------|
| [`models/ply/Odyssey_Class_LOD0_high.ply`](Odyssey_Class_STO/models/ply/Odyssey_Class_LOD0_high.ply) | 1.2 MB | High-detail mesh |
| [`models/ply/Odyssey_Class_LOD1_low.ply`](Odyssey_Class_STO/models/ply/Odyssey_Class_LOD1_low.ply) | 625 KB | Game LOD1 mesh |

### Bridge Interior
| Location | Description |
|----------|-------------|
| [`models/bridge/`](Odyssey_Class_STO/models/bridge/) | 65+ OBJ parts: saucer, struts, consoles, LCARS panels, transporter, viewscreen, etc. |

The [Yorktown Bridge asset pack](Yorktown_Bridge_STO/README.md) includes a Blender scene assembled from the STO map's 544 static placements, individual OBJ meshes, and decoded textures.

---

## 4K PBR Texture Maps

Final 4K textures located in `unity_restore/tex_4k/`:

| Map | File | Resolution |
|-----|------|------------|
| **Diffuse (Albedo)** | `hull_D_4k.png` | 4096×4096 |
| **Diffuse Enhanced** | `hull_D_4k_enh.png` | 4096×4096 |
| **Normal** | `hull_N_4k.png` | 4096×4096 |
| **Specular / Smoothness** | `hull_S_4k.png` | 4096×4096 |
| **Emissive (Windows)** | `hull_L_4k.png` | 4096×4096 |
| Registry Text | `texwords_4k.png` | 4096×4096 |
| Deflector | `deflector_base.png` / `deflector_emit.png` | — |

---

## Restoration Pipeline

This project reverse-engineers STO's proprietary formats to reconstruct a production-ready starship model:

1. **Extraction** — Parse `.mset` container files via [MSET-Decompiler](sto_research/MSET-Decompiler-master/) (C#) and custom Python scripts to extract geometry and textures
2. **Texture Decoding** — Decode DXT-compressed `.wtex` / `.htex` files to PNG; upscale to 4K via Real-ESRGAN
3. **Blender Assembly** — Import geometry, assign PBR materials (Principled BSDF), fix normals, verify UVs, align registry decals
4. **Unity Import** — FBX → Unity Standard shader with PBR maps; scene dressing with lighting
5. **Iteration** — Compare against in-game screenshots and show reference; multiple rounds of refinement

The automation scripts under `unity_restore/` use **MCP (Model Context Protocol)** to drive both Blender and Unity programmatically with zero manual UI clicks.

---

## Requirements

- **Blender** 5.2.0 LTS (or later)
- **Unity** 6000.3+ (Built-in Render Pipeline)
- Python 3.x with `numpy`, `Pillow`
- Real-ESRGAN (for texture upscaling — included in `realesrgan/`)

---

## Credits

- **Star Trek Online** assets © Cryptic Studios / DECA Games
- MSET decompiler based on [JohnCena.MSet](https://github.com/enn-na/JohnCena.MSet)
- Texture upscaling powered by [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)
- Reference images from STO Wiki, TrekCentral, and Eaglemoss

---

*This is a fan restoration project for archival and educational purposes. All Star Trek and Star Trek Online trademarks are property of their respective owners.*
