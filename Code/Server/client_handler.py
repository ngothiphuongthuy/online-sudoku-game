import threading
from Shared.protocol import encode_message, recv_message


class ClientHandler(threading.Thread):
    def __init__(self, conn, addr, server):
        super().__init__(daemon=True)
        self.conn = conn
        self.addr = addr
        self.server = server
        self.username = None
        self.room_code = None
        self.send_lock = threading.Lock()
        self.alive = True

    def send(self, payload: dict):
        if not self.alive:
            return
        try:
            data = encode_message(payload)
            with self.send_lock:
                self.conn.sendall(data)
        except OSError:
            self.alive = False

    def run(self):
        self.server.logger.info("Client connected from %s", self.addr)
        try:
            while self.alive:
                msg = recv_message(self.conn)
                if msg is None:
                    break
                self.server.handle_message(self, msg)
        except Exception as exc:
            self.server.logger.error("Error handling %s: %s", self.addr, exc)
        finally:
            self.alive = False
            self.server.disconnect_client(self)
            try:
                self.conn.close()
            except OSError:
                pass
            self.server.logger.info("Client disconnected %s (%s)", self.addr, self.username)
