import json
import struct

MAX_FRAME_SIZE = 10 * 1024 * 1024


def encode_message(payload: dict) -> bytes:
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    header = struct.pack("!I", len(raw))
    return header + raw


def recv_exact(conn, n: int):
    buf = bytearray()
    while len(buf) < n:
        chunk = conn.recv(n - len(buf))
        if not chunk:
            return None
        buf.extend(chunk)
    return bytes(buf)


def recv_message(conn):
    header = recv_exact(conn, 4)
    if not header:
        return None
    (msg_len,) = struct.unpack("!I", header)
    if msg_len <= 0 or msg_len > MAX_FRAME_SIZE:
        return None
    body = recv_exact(conn, msg_len)
    if not body:
        return None
    return json.loads(body.decode("utf-8"))
