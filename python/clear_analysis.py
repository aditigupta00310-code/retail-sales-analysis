import pandas as pd
from sqlalchemy import create_engine

import matplotlib.pyplot as plt
import seaborn as sns


engine = create_engine('postgresql://postgres:000@localhost:5432/retail.db')

df = pd.read_sql('SELECT * FROM sales_raw', engine)


print(df.shape)      
print(df.head())    

# Check missing values in each column
print(df.isnull().sum())

# Check data type of each column
print(df.dtypes)

import pandas as pd
from sqlalchemy import create_engine

# Connect to PostgreSQL database
engine = create_engine('postgresql://postgres:000@localhost:5432/retail.db')

# Pull data from sales_raw table
df = pd.read_sql('SELECT * FROM sales_raw', engine)

# Check number of rows and columns
print(df.shape)

# Show first 5 rows
print(df.head())

# Check missing values in each column
print(df.isnull().sum())

# Check data type of each column
print(df.dtypes)

# Convert columns to correct data types
df['price_per_unit'] = pd.to_numeric(df['price_per_unit'], errors='coerce')
df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
df['total_spent'] = pd.to_numeric(df['total_spent'], errors='coerce')
df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')

# Check again after conversion
print(df.dtypes)
print(df.isnull().sum())

# Fill missing discount_applied with False (assuming missing means no discount)
df['discount_applied'] = df['discount_applied'].fillna(False)

# Fill missing Total_Spent where Price and Quantity are available
mask1 = df['total_spent'].isnull() & df['price_per_unit'].notnull() & df['quantity'].notnull()
df.loc[mask1, 'total_spent'] = df.loc[mask1, 'price_per_unit'] * df.loc[mask1, 'quantity']

print(f"Fixed {mask1.sum()} missing Total_Spent values")

# Fill missing Quantity where Price and Total_Spent are available
mask2 = df['quantity'].isnull() & df['price_per_unit'].notnull() & df['total_spent'].notnull()
df.loc[mask2, 'quantity'] = df.loc[mask2, 'total_spent'] / df.loc[mask2, 'price_per_unit']

print(f"Fixed {mask2.sum()} missing Quantity values")

# Fill missing Price_Per_Unit where Quantity and Total_Spent are available
mask3 = df['price_per_unit'].isnull() & df['quantity'].notnull() & df['total_spent'].notnull()
df.loc[mask3, 'price_per_unit'] = df.loc[mask3, 'total_spent'] / df.loc[mask3, 'quantity']

print(f"Fixed {mask3.sum()} missing Price values")

#verify fixing
print(df.isnull().sum())

# Fill remaining missing quantity and total_spent with median values
df['quantity'] = df['quantity'].fillna(df['quantity'].median())
df['total_spent'] = df['total_spent'].fillna(df['total_spent'].median())

print(df.isnull().sum())

# Create a lookup table: for each category+price combination, find the most common item
item_lookup = df.dropna(subset=['item', 'category', 'price_per_unit']).groupby(
    ['category', 'price_per_unit'])['item'].agg(lambda x: x.mode()[0]).to_dict()

print(f"Lookup table created with {len(item_lookup)} category-price combinations")

# Function to fill missing item using the lookup table
def fill_item(row):
    if pd.isnull(row['item']):
        key = (row['category'], row['price_per_unit'])
        return item_lookup.get(key, row['item'])  # agar match mila to fill karo, warna as-is chodo
    return row['item']

df['item'] = df.apply(fill_item, axis=1)

# Check how many are still missing
print(f"Still missing items: {df['item'].isnull().sum()}")

print(df.isnull().sum())

import os
os.makedirs('raw_data', exist_ok=True)

# Save cleaned data to a new CSV file
df.to_csv('raw_data/cleaned_sales_data.csv', index=False)
print("Cleaned data saved successfully!")

# Also push cleaned data back to SQL as a new table
df.to_sql('cleaned_sales', engine, if_exists='replace', index=False)
print("Cleaned data pushed to SQL database as 'cleaned_sales' table!")


# Category-wise revenue bar chart
category_revenue = df.groupby('category')['total_spent'].sum().sort_values(ascending=False)

plt.figure(figsize=(10,6))
sns.barplot(x=category_revenue.values, y=category_revenue.index, palette='viridis')
plt.title('Total Revenue by Category')
plt.xlabel('Total Revenue')
plt.ylabel('Category')
plt.tight_layout()
plt.savefig('excel/category_revenue.png')
plt.show()

# Monthly sales trend
df['month'] = df['transaction_date'].dt.to_period('M')
monthly_sales = df.groupby('month')['total_spent'].sum()

plt.figure(figsize=(12,6))
monthly_sales.plot(kind='line', marker='o', color='teal')
plt.title('Monthly Sales Trend')
plt.xlabel('Month')
plt.ylabel('Total Revenue')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('excel/monthly_sales_trend.png')
plt.show()

# Payment method distribution pie chart
payment_dist = df['payment_method'].value_counts()

plt.figure(figsize=(8,8))
plt.pie(payment_dist.values, labels=payment_dist.index, autopct='%1.1f%%', colors=sns.color_palette('pastel'))
plt.title('Payment Method Distribution')
plt.tight_layout()
plt.savefig('excel/payment_method_distribution.png')
plt.show()