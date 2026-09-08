import pandas as pd
import numpy as np

# === Step 1: Load Excel ===
file_path = r"C:\Users\Hen\Documents\Projects\PowerBI\AdventureWorks Sales\test\AdventureWorks Sales.xlsx"  # Adjust path as needed
xls = pd.ExcelFile(file_path)

# Load all sheets into a dictionary
sheets = {sheet_name: pd.read_excel(xls, sheet_name=sheet_name) for sheet_name in xls.sheet_names}

# Extract the relevant sheets
sales_data = sheets['Sales_data']
date_data = sheets['Date_data']

# === Step 2: Merge date and extract year ===
merged = sales_data.merge(date_data[['DateKey', 'Date']], left_on='OrderDateKey', right_on='DateKey', how='left')
merged['Year'] = pd.to_datetime(merged['Date']).dt.year

# === Step 3: Simulate data for 2021–2025 ===
years_to_add = [2021, 2022, 2023, 2024, 2025]
rows_per_year = int(merged['Year'].value_counts().mean())
rows_to_generate = rows_per_year * len(years_to_add)

# Sample and modify
simulated = merged.sample(rows_to_generate, replace=True).copy()
simulated['Date'] = pd.to_datetime(np.random.choice(
    pd.date_range('2021-01-01', '2025-12-31', freq='D'),
    size=rows_to_generate
))
simulated['OrderDateKey'] = simulated['Date'].dt.strftime('%Y%m%d').astype(int)
simulated.drop(columns=['DateKey', 'Year'], inplace=True, errors='ignore')

# === Step 4: Combine with original and update sheet ===
final_sales = pd.concat([sales_data, simulated[sales_data.columns]], ignore_index=True)
sheets['Sales_data'] = final_sales

# === Step 5: Export to new Excel file ===
output_file = r"C:\Users\Hen\Documents\Projects\PowerBI\AdventureWorks Sales\test\AdventureWorks Sales Extended.xlsx"
with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer:
    for sheet_name, df in sheets.items():
        df.to_excel(writer, sheet_name=sheet_name[:31], index=False)  # Excel max sheet name = 31 chars

print(f"✅ Done! File saved as: {output_file}")
