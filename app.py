import streamlit as st
import pandas as pd
import numpy as np

st.sidebar.title("Upload Dataset")

# ---------------- Upload CSV ----------------
uploaded_file = st.sidebar.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file:
    # Read CSV
    df = pd.read_csv(uploaded_file)
    st.success("Dataset uploaded successfully!")
    
    # Show first 5 rows
    st.subheader("Preview of Dataset")
    st.dataframe(df.head())

    # ---------------- Data Cleaning ----------------
    # Drop completely empty columns
    df.dropna(axis=1, how='all', inplace=True)

    # Drop completely empty rows
    df.dropna(axis=0, how='all', inplace=True)

    # Fill missing numeric values with 0
    for col in df.select_dtypes(include=['float', 'int']).columns:
        df[col].fillna(0, inplace=True)

    # Fill missing object/string columns with "Unknown"
    for col in df.select_dtypes(include=['object']).columns:
        df[col].fillna("Unknown", inplace=True)

    # Convert date columns
    for col in df.columns:
        if 'date' in col.lower():
            df[col] = pd.to_datetime(df[col], errors='coerce')

    # Optionally, remove duplicates
    df.drop_duplicates(inplace=True)

    st.subheader("Cleaned Dataset Preview")
    st.dataframe(df.head())

else:
    st.warning("Please upload a CSV file to start analysis.")

# --- Generate Synthetic Data ---
np.random.seed(42)

# Customers (200+ rows)
num_customers = 200
customers = pd.DataFrame({
    "CustomerID": range(1, num_customers+1),
    "Region": np.random.choice(["North", "South", "East", "West"], num_customers),
    "Gender": np.random.choice(["Male", "Female"], num_customers),
    "Age": np.random.randint(18, 70, num_customers),
    "LoyaltyPoints": np.random.randint(0, 500, num_customers)
})

# Products (50 rows)
num_products = 50
products = pd.DataFrame({
    "ProductID": range(1, num_products+1),
    "Category": np.random.choice(["Electronics", "Clothing", "Food", "Furniture"], num_products),
    "Price": np.random.uniform(10, 500, num_products)
})

# Employees (50 rows)
num_employees = 50
employees = pd.DataFrame({
    "EmployeeID": range(1, num_employees+1),
    "Department": np.random.choice(["Sales", "HR", "Finance", "Operations"], num_employees),
    "Salary": np.random.randint(3000, 8000, num_employees),
    "PerformanceScore": np.random.randint(1,101, num_employees)
})

# Orders (300+ rows)
num_orders = 300
orders = pd.DataFrame({
    "OrderID": range(1, num_orders+1),
    "CustomerID": np.random.choice(customers["CustomerID"], num_orders),
    "ProductID": np.random.choice(products["ProductID"], num_orders),
    "Quantity": np.random.randint(1,10, num_orders),
    "Discount": np.random.uniform(0,0.3, num_orders),
    "OrderDate": pd.to_datetime("2025-01-01") + pd .to_timedelta(np.random.randint(0,365,num_orders), unit='d'),
    "SalesRepID": np.random.choice(employees["EmployeeID"], num_orders)
})

orders = orders.merge(products, on="ProductID")
orders["Revenue"] = orders["Quantity"] * orders["Price"] * (1 - orders["Discount"])
orders["Profit"] = orders["Revenue"] * np.random.uniform(0.1, 0.5, num_orders)

# --- Sidebar: Dashboard Sections ---
section = st.sidebar.selectbox("Choose Dashboard Section", [
    "Sales & Revenue",
    "Customer Analytics",
    "Finance & Profitability",
    "Human Resources",
    "Operations & Supply Chain",
    "Marketing Analytics"
])

# --- KPI Function ---
def display_metric(title, value, fmt="${:,.2f}"):
    st.metric(title, fmt.format(value) if isinstance(value, (int,float)) else value)

# --- Dashboard Sections ---
if section == "Sales & Revenue":
    st.header("Sales & Revenue Analysis")
    display_metric("Total Revenue", orders["Revenue"].sum())
    top_products = orders.groupby("ProductID")["Revenue"].sum().sort_values(ascending=False).head(10)
    st.subheader("Top 10 Products by Revenue")
    st.bar_chart(top_products)
    monthly_revenue = orders.groupby(orders["OrderDate"].dt.to_period("M"))["Revenue"].sum()
    st.subheader("Revenue Trend by Month")
    st.line_chart(monthly_revenue)

if section == "Customer Analytics":
    st.header("Customer Analytics")
    top_customers = orders.groupby("CustomerID")["Revenue"].sum().sort_values(ascending=False).head(10)
    st.subheader("Top 10 Customers by Revenue")
    st.bar_chart(top_customers)
    avg_clv = orders.groupby("CustomerID")["Revenue"].sum().mean()
    display_metric("Average Customer Lifetime Value (CLV)", avg_clv)

if section == "Finance & Profitability":
    st.header("Finance & Profitability")
    total_profit = orders["Profit"].sum()
    display_metric("Total Profit", total_profit)
    profit_by_product = orders.groupby("ProductID")["Profit"].sum().sort_values(ascending=False).head(10)
    st.subheader("Top Products by Profit")
    st.bar_chart(profit_by_product)

if section == "Human Resources":
    st.header("Human Resources Analytics")
    avg_salary = employees["Salary"].mean()
    display_metric("Average Employee Salary", avg_salary)
    dept_counts = employees["Department"].value_counts()
    st.subheader("Employees per Department")
    st.bar_chart(dept_counts)

if section == "Operations & Supply Chain":
    st.header("Operations & Supply Chain Analytics")
    avg_order_qty = orders["Quantity"].mean()
    display_metric("Average Quantity per Order", avg_order_qty)
    orders_per_region = orders.merge(customers,on="CustomerID").groupby("Region")["OrderID"].count()
    st.subheader("Orders per Region")
    st.bar_chart(orders_per_region)

if section == "Marketing Analytics":
    st.header("Marketing Analytics")
    campaigns = pd.DataFrame({
        "CampaignID": range(1,21),
        "Channel": np.random.choice(["Email","Social","SEO","PPC"], 20),
        "LeadsGenerated": np.random.randint(50,500,20),
        "Cost": np.random.randint(1000,10000,20),
        "RevenueGenerated": np.random.randint(2000,20000,20)
    })
    campaigns["ROI"] = (campaigns["RevenueGenerated"] - campaigns["Cost"]) / campaigns["Cost"]
    display_metric("Total Leads Generated", campaigns["LeadsGenerated"].sum())
    top_campaigns = campaigns.sort_values("ROI",ascending=False).head(5)
    st.subheader("Top 5 Campaigns by ROI")
    st.bar_chart(top_campaigns.set_index("CampaignID")["ROI"])
