import argparse
import os
import time
from pathlib import Path
from task_queue import TaskQueue
from telegram_transport import TelegramTransport
from desktop_runtime import worker_lock, WorkerBusy


def run(path, transport, test=False):
    with worker_lock(path):
        queue = TaskQueue(path)
        try:
            if test:
                import uuid
                task = queue.enqueue("telegram-test:" + uuid.uuid4().hex,
                                     {"kind":"connection_test","external_action":False})
                transport.notify("CareerEngine: test only. No application will be sent.", task)
            offset = None
            connected = False
            while True:
                try:
                    offset = transport.poll_once(queue, offset)
                    if not connected:
                        print("Telegram connected", flush=True)
                    connected = True
                except RuntimeError:
                    connected = False
                    print("Telegram unavailable; retrying", flush=True)
                    time.sleep(10)
        finally:
            queue.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    path = Path(args.db).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    transport = TelegramTransport(os.environ["CAREERENGINE_TELEGRAM_TOKEN"],
                                  int(os.environ["CAREERENGINE_TELEGRAM_OWNER"]))
    try:
        run(path, transport, args.test)
    except KeyboardInterrupt:
        pass
    except WorkerBusy:
        print("Telegram worker already running for this database", flush=True)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
