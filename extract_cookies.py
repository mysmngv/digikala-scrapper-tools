import argparse
import json
from time import sleep

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

# Parse command-line argument
parser = argparse.ArgumentParser()
parser.add_argument("-l", "--login_data", help="Path to input JSON file", required=True)
args = parser.parse_args()

# Load login data from JSON file
with open(args.login_data, "r") as f:
    data = json.load(f)

username = data["username"]
print(f"{10 * '-'}\n{username=}")
urls = [
    "https://www.digikala.com/profile/",
    "https://api.digikala.com",
]

# Set up Chrome profile directory
profile_dir = f"browser_data_{username}"



# set driver path
chromedriver_path = '/usr/bin/chromedriver'
service = Service(chromedriver_path)


# Configure Chrome options
chrome_options = Options()
chrome_options.add_argument(f"--user-data-dir={profile_dir}")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option("useAutomationExtension", False)

# Launch Chrome
driver = webdriver.Chrome(options=chrome_options, service=service)

# Hide Selenium detection (navigator.webdriver)
driver.execute_cdp_cmd(
    "Page.addScriptToEvaluateOnNewDocument",
    {
        "source": """
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        })
        """
    }
)

# Visit each URL and collect cookies
all_cookies = {}

for url in urls:
    print(f"Opening: {url}")
    driver.get(url)
    input("Press Enter to capture cookies from this page...")
    # sleep(8)

    # Merge current cookies into all_cookies (name: value)
    current_cookies = {
        cookie['name']: cookie['value']
        for cookie in driver.get_cookies()
    }
    all_cookies.update(current_cookies)

# Get user agent
user_agent = driver.execute_script("return navigator.userAgent;")

# Close browser
driver.quit()

# Final result dict
result = {
    "cookies": all_cookies,
    "user_agent": user_agent
}

# Save to JSON file
filename = f"{username[-7:]}_cookies.json"
with open(filename, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"Cookies and user agent saved to: {filename}")
