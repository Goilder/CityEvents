"""Start the loopback API and open CityEvents in a native desktop window."""

import socket
import sys
from threading import Thread
from time import monotonic, sleep

import uvicorn

from cityevents_backend.app.main import app
from cityevents_flet.main import run

HOST = "127.0.0.1"
PORT = 8000


def main() -> None:
    """Run the desktop client until its window closes, then stop the API."""
    with socket.socket() as listener:
        try:
            listener.bind((HOST, PORT))
        except OSError as error:
            raise SystemExit(
                f"Не удалось запустить API на {HOST}:{PORT}. "
                "Если API уже запущен, откройте клиент командой "
                "python -m cityevents_flet.main."
            ) from error
        # A windowed Windows executable has no console streams for Uvicorn.
        logging_options = {"log_config": None, "access_log": False}
        if sys.stdout is not None and sys.stderr is not None:
            logging_options = {}
        server = uvicorn.Server(
            uvicorn.Config(app, host=HOST, port=PORT, **logging_options)
        )
        worker = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = monotonic() + 10
            while not server.started and worker.is_alive() and monotonic() < deadline:
                sleep(0.05)
            if not server.started:
                raise SystemExit("Локальный API CityEvents не запустился.")
            run(base_url=f"http://{HOST}:{PORT}")
        finally:
            server.should_exit = True
            worker.join(timeout=5)


if __name__ == "__main__":
    main()
