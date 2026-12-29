import time
import json
import winreg
import random
import re
from bs4 import BeautifulSoup
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

def get_chrome_version():
    """Detects the installed Chrome version by checking the Windows Registry."""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\\Google\\Chrome\\BLBeacon")
        version, _ = winreg.QueryValueEx(key, "version")
        main_version = int(version.split('.')[0])
        print(f"✅ Automatically detected Chrome version: {main_version}")
        return main_version
    except Exception:
        print("⚠️ Could not automatically detect Chrome version.")
        return None

def scrape_calcutta_high_court(case_type_text, case_num, case_yr, chrome_version):
    """Scrapes the Calcutta High Court website, clicks view, and scrapes details."""
    options = uc.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--start-maximized")

    print("🚀 Initializing undetected_chromedriver for Calcutta HC...")
    driver = None
    try:
        driver = uc.Chrome(version_main=chrome_version, options=options)
        # Using a longer implicit wait can sometimes help with dynamic pages.
        driver.implicitly_wait(5)
    except Exception as e:
        print(f"❌ CRITICAL: Failed to initialize the driver. Error: {e}")
        return None

    wait = WebDriverWait(driver, 60)
    url = "https://hcservices.ecourts.gov.in/ecourtindiaHC/cases/case_no.php?state_cd=16&dist_cd=1&court_code=1&stateNm=Calcutta"

    try:
        print("🧭 Navigating to Google.com first...")
        driver.get(url="https://www.google.com")
        
        print("Pausing briefly...")
        time.sleep(random.uniform(2, 4)) 

        print(f"🧭 Now redirecting to Calcutta High Court portal...")
        driver.get(url=url)

        print("📝 Filling case details...")
        case_type_element = wait.until(EC.presence_of_element_located((By.ID, "case_type")))
        Select(case_type_element).select_by_visible_text(case_type_text)
        driver.find_element(By.ID, "search_case_no").send_keys(case_num)
        driver.find_element(By.ID, "rgyear").send_keys(case_yr)

        print("--- Starting First CAPTCHA Challenge ---")
        while True:
            print("🖼️ Please solve the FIRST CAPTCHA manually in the browser.")
            captcha_text = input("Enter the CAPTCHA shown (or type 'exit' to quit): ").strip()

            if captcha_text.lower() == "exit":
                print("👋 Exiting by user request.")
                return {"error": "User exited"}

            print(f"Typing CAPTCHA '{captcha_text}'...")
            captcha_input_box = driver.find_element(By.ID, "captcha")
            captcha_input_box.clear()
            captcha_input_box.send_keys(captcha_text)
            
            driver.find_element(By.CSS_SELECTOR, "input[name='submit1'][value='Go']").click()
            print("✅ Form Submitted. Verifying success...")

            time.sleep(3)

            if driver.find_elements(By.CSS_SELECTOR, "h2.h2class"):
                print("✅ Success! 'Total case numbers' found. Proceeding...")
                break
            else:
                if "Record Not Found" in driver.page_source:
                    print("⚠️ 'No records found' was displayed. Retrying CAPTCHA as requested.\n")
                else:
                    print("❌ CAPTCHA failed or page did not load correctly. Please try again.\n")
                continue

        print("Parsing the results page summary...")
        soup = BeautifulSoup(driver.page_source, 'html.parser')

        total_cases_summary = "N/A"
        summary_element = soup.find("h2", class_="h2class")
        if summary_element:
            total_cases_summary = summary_element.get_text(strip=True)
            print(f"📄 {total_cases_summary}")
        else:
            print("❌ Could not find the total cases summary, even after CAPTCHA success.")
            return {"error": "Logic error: CAPTCHA loop exited but summary not found."}


        print("🔎 Looking for the 'View' link...")
        try:
            view_link = driver.find_element(By.XPATH, "(//a[text()='View'])[1]")
            print("✅ 'View' link found. Clicking to see details...")
            view_link.click()
            
        except NoSuchElementException:
            print("❌ 'View' link was not found.")
            return {"Total Cases Summary": total_cases_summary, "error": "Could not find View link."}

        # --- MODIFIED SECTION: MANUAL DIRECT FIND LOOP ---
        print("⏳ Waiting for final case details page to load...")
        found_details = False
        timeout = 30  # seconds
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                # Directly find the element without an explicit wait
                driver.find_element(By.XPATH, "//b[contains(text(), 'CNR Number')]")
                print("✅ Case details page loaded. Scraping details...")
                found_details = True
                break
            except NoSuchElementException:
                # If not found, wait a moment and try again
                time.sleep(1)
        
        if not found_details:
            print(f"❌ Timed out after {timeout} seconds waiting for details page.")
            return {"error": "Details page did not load after clicking View."}
        # --- END OF MODIFIED SECTION ---
        
        details_soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        case_details_data = {}
        
        try:
            top_details = {}
            cnr_header = details_soup.find('b', string=lambda t: t and 'CNR Number' in t)
            if cnr_header:
                details_table = cnr_header.find_parent('table')
                if details_table:
                    rows = details_table.find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) < 2: continue
                        if len(cells) >= 4:
                            key1 = cells[0].get_text(strip=True).replace(':', '')
                            val1 = cells[1].get_text(strip=True).replace(':', '').strip()
                            key2 = cells[2].get_text(strip=True).replace(':', '')
                            val2 = cells[3].get_text(strip=True).replace(':', '').strip()
                            if key1: top_details[key1] = val1 or 'N/A'
                            if key2: top_details[key2] = val2 or 'N/A'
                        else:
                            key = cells[0].get_text(strip=True).replace(':', '')
                            val = cells[1].get_text(strip=True).replace(':', '').strip()
                            if key: top_details[key] = val or 'N/A'
            case_details_data["Case Details"] = top_details if top_details else "Main details not found."
        except Exception as e:
            case_details_data["Case Details"] = f"Could not parse main details: {e}"

        try:
            status_details = {}
            status_header = details_soup.find(lambda tag: tag.name == 'td' and 'Case Status' in tag.get_text() and 'CaseStatus_title' in tag.get('class', []))
            if status_header:
                status_table = status_header.find_parent('table')
                if status_table:
                    rows = status_table.find_all('tr')[1:]
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) == 2:
                            key = cells[0].get_text(strip=True).replace(':', '')
                            val = cells[1].get_text(strip=True).replace(':', '').strip()
                            if key: status_details[key] = val or 'N/A'
            case_details_data["Case Status Details"] = status_details if status_details else "Case status section not found."
        except Exception as e:
            case_details_data["Case Status Details"] = f"Could not parse status details: {e}"

        try:
            hearing_history = []
            history_header = details_soup.find('b', string='History of Hearing')
            if history_header:
                history_table = history_header.find_next('table')
                if history_table:
                    rows = history_table.find_all('tr')[1:]
                    for row in rows:
                        cols = [cell.get_text(strip=True) for cell in row.find_all('td')]
                        if len(cols) >= 5:
                            hearing_data = {
                                "Sr.No.": cols[0] or "N/A", "Date of Hearing": cols[1] or "N/A",
                                "Judge": cols[2] or "N/A", "Purpose": cols[3] or "N/A", "Orders": cols[4] or "N/A"
                            }
                            hearing_history.append(hearing_data)
            case_details_data["Hearing History"] = hearing_history if hearing_history else "Hearing history section not found."
        except Exception as e:
            case_details_data["Hearing History"] = f"Could not parse hearing history: {e}"

        result = {
            "Total Cases Summary": total_cases_summary,
            "Full Case Details": case_details_data
        }
        return result

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None
    finally:
        if driver:
            print("Closing WebDriver...")
            driver.quit()
        print("Script finished.")


if __name__ == "__main__":
    my_chrome_version = get_chrome_version()

    if not my_chrome_version:
        print("Exiting because Chrome version could not be automatically detected.")
    else:
        case_type = "WPO - WRIT PETITION(95)"
        case_num = "1"
        case_year = "2024"

        scraped_info = scrape_calcutta_high_court(case_type, case_num, case_year, chrome_version=my_chrome_version)

        if scraped_info:
            print("\n--- Scraper Final Result ---")
            print(json.dumps(scraped_info, indent=2, ensure_ascii=False))
            print("----------------------------\n")