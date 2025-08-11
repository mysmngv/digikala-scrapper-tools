from huawei_lte_api.Connection import Connection
from huawei_lte_api.Client import Client
from huawei_lte_api.enums.client import ResponseEnum


def send_sms(message, phone, modem_settings_url, modem_password):
    try:
        with Connection(url=modem_settings_url, username='admin', password=modem_password) as connection:
            client = Client(connection)
            if client.sms.send_sms(phone, message) == ResponseEnum.OK.value:
                print('SMS was send successfully\n')
            else:
                print('Error, sms not send !\n')
    except Exception as e:
        print(f"Error, sms not send ! {e}\n")
