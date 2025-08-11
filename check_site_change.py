from datetime import datetime
from time import sleep
import argparse
import json
import random

# from sms_ir_service import SmsIr
from lte_modem import send_sms

from decouple import config
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# test
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options


chromedriver_path = '/usr/bin/chromedriver'
service = Service(chromedriver_path)

# Tagrger word in site
target_word = "اضافه"
wait_word = "اطلاع رسانی تخفیف و روبه اتمام بودن موجودی این کالاها"

def sms_by_modem():
    # send sms message
    send_sms(
        message=f'تغییری پیدا شد برای لینک',
        phone=config('phone'),
        modem_settings_url=config('modem_settings_url'),
        modem_password=config('modem_password')
    )


def save_browser_data(cookies, user_agent, filename: str = 'browser_data') -> None:
    with open(f'{filename}_cookies.json', 'w') as f:
        f.write(
            json.dumps(
                {
                    'cookies': cookies,
                    'user_agent': user_agent
                },
                ensure_ascii=False
            )
        )

        print(f"\nbrowser data saved in {filename}_cookies.json")


parser = argparse.ArgumentParser(description='Process inputs.')
parser.add_argument('-l', '--login_detail_file', type=str, default=None,
                    help='a json file name to login details, if none script just send notofication not buy.')
parser.add_argument('-u', '--url', type=str, default="https://www.digikala.com/profile/",
                    help='Profile URL')
parser.add_argument('-s', '--sleep_range', nargs=2, type=float, default=[5, 5.1],
                    help="two float values")
args = parser.parse_args()




profile_url = "https://www.digikala.com/profile/"
api_url = "https://api.digikala.com/"

all_cookies = []

# check login file
if args.login_detail_file:
    with open(args.login_detail_file) as f:
        login_details = json.load(f)
else:
    print("Script Need login details file to work")
    exit()


# setup driver
opts = webdriver.ChromeOptions()
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")
opts.add_argument("--disable-blink-features=AutomationControlled")
opts.add_experimental_option("excludeSwitches", ["enable-automation"])
opts.add_experimental_option("useAutomationExtension", False)
opts.add_argument(f'--user-data-dir=browser_data_{login_details["username"]}')

print("starting driver ...")
driver = webdriver.Chrome(
    options=opts,
    service=service
)
sleep(1)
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

# for profile url
print(f"go to url {args.url}")
driver.get(f"{args.url}")

_ = input(f'Enter to Start checking and alaram when {target_word=} available')

while True:
    for _ in range(15):
        if wait_word not in driver.page_source:
            print("wait")
            sleep(1)
        elif "درخواست‌های شما بیش از حد مجاز است!" in driver.page_source:
            print("error 429")
            sleep(5)
        else:
            # print("ok")
            break
    if target_word in driver.page_source:
        print(f"target word {target_word} found in page")
        driver.get_screenshot_as_file(f"pic_{datetime.now().strftime("%H-%M-%S")}.png")
        sms_by_modem()
        print("sleep 2 min and countinue checking ...")
        sleep(190)
        # _ = input("Enter to countinue")
    
    driver.refresh()
    sleep(random.uniform(*args.sleep_range))





# driver.quit()
