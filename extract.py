import urllib.request
import re
import json

url = "https://docs.google.com/forms/d/e/1FAIpQLSf4v7GeTmZMqqWA_GSWVOa8A6otU3bHXtNGqqK1fxKOiWJ3TA/viewform"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
html = urllib.request.urlopen(req).read().decode('utf-8')

match = re.search(r'var FB_PUBLIC_LOAD_DATA_ = (.*?);</script>', html, re.DOTALL)
if match:
    data_str = match.group(1)
    try:
        data = json.loads(data_str)
        # Form details
        print("Form Title:", data[1][8])
        print("Form Description:", data[1][0])
        print("="*40)
        
        # Form Questions
        # The questions are usually at data[1][1]
        questions = data[1][1]
        if questions:
            for q in questions:
                q_id = q[0]
                q_title = q[1]
                q_type = q[3]
                q_options = []
                if len(q) > 4 and q[4] and isinstance(q[4], list):
                    for item in q[4]:
                        if len(item) > 1 and isinstance(item[1], list):
                            for opt in item[1]:
                                if isinstance(opt, list) and len(opt) > 0:
                                    q_options.append(opt[0])
                print(f"Title: {q_title}")
                print(f"Type (ID: {q_type}): {['Short Answer', 'Paragraph', 'Multiple Choice', 'Dropdown', 'Checkboxes'][q_type] if q_type < 5 else q_type}")
                if q_options:
                    print(f"Options: {q_options}")
                print("-"*40)
    except Exception as e:
        print("Error parsing JSON:", e)
else:
    print("Could not find form data in HTML.")
