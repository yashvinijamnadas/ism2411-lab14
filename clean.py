# Lab 14 - Clean a Messy Sales CSV
# Name: Yashvini Jamnadas
# ISM2411 - Fall 2026
#
# Self-Assessment
# 1. Filling feels the most ambiguous. Filling missing quantity_sold with the
#    mean keeps the rows, but the mean is pulled way up by the 9999 placeholder
#    entries, so the filled values are guesses that may be off. On real data I'd
#    want to know why the values are missing (system error vs. never recorded)
#    and whether the median or the product's usual order size is a better fit.
#
# 2. I went back through my comments so each one says why I made the choice,
#    not just what the code does, for example why order_id rows get dropped
#    but missing regions get labeled "Unknown" instead.
#
# 3. The quantity_sold column was the biggest surprise. Its mean was about 11
#    but the median was only 3, and the max was 9999, which turned out to be a
#    placeholder someone typed, not a real order. One bad value was enough to
#    throw off the averages for the whole column.

import pandas as pd

# Exercise 1: Inspect
print("--- Exercise 1: Inspect ---")
df = pd.read_csv("data/messy_sales.csv")
df.info()
print(df.isnull().sum())
# Data quality issues I found:
# - Customer ID is missing in 362 of 4,800 rows (about 7.5%), the most of any column.
# - Region is missing in 111 rows (2.3%) and Quantity Sold in 94 rows (2.0%).
# - Order ID (31 rows) and Order Date (25 rows) are missing, and those identify the order.
# - Unit Price is text, not a number, because it has "$" and "," in it ("$1,010.99").
# - Quantity Sold is float64 but should be a whole number (int).
# - Order Date is text in mixed formats ("2025-01-01", "03/03/2025", "March 20 2025")
#   with junk values like "TBD", "unknown", and "00/00/0000".
# - There are 48 fully duplicated rows.


# Exercise 2: Standardize column names
print("\n--- Exercise 2: Standardize column names ---")
df.columns = df.columns.str.lower().str.replace(" ", "_")
print(df.columns.tolist())


# Exercise 3: Handle missing values
print("\n--- Exercise 3: Handle missing values ---")
print("Shape before:", df.shape)

# Drop rows with no order_id or order_date. Without an ID we can't tell which
# order a row is, and without a date we can't place it in time, so these rows
# can't be trusted or analyzed. They are only about 1% of the data.
df = df.dropna(subset=["order_id", "order_date"])

# quantity_sold is only about 2% missing, so filling it keeps those orders in
# the data. I used the mean because the lab asks for it, rounded to a whole
# number since you can't sell part of a unit. (The mean is inflated by the 9999
# placeholders, so the median would be a safer choice on real data.)
df["quantity_sold"] = df["quantity_sold"].fillna(round(df["quantity_sold"].mean()))

# region and customer_id are text, so they can't be averaged. Dropping 400+
# rows would throw away real sales, so I label them "Unknown" instead. That way
# the sale still counts and anyone reading the data can see the gap.
df["region"] = df["region"].fillna("Unknown")
df["customer_id"] = df["customer_id"].fillna("Unknown")

print("Shape after:", df.shape)
print(df.isnull().sum())


# Exercise 4: Fix types
print("\n--- Exercise 4: Fix types ---")
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
print("Dates that became NaT:", df["order_date"].isna().sum())
# These include junk like "TBD" plus real dates typed another way, like
# "03/03/2025". I keep the rows because the sale itself is still real.

df["unit_price"] = (
    df["unit_price"].str.replace("$", "", regex=False)
                    .str.replace(",", "", regex=False)
                    .astype(float)
)
df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print(df.dtypes)


# Exercise 5: Check duplicates
print("\n--- Exercise 5: Check duplicates ---")
print("Duplicate rows:", df.duplicated().sum())
# A duplicated row is the same order entered twice, which would double count
# its revenue, so I remove the extra copies.
df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)


# Exercise 6: Describe
print("\n--- Exercise 6: Describe ---")
print(df.describe())
# Suspicious statistics:
# - quantity_sold has a max of 9999, while the median is only 3. Nobody orders
#   9,999 units in a store like this. It's a placeholder someone typed when the
#   real number wasn't known, so it's an error.
# - unit_price and revenue have negative minimums. These are returns: money
#   that went back to customers. They're real, so I keep them.
# - The mean revenue is much higher than the median. A few expensive items
#   (furniture, electronics over $1,000) pull the mean up, which is normal for
#   sales data, so I leave those rows alone.
# - quantity_sold has some 0s, which could be cancelled orders. I keep them for
#   now but would ask the sales team before using them.

# Drop the 9999 rows because they aren't real orders and would make revenue
# totals and averages wrong.
print("Rows with quantity_sold of 9999:", (df["quantity_sold"] == 9999).sum())
df = df[df["quantity_sold"] != 9999]
print("Shape after dropping 9999 placeholders:", df.shape)


# Exercise 7: Save
print("\n--- Exercise 7: Save ---")
df.to_csv("data/clean_sales.csv", index=False)

check = pd.read_csv("data/clean_sales.csv")
check.info()
# order_date comes back as text because a CSV file has no date type.

check = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
check.info()
# With parse_dates it comes back as datetime64. I'll load it this way in Lab 15.
