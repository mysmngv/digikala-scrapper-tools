import json
import random
from time import sleep
import argparse
from datetime import datetime

from persiantools.jdatetime import JalaliDateTime
import cloudscraper
from requests import session


class User:
    def __init__(self, cookies: dict, user_agent: str):
        self.cookies = cookies
        self.user_agent = user_agent
        self.session = self.get_session()
        self.is_logged_in = False
        self.number = None

    def get_session(self):
        session = cloudscraper.create_scraper()
        session.cookies.update(self.cookies)
        session.headers.update({'User-Agent': self.user_agent})
        return session
    def get_user(self):
        res = self.session.get("https://api.digikala.com/v1/user/init/")
        if res.ok:
            res = res.json()
            if res["status"] == 200:
                self.is_logged_in = res["data"]["is_logged_in"]
                if self.is_logged_in:
                    self.number = res["data"]["user"]["mobile"]

class Orders:
    def __init__(self, cookies: dict, user_agent: str):
        self.cookies = cookies
        self.user_agent = user_agent
        self.session = self.get_session()
        self.orders_api_url = "https://api.digikala.com/v1/profile/orders/?activeTab=in_progress"
        self.order_details_api_url = "https://api.digikala.com/v1/order/"
        self.current_page = 1
        self.total_pages = None
        self.total_items = None
        self.orders_id = []
        self.orders_info = []

    def get_session(self):
        session = cloudscraper.create_scraper()
        session.cookies.update(self.cookies)
        session.headers.update({'User-Agent': self.user_agent})
        return session

    @staticmethod
    def iso_to_jalali(iso_str: str) -> str:
        # Replace 'Z' with '+00:00' for UTC compatibility
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))

        # Convert Gregorian datetime to Jalali datetime
        jalali_dt = JalaliDateTime(dt)

        # Return formatted Jalali date
        return str(jalali_dt.day)


    def get_orders_overview(self):
        orders = self.session.get(
            self.orders_api_url,
        )
        if orders.ok:
            orders = orders.json()
            if orders['status'] == 200:
                self.current_page = orders['data']['pager']['current_page']
                self.total_pages = orders['data']['pager']['total_pages']
                self.total_items = orders['data']['pager']['total_items']
            else:
                print("error")
        else:
            print("error")

    def get_orders_url(self):
        for page_number in range(self.current_page, self.total_pages + 1):
            # print(f"page {page_number} of {self.total_pages}")
            page = self.session.get(
                f"{self.orders_api_url}&page={page_number}",
            )
            if page.ok:
                page = page.json()
                if page['status'] == 200:
                    self.orders_id.extend(
                        [item['id'] for item in page['data']['orders']]
                    )
                else:
                    print("error")
            else:
                print("error")
            # sleep(random.uniform(.7, 1.5))

    def get_orders_info(self):
        for order_id in self.orders_id:
            order = self.session.get(f"{self.order_details_api_url}{order_id}/?orderId={order_id}")
            if order.ok:
                order = order.json()
                if order['status'] == 200:
                    order_info = {
                        'shipments_id': order['data']['order']['shipments'][0]['id'],
                        'submit_type': order['data']['order']['shipments'][0]['submit_type']['name'],
                        'verification_code': order['data']['order']['shipments'][0]['digikala_express'][
                            'verification_code'],
                        'date': self.iso_to_jalali(order['data']['order']['shipments'][0]['start_date']),
                    }
                    # print(f"added {order_info=}")
                    self.orders_info.append(order_info)
                else:
                    print("error")
            else:
                print("error")
            # sleep(random.uniform(.7, 1.5))


def gen_text(orders: list, user: str):
    text = f"#{user} - count {len(orders)}\n"
    for order in orders:
        submit_type = None
        if "مرکز تحویل" in order['submit_type']:
            submit_type = "Ganjdar"
        elif "ارسال عادی" in order['submit_type']:
            submit_type = "Areza"
        elif "ارسال سریع" in order['submit_type']:
            submit_type = "ArezaJet"
        elif "ارسال به گنجه" in order['submit_type']:
            submit_type = "Ganje"
        else:
            submit_type = order['submit_type']

        text += f"#{order['date']} {submit_type} {order['shipments_id']} {order['verification_code']}\n"
    return text

if __name__ == "__main__":
    # Parse command-line argument
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--cookies_file", help="Path to input JSON file gave cookies and useragent",
                        required=True)
    args = parser.parse_args()

    # login data from file. this file have cookies and useragent
    login_data = json.load(open(args.cookies_file))

    cookies = login_data['cookies']
    user_agent = login_data['user_agent']

    user = User(cookies, user_agent)
    user.get_user()

    # print(f"get user {user.number} orders\n")

    orders = Orders(cookies, user_agent)
    orders.get_orders_overview()
    # print(f"{orders.total_items} items and {orders.total_pages} page")
    orders.get_orders_url()
    # print(orders.orders_id)
    # print("ok now try to get orders info")
    orders.get_orders_info()

    if orders.orders_info:
        print("\n")
        final_text = gen_text(orders=orders.orders_info, user=user.number)
        print(final_text)