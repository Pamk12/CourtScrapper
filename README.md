# Calcutta High Court Case Scraper

A Python script that automates case lookup and detail extraction from the **Calcutta High Court eCourts portal** using `undetected-chromedriver`, `Selenium`, and `BeautifulSoup`. It handles manual CAPTCHA verification in the terminal and outputs structured case details as formatted JSON.

---

## Features

- **Automatic Chrome Version Detection (Windows):** Reads the installed Google Chrome major version directly from the Windows Registry (`HKCU\Software\Google\Chrome\BLBeacon`) to configure `undetected-chromedriver` automatically.
- **Automated Form Filling:** Selects the case type (`case_type`) and populates the case number (`search_case_no`) and registration year (`rgyear`).
- **Interactive CAPTCHA Loop:** Prompts the user in the terminal to solve the portal's CAPTCHA, supports retrying on failed attempts or `Record Not Found`, and accepts `exit` to quit cleanly.
- **Structured Parsing with BeautifulSoup:** Automatically opens the first matching `View` link and extracts:
  - **Total Cases Summary** (`h2.h2class`)
  - **Case Details** (top table anchored at `CNR Number`, supporting both 2-column and 4-column rows)
  - **Case Status Details** (from the `Case Status` table)
  - **Hearing History** (`Sr.No.`, `Date of Hearing`, `Judge`, `Purpose`, `Orders`)
- **Clean JSON Output:** Prints the final extracted data with `json.dumps(..., indent=2, ensure_ascii=False)`.

---

## Requirements

- **OS:** Windows (required by `winreg` for automatic Chrome version detection)
- **Browser:** Google Chrome installed locally
- **Python:** Python 3.8+
- **Python Packages:**
  - `undetected-chromedriver`
  - `selenium`
  - `beautifulsoup4`

---

## Installation

```bash
pip install undetected-chromedriver selenium beautifulsoup4
```

---

## Configuration

Update the default case inputs in the `if __name__ == "__main__":` block of your script (for example, `scraper.py`):

```python
case_type = "WPO - WRIT PETITION(95)"
case_num = "1"
case_year = "2024"
```

---

## Usage

1. Run the script from your terminal:
   ```bash
   python scraper.py
   ```
2. A Chrome browser window will launch, briefly visit Google, and redirect to the Calcutta High Court case-number search page.
3. The script fills in the configured case type, number, and year.
4. When prompted in the terminal, inspect the CAPTCHA in the browser window and enter it:
   ```text
   Enter the CAPTCHA shown (or type 'exit' to quit):
   ```
5. Once verified, the script clicks the first **View** link, waits up to 30 seconds for the case details table to load, scrapes the page, closes the browser, and prints the JSON result.

---

## Sample Output Structure

```json
{
  "Total Cases Summary": "Total number of cases : ...",
  "Full Case Details": {
    "Case Details": {
      "CNR Number": "...",
      "...": "..."
    },
    "Case Status Details": {
      "...": "..."
    },
    "Hearing History": [
      {
        "Sr.No.": "...",
        "Date of Hearing": "...",
        "Judge": "...",
        "Purpose": "...",
        "Orders": "..."
      }
    ]
  }
}
```

---

## How It Works

1. **`get_chrome_version()`** queries the Windows Registry to determine the local Chrome major version.
2. **`scrape_calcutta_high_court(case_type_text, case_num, case_yr, chrome_version)`**:
   - Launches `undetected_chromedriver` with a `1920x1080` window and a 5-second implicit wait.
   - Navigates to `https://www.google.com`, waits 2–4 seconds, and redirects to the [Calcutta High Court eCourts portal](https://hcservices.ecourts.gov.in/ecourtindiaHC/cases/case_no.php?state_cd=16&dist_cd=1&court_code=1&stateNm=Calcutta).
   - Submits the form inside a retry loop until `h2.h2class` appears.
   - Clicks the first `View` link, polls every second (up to 30 seconds) for `CNR Number`, parses the three sections with BeautifulSoup, and ensures `driver.quit()` runs in the `finally` block.

---

## Limitations & Notes

- **Windows Only:** Because `get_chrome_version()` relies on `winreg`, running on macOS or Linux requires replacing or bypassing that function.
- **First Result Only:** The script clicks `(//a[text()='View'])[1]`, so it retrieves details for the first matching record.
- **Manual CAPTCHA Required:** The script does not bypass CAPTCHAs automatically; human input is required in the terminal.
- **Selector Dependency:** Extraction relies on the portal's current HTML structure (`h2.h2class`, `CaseStatus_title`, `CNR Number`, `History of Hearing`). If the website layout changes, selectors may need updating.

---

## Disclaimer

This project is intended for educational purposes and lawful personal case-status lookups only. Ensure your usage complies with the eCourts portal's terms of service and applicable local regulations.
