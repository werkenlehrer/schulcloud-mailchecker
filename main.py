from playwright.sync_api import sync_playwright
from datetime import datetime
import os
import requests
import json
import sys
import re

# Pfade ermitteln
if getattr(sys, 'frozen', False):
    BASE_PATH = os.path.dirname(sys.executable)
else:
    BASE_PATH = os.path.dirname(__file__)

CONFIG_PATH = os.path.join(BASE_PATH, "config.json")
STATUS_PATH = os.path.join(BASE_PATH, "status.json")

# Config laden
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

LOGIN_URL = config.get("login_url")
USERNAME = config.get("username")
PASSWORD = config.get("password")
TELEGRAM_BOT_TOKEN = config.get("telegram_token")
TELEGRAM_CHAT_ID = config.get("telegram_chat_id")


def today_string():
    return datetime.now().strftime("%Y-%m-%d")


def load_status():
    if not os.path.exists(STATUS_PATH):
        return {}

    try:
        with open(STATUS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_status(status):
    try:
        with open(STATUS_PATH, "w", encoding="utf-8") as f:
            json.dump(status, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Fehler beim Speichern der status.json: {e}")


def already_checked_today():
    if "--force" in sys.argv:
        return False

    status = load_status()
    last_check_date = status.get("last_check_date")

    return last_check_date == today_string()


def mark_checked_today():
    status = load_status()
    status["last_check_date"] = today_string()
    status["last_check_datetime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    save_status(status)


def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }

    try:
        response = requests.post(url, data=payload, timeout=15)
        if not response.ok:
            print(f"Telegram-Fehler: {response.text}")
    except Exception as e:
        print(f"Fehler beim Telegram-Versand: {e}")


def clean_mail_lines(raw_text):
    lines = []

    ignore_words = {
        "heute",
        "gestern",
        "montag",
        "dienstag",
        "mittwoch",
        "donnerstag",
        "freitag",
        "samstag",
        "sonntag"
    }

    for line in raw_text.splitlines():
        line = line.strip()

        if not line:
            continue

        line_lower = line.lower()

        # typische Icon-/Checkbox-Zeichen entfernen
        if len(line) <= 2 and not re.search(r"[A-Za-zÄÖÜäöüß0-9]", line):
            continue

        # reine Uhrzeit entfernen, z. B. 15:15
        if re.match(r"^\d{1,2}:\d{2}$", line):
            continue

        # reines Datum entfernen, z. B. 8.8.2025
        if re.match(r"^\d{1,2}\.\d{1,2}\.\d{4}$", line):
            continue

        # relative Datumsangaben entfernen, z. B. Heute, Gestern
        if line_lower in ignore_words:
            continue

        lines.append(line)

    return lines


def extract_mail_summary(mail_element):
    raw_text = mail_element.inner_text()
    lines = clean_mail_lines(raw_text)

    sender = "Unbekannter Absender"
    subject = "Kein Betreff erkannt"

    if len(lines) >= 1:
        sender = lines[0]

    if len(lines) >= 2:
        subject = lines[1]

    return sender, subject


def build_telegram_mail_message(mail_infos):
    count = len(mail_infos)

    if count == 1:
        message = "📬 Neue Schulcloud-Mail gefunden\n\n"
    else:
        message = f"📬 Neue Schulcloud-Mails gefunden\n\nAnzahl: {count}\n\n"

    for index, mail in enumerate(mail_infos, start=1):
        sender = mail["sender"]
        subject = mail["subject"]

        message += f"{index}. Von: {sender}\n"
        message += f"Betreff: {subject}\n\n"

    return message.strip()


def check_mails():
    if already_checked_today():
        print("Heute wurde bereits geprüft. Das Programm wird beendet.")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        try:
            page.goto(LOGIN_URL)

            page.wait_for_selector('input[name="username"]', timeout=10000)
            page.fill('input[name="username"]', USERNAME)

            page.wait_for_selector('input[name="password"]', timeout=10000)
            page.fill('input[name="password"]', PASSWORD)

            page.wait_for_selector('#kc-login', timeout=10000)
            page.click('#kc-login')

            page.wait_for_url("https://office-sso-tsp.mailbox.org/**", timeout=20000)

            page.wait_for_selector("div.loading-indicator", state="detached", timeout=30000)

            page.wait_for_timeout(3000)

            try:
                page.wait_for_timeout(3000)
                page.wait_for_selector('button[data-id="io.ox/mail"]', timeout=20000)
                page.click('button[data-id="io.ox/mail"]')
            except Exception as e:
                print(f"Mail-Button wurde nicht gefunden: {e}")
                page.screenshot(path=os.path.join(BASE_PATH, "mailbutton_nicht_gefunden.png"))
                raise Exception("Mail-Button nicht gefunden.")

            page.wait_for_selector('text=Posteingang', timeout=15000)
            page.wait_for_timeout(3000)

            unread_mails = page.query_selector_all(".list-item.unread")
            print(f"DEBUG: Anzahl der ungelesenen Mails: {len(unread_mails)}")

            if unread_mails:
                mail_infos = []

                for mail in unread_mails:
                    try:
                        sender, subject = extract_mail_summary(mail)
                        mail_infos.append({
                            "sender": sender,
                            "subject": subject
                        })
                    except Exception as e:
                        print(f"DEBUG: Fehler beim Auslesen einer Mail: {e}")

                if mail_infos:
                    telegram_message = build_telegram_mail_message(mail_infos)
                    send_telegram_message(telegram_message)
                else:
                    send_telegram_message(
                        f"📬 Neue Schulcloud-Mail(s) gefunden.\n\nAnzahl: {len(unread_mails)}"
                    )

            else:
                print("Keine ungelesenen Mails gefunden.")

            mark_checked_today()

        except Exception as e:
            send_telegram_message(f"❌ Fehler beim Prüfen der Schulcloud-Mailbox:\n\n{e}")

        finally:
            browser.close()


if __name__ == "__main__":
    check_mails()