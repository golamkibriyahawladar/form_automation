"""
Diagnostic: Open the form, fill it, then pause so you can manually inspect
what's happening before/after submit.
"""
from playwright.sync_api import sync_playwright
import csv, time

URL = "https://forms.gle/TbURFBXBp4oqRzEY8"

def load_first_record():
    with open("patients_data.csv", 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return next(reader)

record = load_first_record()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=500)
    page = browser.new_page()
    page.goto(URL)
    page.wait_for_timeout(3000)
    
    # Get all list items
    page.wait_for_selector('div[role="listitem"]')
    items = page.locator('div[role="listitem"]').all()
    
    print(f"Total form questions found: {len(items)}")
    print(f"Record keys: {list(record.keys())}")
    print()
    
    # Try to match and fill each question
    for idx, item in enumerate(items):
        text = item.inner_text()[:80]
        
        matched_key = None
        for key in record.keys():
            if key in ('ID', 'Status'):
                continue
            if key in item.inner_text():
                matched_key = key
                break
        
        answer = record.get(matched_key, '') if matched_key else ''
        
        radios = item.locator('div[role="radio"]')
        checkboxes = item.locator('div[role="checkbox"]')
        text_inputs = item.locator('input[type="text"], textarea')
        
        status = "MATCHED" if matched_key else "NO MATCH"
        print(f"Q{idx}: [{status}] key={matched_key}")
        print(f"       text={text}...")
        print(f"       answer={answer}")
        print(f"       radios={radios.count()} checkboxes={checkboxes.count()} textinputs={text_inputs.count()}")
        
        if matched_key and answer:
            if radios.count() > 0 or checkboxes.count() > 0:
                answer_stripped = answer.strip()
                # Try data-value
                opt = item.locator(f'div[role="radio"][data-value="{answer_stripped}"], div[role="checkbox"][data-value="{answer_stripped}"]')
                if opt.count() > 0:
                    opt.first.click()
                    print(f"       ✅ Clicked via data-value")
                else:
                    # Try span text
                    clicked = False
                    for span in item.locator("span").all():
                        try:
                            if span.inner_text().strip() == answer_stripped:
                                span.click()
                                clicked = True
                                print(f"       ✅ Clicked via span text")
                                break
                        except:
                            pass
                    if not clicked:
                        print(f"       ❌ COULD NOT CLICK: '{answer}'")
                        # Print all available options
                        all_radios = item.locator('div[role="radio"]').all()
                        for r in all_radios:
                            print(f"          available: {repr(r.get_attribute('data-value'))}")
            else:
                if text_inputs.count() > 0:
                    text_inputs.first.fill(answer)
                    print(f"       ✅ Typed text")
                else:
                    print(f"       ❌ No input found")
        print()
    
    # Now try to find and describe all buttons
    print("=" * 50)
    print("BUTTONS ON PAGE:")
    all_buttons = page.locator('div[role="button"]').all()
    for i, btn in enumerate(all_buttons):
        btn_text = btn.inner_text().strip()
        print(f"  Button {i}: '{btn_text}'")
    
    # Try clicking submit
    print("\nAttempting submit...")
    submit = page.locator('div[role="button"]:has(span:text-is("Submit")), div[role="button"]:has(span:text-is("জমা দিন"))')
    print(f"Submit locator count: {submit.count()}")
    
    if submit.count() > 0:
        submit.first.click()
        print("Clicked submit! Waiting 10s...")
        page.wait_for_timeout(10000)
        print(f"Current URL after submit: {page.url}")
    
    # Check for validation errors
    errors = page.locator('div[class*="error"], span[class*="error"]').all()
    print(f"\nVisible errors on page: {len(errors)}")
    for e in errors:
        try:
            print(f"  Error: {e.inner_text()}")
        except:
            pass
    
    page.screenshot(path="diag_final.png", full_page=True)
    print("\nScreenshot saved to diag_final.png")
    print("Keeping browser open for 30s for manual inspection...")
    page.wait_for_timeout(30000)
    browser.close()
