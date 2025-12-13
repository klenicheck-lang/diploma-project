import requests
import json
from datetime import timedelta, datetime
import configparser
import os

from pgdb import PGDatabase

dirname = os.path.dirname(__file__)

config = configparser.ConfigParser()
config.read(os.path.join(dirname, "config.ini"))

DATABASE_CREDS = config['Database']
api_url = config['Url']['API_URL']
today = datetime.today().date()
yesterday = today - timedelta(days=1)
params = {'date': yesterday}
response = requests.get(api_url, params=params)

if response.status_code == 200:
    data = response.json()
else:
    print(f'Ошибка: {response.status_code}')

new_data = []

for dat in data:
  if dat['quantity'] > 0:
    client_id = dat['client_id']
    gender = dat['gender']
    purchase_date = dat['purchase_datetime']

    all_seconds = dat['purchase_time_as_seconds_from_midnight']
    time_elapsed = timedelta(seconds=all_seconds)
    total_seconds = time_elapsed.total_seconds()
    h = int(total_seconds // 3600)
    m = int((total_seconds % 3600) // 60)
    s = int(total_seconds % 60)
    purchase_time = f"{h:02}:{m:02}:{s:02}"

    product_id = dat['product_id']
    quantity = dat['quantity']
    price_per_item = dat['price_per_item']
    discount_per_item = dat['discount_per_item']
    total_price = dat['total_price']

    new_data.append({'client_id': client_id,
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

for row in new_data:
    query = f"insert into market_sales values ('{row['client_id']}', '{row['gender']}', '{row['purchase_date']}', '{row['purchase_time']}', {row['product_id']}, {row['quantity']}, {row['price_per_item']}, {row['discount_per_item']}, {row['total_price']})"
    database.post(query)