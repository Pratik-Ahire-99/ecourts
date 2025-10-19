import os
import time
import json
import requests
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ---------------------------
# Setup Selenium Driver
# ---------------------------
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get("https://newdelhi.dcourts.gov.in/cause-list-%e2%81%84-daily-board/")
wait = WebDriverWait(driver, 15)

# ---------------------------
# Input Parameters
# ---------------------------
print("Enter Case Details (leave blank if not applicable):")
cnr = input("CNR: ").strip()
case_type = input("Case Type: ").strip()
case_no = input("Case Number: ").strip()
case_year = input("Case Year: ").strip()
date_option = input("Check for 'today' or 'tomorrow': ").strip().lower()
download_pdf_option = input("Download PDFs? (yes/no): ").strip().lower()
download_full_option = input("Download entire cause list for selected date? (yes/no): ").strip().lower()

# Determine date to check
if date_option == "today":
    date_str = datetime.now().strftime("%m/%d/%Y")
elif date_option == "tomorrow":
    date_str = (datetime.now() + timedelta(days=1)).strftime("%m/%d/%Y")
else:
    date_str = date_option  # allow user to directly enter a date

# ---------------------------
# Set Date (readonly input)
# ---------------------------
def select_date(date_str):
    date_input = wait.until(EC.presence_of_element_located((By.ID, "date")))
    driver.execute_script(f"arguments[0].value = '{date_str}';", date_input)
    driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", date_input)
    time.sleep(5)  # wait for table to load

select_date(date_str)

# ---------------------------
# Parse Results
# ---------------------------
def parse_results(cnr="", case_type="", case_no="", case_year=""):
    results = []
    try:
        table_body = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "table tbody")))
        rows = table_body.find_elements(By.TAG_NAME, "tr")
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 2:
                serial_no = cells[0].text.strip()
                court_name = cells[1].text.strip()
                cnr_text = cells[2].text.strip() if len(cells) > 2 else ""
                case_text = cells[3].text.strip() if len(cells) > 3 else ""

                # Skip empty rows
                if not serial_no and not court_name:
                    continue

                match = True
                # Filter based on inputs
                if cnr and cnr != cnr_text:
                    match = False
                if case_type and case_type not in case_text:
                    match = False
                if case_no and case_no not in case_text:
                    match = False
                if case_year and case_year not in case_text:
                    match = False

                if match:
                    result = {"Serial No": serial_no, "Court Name": court_name, "CNR": cnr_text, "Case": case_text}
                    if cnr and cnr == cnr_text:
                        result["Highlight"] = "✅ Your Case"
                    results.append(result)
    except:
        pass
    return results

results = parse_results(cnr, case_type, case_no, case_year)

# ---------------------------
# Save Results
# ---------------------------
def save_results(results, filename):
    if results:
        with open(filename, "w") as f:
            json.dump(results, f, indent=4)
        print(f"Results saved to {filename}")
    else:
        print("No results found.")

filename = f"cause_list_{date_str.replace('/', '-')}.json"
for r in results:
    print(r)
save_results(results, filename)

# ---------------------------
# Download PDFs
# ---------------------------
def download_pdfs():
    pdf_links = driver.find_elements(By.CSS_SELECTOR, "a[href$='.pdf']")
    if not pdf_links:
        print("No PDFs found on this page.")
        return
    os.makedirs("pdfs", exist_ok=True)
    for link in pdf_links:
        url = link.get_attribute("href")
        filename = os.path.join("pdfs", url.split("/")[-1])
        r = requests.get(url)
        with open(filename, "wb") as f:
            f.write(r.content)
        print(f"Downloaded: {filename}")

if download_pdf_option.lower().startswith("y"):
    download_pdfs()

# ---------------------------
# Optionally download full cause list
# ---------------------------
if download_full_option.lower().startswith("y"):
    full_list_file = f"full_cause_list_{date_str.replace('/', '-')}.json"
    all_rows = parse_results()  # no filters, get all
    save_results(all_rows, full_list_file)

# ---------------------------
# Finish
# ---------------------------
driver.quit()
print("Done!")
