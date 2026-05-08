import tkinter as tk
import json
import os
import requests
import webbrowser
import subprocess
import sys

CONFIG_PATH = "config.json"
LOGIN_URL = "https://www.schulportal-thueringen.de/email-login"
AUTHOR_NAME = "Torsten Montag, Dipl. Betriebswirt, Regelschullehrer"
AUTHOR_URL = "https://www.torstenmontag.de"
AUTOSTART_BAT_NAME = "Schulcloud-Mailchecker-Autostart.bat"
START_DELAY_SECONDS = 300


def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


BASE_PATH = get_base_path()


def get_startup_folder():
    return os.path.join(
        os.environ["APPDATA"],
        r"Microsoft\Windows\Start Menu\Programs\Startup"
    )


def set_status(message, status_type="info"):
    colors = {
        "success": {
            "bg": "#e6f4ea",
            "fg": "#137333",
            "prefix": "✅ "
        },
        "error": {
            "bg": "#fce8e6",
            "fg": "#c5221f",
            "prefix": "❌ "
        },
        "warning": {
            "bg": "#fff4e5",
            "fg": "#b06000",
            "prefix": "⚠️ "
        },
        "info": {
            "bg": "#e8f0fe",
            "fg": "#174ea6",
            "prefix": "ℹ️ "
        }
    }

    style = colors.get(status_type, colors["info"])
    text = style["prefix"] + message

    top_status_label.config(
        text=text,
        bg=style["bg"],
        fg=style["fg"]
    )


def toggle_password_visibility():
    if show_password_var.get():
        password_entry.config(show="")
    else:
        password_entry.config(show="*")


def save_config(show_success=True, close_after_save=False):
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    telegram_token = token_entry.get().strip()
    telegram_chat_id = chatid_entry.get().strip()

    if not username:
        set_status("Bitte geben Sie den Schulcloud-Benutzernamen ein.", "error")
        return False

    if not password:
        set_status("Bitte geben Sie das Schulcloud-Passwort ein.", "error")
        return False

    if not telegram_token:
        set_status("Bitte geben Sie den Telegram Bot Token ein.", "error")
        return False

    if not telegram_chat_id:
        set_status("Bitte geben Sie die Telegram Chat-ID ein oder ermitteln Sie diese automatisch.", "error")
        return False

    config = {
        "username": username,
        "password": password,
        "telegram_token": telegram_token,
        "telegram_chat_id": telegram_chat_id,
        "login_url": LOGIN_URL,
        "start_delay_minutes": 5,
        "max_checks_per_day": 1
    }

    try:
        config_path = os.path.join(BASE_PATH, CONFIG_PATH)

        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)

        if show_success:
            set_status("Die Konfiguration wurde erfolgreich gespeichert. Der Mailchecker kann jetzt gestartet werden.", "success")

        if close_after_save:
            root.after(1500, root.destroy)

        return True

    except Exception as e:
        set_status(f"Speichern fehlgeschlagen: {e}", "error")
        return False


def test_bot_token():
    telegram_token = token_entry.get().strip()

    if not telegram_token:
        set_status("Bitte geben Sie zuerst den Telegram Bot Token ein.", "error")
        return

    set_status("Bot Token wird geprüft ...", "info")
    root.update_idletasks()

    url = f"https://api.telegram.org/bot{telegram_token}/getMe"

    try:
        response = requests.get(url, timeout=10)
        data = response.json()

        if data.get("ok"):
            bot_name = data.get("result", {}).get("username", "unbekannt")
            set_status(f"Bot Token ist gültig. Gefundener Bot: @{bot_name}", "success")
        else:
            set_status("Bot Token konnte nicht geprüft werden. Bitte prüfen Sie, ob der Token vollständig kopiert wurde.", "error")

    except Exception as e:
        set_status(f"Bot Token konnte nicht geprüft werden: {e}", "error")


def get_chat_id():
    telegram_token = token_entry.get().strip()

    if not telegram_token:
        set_status("Bitte geben Sie zuerst den Telegram Bot Token ein.", "error")
        return

    set_status("Chat-ID wird automatisch ermittelt ...", "info")
    root.update_idletasks()

    url = f"https://api.telegram.org/bot{telegram_token}/getUpdates"

    try:
        response = requests.get(url, timeout=10)
        data = response.json()

        if not data.get("ok"):
            set_status("Telegram hat keine gültige Antwort geliefert. Bitte prüfen Sie den Bot Token.", "error")
            return

        updates = data.get("result", [])

        if not updates:
            set_status(
                "Keine Chat-ID gefunden. Öffnen Sie Ihren Bot in Telegram, schreiben Sie /start oder Test und klicken Sie danach erneut auf „Chat-ID automatisch ermitteln“.",
                "warning"
            )
            return

        last_update = updates[-1]
        chat_id = last_update.get("message", {}).get("chat", {}).get("id")

        if chat_id:
            chatid_entry.delete(0, tk.END)
            chatid_entry.insert(0, str(chat_id))
            set_status(f"Chat-ID wurde erfolgreich ermittelt: {chat_id}", "success")
        else:
            set_status("In der Telegram-Antwort wurde keine Chat-ID gefunden. Bitte schreiben Sie dem Bot zuerst eine Nachricht.", "error")

    except Exception as e:
        set_status(f"Chat-ID konnte nicht ermittelt werden: {e}", "error")


def send_test_message():
    telegram_token = token_entry.get().strip()
    telegram_chat_id = chatid_entry.get().strip()

    if not telegram_token:
        set_status("Bitte geben Sie zuerst den Telegram Bot Token ein.", "error")
        return

    if not telegram_chat_id:
        set_status("Bitte geben Sie zuerst die Telegram Chat-ID ein oder ermitteln Sie diese automatisch.", "error")
        return

    set_status("Testnachricht wird gesendet ...", "info")
    root.update_idletasks()

    url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
    payload = {
        "chat_id": telegram_chat_id,
        "text": "✅ Testnachricht vom Schulcloud-Mailchecker.\n\nTelegram ist korrekt eingerichtet."
    }

    try:
        response = requests.post(url, data=payload, timeout=10)

        if response.ok:
            set_status("Testnachricht wurde erfolgreich gesendet. Bitte prüfen Sie Telegram.", "success")
        else:
            set_status(f"Testnachricht konnte nicht gesendet werden: {response.text}", "error")

    except Exception as e:
        set_status(f"Testnachricht konnte nicht gesendet werden: {e}", "error")


def create_local_starter_bat():
    python_exe = sys.executable
    main_py = os.path.join(BASE_PATH, "main.py")
    bat_path = os.path.join(BASE_PATH, "mailchecker_starter.bat")

    if not os.path.exists(main_py):
        raise FileNotFoundError(f"main.py wurde nicht gefunden: {main_py}")

    bat_content = f'''@echo off
cd /d "{BASE_PATH}"
"{python_exe}" "{main_py}"
exit
'''

    with open(bat_path, "w", encoding="utf-8") as f:
        f.write(bat_content)

    return bat_path


def setup_autostart():
    if not save_config(show_success=False):
        return

    try:
        startup_folder = get_startup_folder()
        autostart_bat_path = os.path.join(startup_folder, AUTOSTART_BAT_NAME)

        python_exe = sys.executable
        main_py = os.path.join(BASE_PATH, "main.py")

        if not os.path.exists(main_py):
            set_status(f"main.py wurde nicht gefunden: {main_py}", "error")
            return

        bat_content = f'''@echo off
timeout /t {START_DELAY_SECONDS} /nobreak >nul
cd /d "{BASE_PATH}"
"{python_exe}" "{main_py}"
exit
'''

        with open(autostart_bat_path, "w", encoding="utf-8") as f:
            f.write(bat_content)

        create_local_starter_bat()

        set_status(
            "Automatische Prüfung wurde eingerichtet. Der Mailchecker startet künftig ca. 5 Minuten nach der Windows-Anmeldung. Maximal einmal pro Tag.",
            "success"
        )

    except Exception as e:
        set_status(f"Autostart konnte nicht eingerichtet werden: {e}", "error")


def delete_autostart():
    try:
        startup_folder = get_startup_folder()
        autostart_bat_path = os.path.join(startup_folder, AUTOSTART_BAT_NAME)

        if os.path.exists(autostart_bat_path):
            os.remove(autostart_bat_path)
            set_status("Die automatische Prüfung wurde aus dem Windows-Autostart entfernt.", "success")
        else:
            set_status("Es wurde keine Autostart-Datei gefunden. Möglicherweise war die automatische Prüfung nicht eingerichtet.", "warning")

    except Exception as e:
        set_status(f"Autostart konnte nicht gelöscht werden: {e}", "error")


def run_mailchecker_now():
    if not save_config(show_success=False):
        return

    try:
        main_py = os.path.join(BASE_PATH, "main.py")

        if not os.path.exists(main_py):
            set_status(f"main.py wurde nicht gefunden: {main_py}", "error")
            return

        subprocess.Popen([sys.executable, main_py, "--force"], cwd=BASE_PATH)
        set_status("Mailchecker wurde zum Test gestartet. Bitte prüfen Sie Telegram.", "success")

    except Exception as e:
        set_status(f"Mailchecker konnte nicht gestartet werden: {e}", "error")


def load_existing_config():
    config_path = os.path.join(BASE_PATH, CONFIG_PATH)

    if not os.path.exists(config_path):
        return

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        username_entry.insert(0, config.get("username", ""))
        password_entry.insert(0, config.get("password", ""))
        token_entry.insert(0, config.get("telegram_token", ""))
        chatid_entry.insert(0, config.get("telegram_chat_id", ""))

        set_status("Bestehende Konfiguration wurde geladen.", "info")

    except Exception:
        set_status("Bestehende config.json konnte nicht sauber geladen werden.", "warning")


def create_section(parent, title):
    frame = tk.LabelFrame(
        parent,
        text=title,
        font=("Arial", 11, "bold"),
        padx=14,
        pady=12
    )
    frame.pack(fill="x", padx=18, pady=10)
    return frame


def create_label(parent, text):
    label = tk.Label(parent, text=text, anchor="w", justify="left", font=("Arial", 10))
    label.pack(fill="x", pady=(6, 2))
    return label


def create_entry(parent, show=None):
    entry = tk.Entry(parent, width=70, show=show, font=("Arial", 10))
    entry.pack(fill="x", pady=(0, 8), ipady=4)
    return entry


def create_help_box(parent, text):
    label = tk.Label(
        parent,
        text=text,
        justify="left",
        anchor="w",
        wraplength=700,
        bg="#f3f5f7",
        padx=12,
        pady=10,
        font=("Arial", 9)
    )
    label.pack(fill="x", pady=(4, 10))
    return label


def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def open_author_website(event=None):
    webbrowser.open_new(AUTHOR_URL)


root = tk.Tk()
root.title("Schulcloud-Mailchecker einrichten")
root.geometry("820x940")
root.minsize(760, 720)
root.resizable(True, True)

top_frame = tk.Frame(root)
top_frame.pack(fill="x")

top_status_label = tk.Label(
    top_frame,
    text="ℹ️ Willkommen. Bitte füllen Sie die Felder aus und richten Sie Telegram ein.",
    justify="left",
    anchor="w",
    wraplength=780,
    bg="#e8f0fe",
    fg="#174ea6",
    padx=14,
    pady=10,
    font=("Arial", 10)
)
top_status_label.pack(fill="x", padx=10, pady=(10, 4))

canvas = tk.Canvas(root, borderwidth=0)
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
scroll_frame = tk.Frame(canvas)

scroll_frame.bind(
    "<Configure>",
    lambda event: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")


def resize_canvas_content(event):
    canvas.itemconfig(canvas_window, width=event.width)


canvas.bind("<Configure>", resize_canvas_content)
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

canvas.bind_all("<MouseWheel>", on_mousewheel)

header = tk.Frame(scroll_frame)
header.pack(fill="x", padx=18, pady=(12, 8))

title_label = tk.Label(
    header,
    text="Schulcloud-Mailchecker",
    font=("Arial", 22, "bold")
)
title_label.pack()

subtitle_label = tk.Label(
    header,
    text="Einrichtungsassistent für automatische Telegram-Benachrichtigungen",
    font=("Arial", 11)
)
subtitle_label.pack(pady=(4, 12))

intro_text = (
    "Dieses Programm prüft automatisch, ob neue ungelesene Schulcloud-Mails vorhanden sind.\n"
    "Wenn neue Mails gefunden werden, erhalten Sie eine Telegram-Nachricht mit Absender und Betreff."
)

intro_label = tk.Label(
    header,
    text=intro_text,
    justify="center",
    wraplength=720,
    font=("Arial", 10)
)
intro_label.pack()

section_login = create_section(scroll_frame, "1. Schulcloud-Zugangsdaten")

create_label(section_login, "Benutzername Schulcloud:")
username_entry = create_entry(section_login)

create_label(section_login, "Passwort Schulcloud:")
password_entry = create_entry(section_login, show="*")

show_password_var = tk.BooleanVar(value=False)
show_password_check = tk.Checkbutton(
    section_login,
    text="Passwort anzeigen",
    variable=show_password_var,
    command=toggle_password_visibility,
    anchor="w",
    font=("Arial", 9)
)
show_password_check.pack(fill="x", pady=(0, 8))

privacy_text = (
    "🔒 Datenschutz & Zugangsdaten\n\n"
    "Ihre Schulcloud-Zugangsdaten werden ausschließlich lokal auf diesem Computer in der Datei config.json gespeichert.\n\n"
    "Das Programm enthält keine Funktion, die Ihre Schulcloud-Zugangsdaten an Torsten Montag, eine zentrale Datenbank oder einen fremden Server überträgt.\n\n"
    "Die Zugangsdaten werden nur verwendet, um sich automatisch über die normale Schulcloud-Weboberfläche anzumelden und nach ungelesenen Mails zu suchen.\n\n"
    "Wichtig: Für den Login werden Ihre Zugangsdaten technisch an die Schulcloud-Anmeldeseite übermittelt – genau wie bei einer normalen manuellen Anmeldung im Browser."
)
create_help_box(section_login, privacy_text)

section_telegram = create_section(scroll_frame, "2. Telegram einrichten")

telegram_help = (
    "Kurzanleitung:\n\n"
    "1. Telegram auf dem Smartphone oder PC installieren und öffnen\n"
    "2. In Telegram nach @BotFather suchen\n"
    "3. /newbot schreiben und den Anweisungen folgen\n"
    "4. Den erhaltenen Bot Token hier eintragen\n"
    "5. Den eigenen Bot in Telegram öffnen\n"
    "6. Auf START klicken oder /start schreiben\n"
    "7. Dem Bot eine kurze Nachricht schreiben, z. B. Test\n"
    "8. Danach hier auf „Chat-ID automatisch ermitteln“ klicken\n"
    "9. Anschließend mit „Testnachricht senden“ prüfen, ob alles funktioniert"
)
create_help_box(section_telegram, telegram_help)

telegram_privacy_text = (
    "Hinweis zu Telegram:\n\n"
    "Per Telegram werden keine vollständigen Mailinhalte versendet.\n"
    "Die Benachrichtigung enthält nur Absender und Betreff neuer ungelesener Mails.\n\n"
    "Antworten auf Schulmails erfolgen weiterhin im offiziellen Schulcloud-Postfach."
)
create_help_box(section_telegram, telegram_privacy_text)

create_label(section_telegram, "Telegram Bot Token:")
token_entry = create_entry(section_telegram)

button_frame_token = tk.Frame(section_telegram)
button_frame_token.pack(fill="x", pady=(2, 10))

tk.Button(
    button_frame_token,
    text="Bot Token prüfen",
    command=test_bot_token,
    height=2,
    font=("Arial", 10, "bold")
).pack(side="left", fill="x", expand=True, padx=(0, 6))

tk.Button(
    button_frame_token,
    text="Chat-ID automatisch ermitteln",
    command=get_chat_id,
    height=2,
    font=("Arial", 10, "bold")
).pack(side="left", fill="x", expand=True, padx=(6, 0))

create_label(section_telegram, "Telegram Chat-ID:")
chatid_entry = create_entry(section_telegram)

tk.Button(
    section_telegram,
    text="Testnachricht senden",
    command=send_test_message,
    height=2,
    bg="#1f6feb",
    fg="white",
    font=("Arial", 11, "bold")
).pack(fill="x", pady=(6, 4))

section_schedule = create_section(scroll_frame, "3. Automatische Prüfung")

schedule_help = (
    "Der Mailchecker wird automatisch gestartet, wenn Sie sich bei Windows anmelden.\n"
    "Nach der Anmeldung wartet das Programm ca. 5 Minuten, damit Windows, Internet und Hintergrunddienste vollständig geladen sind.\n\n"
    "Die Prüfung erfolgt maximal einmal pro Tag.\n"
    "Wenn der Rechner an einem Tag nicht eingeschaltet wird, findet an diesem Tag keine automatische Prüfung statt."
)
create_help_box(section_schedule, schedule_help)

button_frame_schedule = tk.Frame(section_schedule)
button_frame_schedule.pack(fill="x", pady=(6, 6))

tk.Button(
    button_frame_schedule,
    text="Automatische Prüfung einrichten",
    command=setup_autostart,
    height=2,
    bg="#0b8043",
    fg="white",
    font=("Arial", 10, "bold")
).pack(side="left", fill="x", expand=True, padx=(0, 6))

tk.Button(
    button_frame_schedule,
    text="Automatische Prüfung löschen",
    command=delete_autostart,
    height=2,
    font=("Arial", 10, "bold")
).pack(side="left", fill="x", expand=True, padx=(6, 0))

tk.Button(
    section_schedule,
    text="Mailchecker jetzt testen",
    command=run_mailchecker_now,
    height=2,
    bg="#1f6feb",
    fg="white",
    font=("Arial", 10, "bold")
).pack(fill="x", pady=(6, 4))

section_save = tk.Frame(scroll_frame)
section_save.pack(fill="x", padx=18, pady=(10, 14))

tk.Button(
    section_save,
    text="Konfiguration speichern",
    command=lambda: save_config(show_success=True, close_after_save=True),
    bg="green",
    fg="white",
    height=2,
    font=("Arial", 13, "bold")
).pack(fill="x", pady=(8, 10))

section_credit = tk.LabelFrame(
    scroll_frame,
    text="Hinweis & Lizenz",
    font=("Arial", 10, "bold"),
    padx=14,
    pady=10
)
section_credit.pack(fill="x", padx=18, pady=(0, 20))

credit_text_1 = tk.Label(
    section_credit,
    text=f"© {AUTHOR_NAME}",
    font=("Arial", 10, "bold"),
    anchor="w"
)
credit_text_1.pack(fill="x")

credit_link = tk.Label(
    section_credit,
    text=AUTHOR_URL,
    font=("Arial", 10, "underline"),
    fg="#1f6feb",
    cursor="hand2",
    anchor="w"
)
credit_link.pack(fill="x", pady=(2, 6))
credit_link.bind("<Button-1>", open_author_website)

license_text = (
    "Dieses Programm darf kostenlos genutzt, kopiert und weitergegeben werden – "
    "zum Beispiel per USB-Stick, Download-Link oder innerhalb des Kollegiums. "
    "Es gibt kein Abo, keine versteckten Kosten und keine kommerzielle Verpflichtung.\n\n"
    "Das Programm arbeitet lokal auf Ihrem Windows-PC. Es gibt keine Registrierung, kein Benutzerkonto beim Herausgeber, kein Tracking und keine zentrale Speicherung Ihrer Schulcloud-Zugangsdaten.\n\n"
    "Der Quellcode liegt offen im Programmordner und kann von technisch interessierten Nutzern eingesehen werden.\n\n"
    "Das Programm ist ein inoffizielles Hilfstool und kein offizielles Produkt der Schulcloud oder des Schulportals."
)

license_label = tk.Label(
    section_credit,
    text=license_text,
    justify="left",
    wraplength=700,
    font=("Arial", 9),
    fg="#444444"
)
license_label.pack(fill="x")

load_existing_config()

root.mainloop()