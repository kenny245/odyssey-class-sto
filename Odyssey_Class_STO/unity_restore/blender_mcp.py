"""Blender MCP client (blender-mcp addon socket protocol).

Connect TCP 127.0.0.1:9876, send one JSON object
{"type": "execute_code", "params": {"code": "<bpy python>"}},
read the streaming response until it parses as one JSON object:
{"status": "success", "result": {"executed": true, "result": "<captured stdout>"}}
One command per connection is fine; reconnect per call if convenient.
"""
import socket, json

HOST, PORT = "127.0.0.1", 9876


def execute(code, timeout=300):
    """Run bpy python code in the running Blender; return stdout string."""
    s = socket.create_connection((HOST, PORT), timeout=timeout)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    buf = b""
    while True:
        try:
            chunk = s.recv(65536)
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
        try:
            obj = json.loads(buf.decode())
            s.close()
            if obj.get("status") == "success":
                res = obj.get("result") or {}
                if isinstance(res, dict):
                    return res.get("result", "")
                return str(res)
            raise RuntimeError("blender-mcp error: " + json.dumps(obj)[:2000])
        except json.JSONDecodeError:
            continue
    s.close()
    raise RuntimeError("blender-mcp: no complete response, got: " + buf[:500].decode(errors="replace"))


if __name__ == "__main__":
    print(execute("import bpy\nprint('BLENDER', bpy.app.version_string)"))
