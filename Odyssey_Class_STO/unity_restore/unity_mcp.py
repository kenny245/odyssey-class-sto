"""Unity MCP stdio-bridge client (CoplayDev MCPForUnity framing protocol).

Protocol: connect TCP 127.0.0.1:6400, server sends ASCII line
"WELCOME UNITY-MCP 1 FRAMING=1\\n"; then every message is framed as
8-byte big-endian uint64 length + UTF-8 JSON payload.
Send {"type": "<tool>", "params": {...}} or raw "ping".
Only ONE client connection may be active at a time (a new connection
closes stale ones) — keep a single UnityMCP instance per process.
"""
import socket, json, struct

HOST, PORT = "127.0.0.1", 6400


class UnityMCP:
    def __init__(self, timeout=180):
        self.sock = socket.create_connection((HOST, PORT), timeout=timeout)
        self.sock.settimeout(timeout)
        self.f = self.sock.makefile("rb")
        self.handshake = self.f.readline().decode().strip()

    def _read_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.f.read(n - len(buf))
            if not chunk:
                raise IOError("connection closed")
            buf += chunk
        return buf

    def call(self, tool, params=None):
        payload = json.dumps({"type": tool, "params": params or {}})
        return self._exchange(payload)

    def _exchange(self, payload):
        data = payload.encode()
        self.sock.sendall(struct.pack(">Q", len(data)) + data)
        header = self._read_exact(8)
        (ln,) = struct.unpack(">Q", header)
        body = self._read_exact(ln)
        return json.loads(body.decode())

    def ping(self):
        return self._exchange("ping")

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


if __name__ == "__main__":
    import sys
    m = UnityMCP()
    print("HANDSHAKE:", m.handshake)
    print("PING:", json.dumps(m.ping())[:300])
    tool = sys.argv[1] if len(sys.argv) > 1 else None
    params = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    if tool:
        print(json.dumps(m.call(tool, params), ensure_ascii=False)[:3000])
    m.close()
