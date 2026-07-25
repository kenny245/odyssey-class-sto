# -*- coding: utf-8 -*-
"""Read Blender bpy code from _code.py (or argv[1]) and run it via blender-mcp."""
import sys, io
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

src = sys.argv[1] if len(sys.argv) > 1 else "_code.py"
timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 300
with open(src, "r", encoding="utf-8") as f:
    code = f.read()
try:
    out = execute(code, timeout=timeout)
    print(out)
except Exception as e:
    print("MCP_CALL_FAILED:", e)
    sys.exit(1)
