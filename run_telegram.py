import argparse
import os
import time
from pathlib import Path
from task_queue import TaskQueue
from telegram_transport import TelegramTransport

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    path = Path(args.db).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    transport = TelegramTransport(os.environ["CAREERENGINE_TELEGRAM_TOKEN"],
                                  int(os.environ["CAREERENGINE_TELEGRAM_OWNER"]))
    queue = TaskQueue(path)
    try:
        if args.test:
            import uuid
            task = queue.enqueue("telegram-test:" + uuid.uuid4().hex,
                                 {"kind":"connection_test","external_action":False})
            transport.notify("CareerEngine: test only. No application will be sent.", task)
        offset = None
        while True:
            try:
                offset = transport.poll_once(queue, offset)
            except RuntimeError:
                print("Telegram unavailable; retrying", flush=True)
                time.sleep(10)
    except KeyboardInterrupt:
        pass
    finally:
        queue.close()

if __name__ == "__main__":
    main()
