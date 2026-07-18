import csv
import json
import time
import random
import threading
from flask import Flask, jsonify, Response
from playwright.sync_api import sync_playwright

# ──────────────────── Config ────────────────────
URL = "https://forms.gle/TbURFBXBp4oqRzEY8"
CSV_FILE = "patients_data.csv"
JS_FILE  = "data.js"

import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
bot_lock = threading.Lock()          # prevent double-clicks

# ──────────────────── Data helpers ────────────────────
def load_data():
    data = []
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    return data, list(data[0].keys())

def save_data(data, headers):
    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)

    ui_data = [[d[key] for key in headers] for d in data]
    js_content  = f"var exactColumns = {json.dumps(list(headers))};\n"
    js_content += f"var rawData = {json.dumps(ui_data)};\n"
    with open(JS_FILE, 'w', encoding='utf-8') as f:
        f.write(js_content)

# ──────────────────── Form Filler ────────────────────
def fill_form(page, record):
    page.wait_for_selector('div[role="listitem"]')
    list_items = page.locator('div[role="listitem"]').all()

    for item in list_items:
        text_content = item.inner_text()
        # Normalize all whitespace (including \xa0 non-breaking space) for matching
        import re as _re
        text_norm = _re.sub(r'\s+', ' ', text_content.replace('\xa0', ' '))

        matched_key = None
        for key in record.keys():
            if key in ('ID', 'Status'):
                continue
            key_norm = _re.sub(r'\s+', ' ', key.replace('\xa0', ' '))
            if key_norm in text_norm:
                matched_key = key
                break

        if not matched_key:
            continue

        answer = str(record[matched_key])
        if not answer:
            continue

        radios     = item.locator('div[role="radio"]')
        checkboxes = item.locator('div[role="checkbox"]')

        if radios.count() > 0 or checkboxes.count() > 0:
            answer_stripped = answer.strip()
            safe   = answer.replace('"', '\\"')
            safe_s = answer_stripped.replace('"', '\\"')

            # 1️⃣ exact data-value
            opt = item.locator(
                f'div[role="radio"][data-value="{safe}"],'
                f'div[role="checkbox"][data-value="{safe}"]'
            )
            # 2️⃣ stripped data-value
            if opt.count() == 0:
                opt = item.locator(
                    f'div[role="radio"][data-value="{safe_s}"],'
                    f'div[role="checkbox"][data-value="{safe_s}"]'
                )

            if opt.count() > 0:
                opt.first.click()
            else:
                # 3️⃣ span text fallback
                for span in item.locator("span").all():
                    try:
                        if span.inner_text().strip() == answer_stripped:
                            span.click()
                            break
                    except:
                        pass
        else:
            text_input = item.locator('input[type="text"], textarea')
            if text_input.count() > 0:
                text_input.first.fill("")
                text_input.first.type(answer, delay=random.randint(30, 80))

# ──────────────────── Bot: submit batch ────────────────────
def run_batch(count):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                           "AppleWebKit/537.36 (KHTML, like Gecko) "
                           "Chrome/115.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 900}
            )
            page = context.new_page()

            for i in range(count):
                data, headers = load_data()
                pending = [d for d in data if d['Status'] == 'Pending']
                
                if not pending:
                    print("কোনো Pending রেকর্ড নেই! সব শেষ হয়ে গেছে ✅")
                    break

                record = pending[0]
                rid = record['ID']

                print(f"--- Processing {i+1}/{count}: {rid} ---")
                page.goto(URL)
                page.wait_for_timeout(random.randint(500, 1000))

                try:
                    fill_form(page, record)
                    page.wait_for_timeout(random.randint(300, 600))

                    # ── Click Submit ──
                    submit = page.locator(
                        'div[role="button"]:has(span:text-is("Submit")),'
                        'div[role="button"]:has(span:text-is("জমা দিন"))'
                    )
                    if submit.count() > 0:
                        submit.first.click()
                    else:
                        raise Exception("Submit button পাওয়া যায়নি")

                    # ── Wait for redirect ──
                    page.wait_for_url("**/formResponse*", timeout=15000)
                    
                    # ── 10 Second Wait User Requested ──
                    page.wait_for_timeout(10000)

                    # ── Mark Done ──
                    for d in data:
                        if d['ID'] == rid:
                            d['Status'] = 'Done'
                            break
                    save_data(data, headers)
                    print(f"✅ {rid} সফলভাবে সাবমিট হয়েছে!")

                except Exception as e:
                    page.screenshot(path=f"error_{rid}.png", full_page=True)
                    print(f"❌ {rid} সাবমিট ব্যর্থ: {e}")
                    break # Stop batch on error

                # If not the last iteration, wait just 5-10 seconds
                if i < count - 1:
                    delay_ms = random.randint(5000, 10000)
                    print(f"⏳ {delay_ms//1000} সেকেন্ড অপেক্ষা করা হচ্ছে পরবর্তী ফর্মের জন্য...")
                    page.wait_for_timeout(delay_ms)

            browser.close()
    finally:
        bot_lock.release()

# ──────────────────── Flask Routes ────────────────────
@app.route("/")
def index():
    filepath = os.path.join(BASE_DIR, "index.html")
    with open(filepath, 'r', encoding='utf-8') as f:
        return Response(f.read(), mimetype='text/html')

@app.route("/data.js")
def data_js():
    filepath = os.path.join(BASE_DIR, "data.js")
    with open(filepath, 'r', encoding='utf-8') as f:
        return Response(f.read(), mimetype='application/javascript')

from flask import request

@app.route("/run-bot", methods=["POST"])
def handle_run_bot():
    if not bot_lock.acquire(blocking=False):
        return jsonify({"ok": False, "msg": "বট এখন রান হচ্ছে, অপেক্ষা করুন..."}), 429

    try:
        req_data = request.get_json(force=True, silent=True) or {}
        runs = int(req_data.get("runs", 1))
        threading.Thread(target=run_batch, args=(runs,)).start()
        return jsonify({"ok": True, "msg": f"✅ {runs}টি রেকর্ড অটো-সাবমিট শুরু হয়েছে। ক্রোম উইন্ডো খেয়াল করুন!"})
    except Exception as e:
        bot_lock.release()
        return jsonify({"ok": False, "msg": f"ত্রুটি: {str(e)}"})

@app.route("/stats")
def stats():
    data, _ = load_data()
    p = sum(1 for d in data if d['Status'] == 'Pending')
    done = sum(1 for d in data if d['Status'] == 'Done')
    return jsonify({"pending": p, "done": done})

# ──────────────────── Start ────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  🚀  Server চালু হচ্ছে: http://localhost:8080")
    print("  ব্রাউজারে গিয়ে 'Run Bot' বাটনে ক্লিক করুন")
    print("=" * 50)
    app.run(host="127.0.0.1", port=8080, debug=False)

