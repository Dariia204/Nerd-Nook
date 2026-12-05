from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from src.db import get_connection, init_db
from src.rentals import RentalError, request_rental


class NerdNookHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: dict | list) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path == "/rentals":
            conn = get_connection()
            try:
                rows = conn.execute("SELECT * FROM rentals ORDER BY id ASC").fetchall()
                self._send_json(200, [dict(r) for r in rows])
            finally:
                conn.close()
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        if self.path != "/rentals":
            self._send_json(404, {"error": "Not found"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"

        try:
            data = json.loads(body)
            reader_id = int(data["readerId"])
            comic_issue_id = int(data["comicIssueId"])
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            self._send_json(400, {"error": "Invalid payload: expected readerId and comicIssueId"})
            return

        conn = get_connection()
        try:
            result = request_rental(conn, reader_id=reader_id, comic_issue_id=comic_issue_id)
            self._send_json(201, result)
        except RentalError as err:
            self._send_json(err.status_code, {"error": err.message})
        finally:
            conn.close()

    def log_message(self, format: str, *args) -> None:
        return


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    conn = get_connection()
    init_db(conn)
    conn.close()

    server = ThreadingHTTPServer((host, port), NerdNookHandler)
    print(f"NerdNook API running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()