import queue
import socket
import threading
from Shared.constants import MSG_DISCONNECTED, MSG_ERROR
from Shared.protocol import encode_message, recv_message


class NetworkClient:
    def __init__(self):
        self.sock = None
        self.connected = False
        self.incoming = queue.Queue()
        self.send_lock = threading.Lock()

    def connect(self, host: str, port: int):
        self.disconnect()
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        s.connect((host, port))
        s.settimeout(None)
        self.sock = s
        self.connected = True
        threading.Thread(target=self._listen, daemon=True).start()

    def send(self, payload: dict):
        if not self.connected or not self.sock:
            return
        try:
            data = encode_message(payload)
            with self.send_lock:
                self.sock.sendall(data)
        except OSError:
            self.connected = False
            self.incoming.put({"type": MSG_ERROR, "message": "Lost connection to server."})

    def _listen(self):
        try:
            while self.connected and self.sock:
                msg = recv_message(self.sock)
                if msg is None:
                    break
                self.incoming.put(msg)
        except OSError:
            pass
        finally:
            self.connected = False
            self.incoming.put({"type": MSG_DISCONNECTED})

    def disconnect(self):
        self.connected = False
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
