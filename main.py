
import os
import time
import json
import logging
import urllib.request

TOKEN = os.getenv("RUBIKA_TOKEN", "").strip()

API_URL = f"https://botapi.rubika.ir/v3/{TOKEN}"

START_MESSAGE = """بنده Alone هسم و زیاد روبیکایی نیستم سه ماه یه بار میام توش🦦
اگر کاری داشید میتونید تلگرام بگید 🦦چنل تلگرام هم خاسید بیاید🦦👍

آیدی تلگرام :
@Alone_LOR_6

آیدی چنل تلگرام:
@Alone_0648
"""

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def api_request(method, data=None):
    request = urllib.request.Request(
        f"{API_URL}/{method}",
        data=json.dumps(
            data or {},
            ensure_ascii=False
        ).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(
            response.read().decode("utf-8")
        )

    if result.get("status") != "OK":
        raise RuntimeError(str(result))

    return result.get("data") or {}


def send_start(chat_id):
    api_request("sendMessage", {
        "chat_id": chat_id,
        "text": START_MESSAGE
    })

    logging.info("Welcome message sent")


def process_update(update):
    update_type = update.get("type")
    chat_id = update.get("chat_id")

    if not chat_id:
        return

    if update_type == "StartedBot":
        send_start(chat_id)
        return

    if update_type == "NewMessage":
        message = update.get("new_message") or {}

        if message.get("sender_type") == "Bot":
            return

        text = (message.get("text") or "").strip().lower()

        if text in ["/start", "start"]:
            send_start(chat_id)


def main():
    if not TOKEN:
        raise SystemExit("RUBIKA_TOKEN is missing!")

    logging.info("ALONE BOT STARTED")

    offset = None

    while True:
        try:
            params = {"limit": 100}

            if offset:
                params["offset_id"] = offset

            result = api_request("getUpdates", params)

            updates = result.get("updates") or []

            for update in updates:
                try:
                    process_update(update)
                except Exception:
                    logging.exception("Update processing error")

            next_offset = result.get("next_offset_id")

            if next_offset:
                offset = next_offset

            if len(updates) < 100:
                time.sleep(2.5)

        except KeyboardInterrupt:
            logging.info("Bot stopped")
            break

        except Exception:
            logging.exception("Connection error")
            time.sleep(10)


if __name__ == "__main__":
    main()
