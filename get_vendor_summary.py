import pandas as pd 
import numpy as np
from sqlalchemy import create_engine, text 
import os
import logging
from ingestion_db import ingest_db 

logging.basciCofig(
    filenmae = "logs/get_vendor_summary.log",
    level = logging.DUBUG,
    format = "%(asctime)s - %(levelname)s-%(message)s",
    filemode = "a"
    
)

def create_vendor_summary(engine):
    """ this function will merge the different tables to get overall summary and addimg new columns in the resultant data  """
    vendor_sales_summary = pd.read_sql_query(""" with freightSummary  AS(
    SELECT 
        VendorNumber,
        sum(Freight) As Freightcost 
    FROM vendor_invoice 
    GROUP BY VendorNumber 
),
PurchaseSummary AS (
    SELECT 
        p.VendorNumber,
        p.VendorName,
        p.Brand,
        p.Description,
        P.Purchaseprice,
        pp.Price AS ActualPrice, 
        pp.Volume,
        sum(p.Quantity) AS TotalPurchaseQuantity,
        sum(p.Dollars) as totalPurchaseDollars
    FROM purchases p
    JOIN purchase_prices pp 
        ON p.Brand = pp.Brand
    WHERE p.purchasePrice >0
    GROUP BY p.VendorNumber,p.VendorName, p.Brand, p.Description, p.PurchasePrice, pp.Price, pp.Volume 
),

SalesSummary AS (
    SELECT 
        VendorNo,
        Brand,
        sum(SalesPrice) as totalSalesPrice,
        sum(SalesDollars) as totalSalesDollars,
        sum(SalesQuantity) as TotalSalesQuantity, 
        sum(ExciseTax) as TotalExciseTax
    From sales 
    Group BY VendorNo, Brand 
)

SELECT 
    ps.VendorNumber,
    ps.VendorName,
    ps.Brand,
    ps.Description,
    ps.PurchasePrice,
    ps.ActualPrice,
    ps.Volume,
    ps.TotalPurchaseQuantity,
    ps.TotalPurchaseDollars,
    ss.TotalSalesQuantity,
    ss.TotalSalesDollars,
    ss.TotalSalesPrice,
    ss.TotalExciseTax,
    fs.FreightCost
FROM purchaseSummary ps
LEFT JOIN SalesSummary ss
    ON ps.VendorNumber = ss.VendorNo
    AND ps.Brand = ss.Brand 
Left JOIN freightSummary fs 
    ON ps.VendorNumber = fs. VendorNumber
ORDER BY ps.TotalPurchaseDollars DESC""",engine)
    return vendor_sales_summary

def clean_data(df):
    """ this function will clean the data """
    # changing data type to float
    df['volume']= df['volume'].astype('float')

    # filling missing values with 0
    df.fillna(0, inplace = True)

    #removing spaces from categorical columns
    df['vendorName'] = df['vendorName'].str.strip()
    df['Description'] = df['Description'].str.strip()

    #creating new coluns for better analysis 
    vendor_sales_summary['Grossprofit']= vendor_sales_summary['TotalSalesDollars']-vendor_sales_summary['TotalPurchaseDollars']
    vendor_sales_summary['profitMargin']= (vendor_sales_summary['Grossprofit']/vendor_sales_summary['TotalSalesDollars'])*100
    vendor_sales_summary['StockTurnover'] = vendor_sales_summary['TotalSalesQuantity']/vendor_sales_summary['TotalPurchaseQuantity']
    vendor_sales_summary['SalestoPurchaseRatio']= vendor_sales_summary['TotalSalesDollars']/vendor_sales_summary['TotalPurchaseDollars']


    return df

if __name__ =="__main__":
    # create database connection 
    engine = engine = create_engine("mysql+pymysql://root:pasha%40%401122@localhost/inventory")

    logging .info('creating vendor summary table.......')
    summary_df = create_vendor_summary(engine)
    logging.info(summary_df.head())

    logging.info("cleaning data.........")
    summary_df = create_vendor_summary(engine)
    logging.info(summary_df.head())

    logging.info("Ingesting data.........")
    ingest_db(clean_df,"vendor_sales_summary",engine)
    logging.info("completed")
