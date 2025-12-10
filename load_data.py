import requests
import json
from datetime import timedelta, datetime
import configparser

from pgdb import PGDatabase

config = configparser.ConfigParser()
config.read('config.ini')

DATABASE_CREDS = config['Database']
api_url = config['Url']['API_URL']

start_date = datetime(2022, 1, 1)
today = datetime.today()
yesterday = today - timedelta(days=1)

data_all = []

current_date = start_date

while current_date < yesterday:
    date_str = current_date.strftime('%Y-%m-%d')
    params = {'date': date_str}

    response = requests.get(api_url, params=params)

    if response.status_code == 200:
        data_all.append(response.json())
        print(f'Данные за {date_str} успешно загружены.')
    else:
        print(f'Ошибка при получении данных за {date_str}: {response.status_code}')

    current_date += timedelta(days=1)

all_new_data = []

for dat in data_all:
  for d in dat:
    if d['quantity'] > 0:
        client_id = d['client_id']
        gender = d['gender']
        purchase_date = d['purchase_datetime']

        all_seconds = d['purchase_time_as_seconds_from_midnight']
        time_elapsed = timedelta(seconds=all_seconds)
        total_seconds = time_elapsed.total_seconds()
        h = int(total_seconds // 3600)
        m = int((total_seconds % 3600) // 60)
        s = int(total_seconds % 60)
        purchase_time = f"{h:02}:{m:02}:{s:02}"

        product_id = d['product_id']
        quantity = d['quantity']
        price_per_item = d['price_per_item']
        discount_per_item = d['discount_per_item']
        total_price = int(d['total_price'])

        all_new_data.append({'client_id': client_id,
                    'gender': gender,
                    'purchase_date': purchase_date,
                    'purchase_time': purchase_time,
                    'product_id': product_id,
                    'quantity': quantity,
                    'price_per_item': price_per_item,
                    'discount_per_item': discount_per_item,
                    'total_price': total_price})

database = PGDatabase(
    host=DATABASE_CREDS['HOST'],
    database=DATABASE_CREDS['DATABASE'],
    user=DATABASE_CREDS['USER'],
    password=DATABASE_CREDS['PASSWORD']
)

for row in all_new_data:
    query = f"insert into market_sales values ('{row['client_id']}', '{row['gender']}', '{row['purchase_date']}', '{row['purchase_time']}', {row['product_id']}, {row['quantity']}, {row['price_per_item']}, {row['discount_per_item']}, {row['total_price']})"
    database.post(query)