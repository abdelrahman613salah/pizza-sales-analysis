import pandas as pd
import os

files = ['order_details.csv', 'orders.csv', 'pizza_types.csv', 'pizzas.csv']

for file in files:
    print(f"\n--- {file} ---")
    df = pd.read_csv(file, encoding='unicode_escape')
    print(df.head())
    print("\nInfo:")
    print(df.info())
    print("\nMissing Values:")
    print(df.isnull().sum())
