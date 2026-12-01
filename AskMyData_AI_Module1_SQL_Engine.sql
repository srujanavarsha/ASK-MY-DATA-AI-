-- ============================================================================
-- PROJECT: AskMyData AI - Conversational BI Copilot & Anomaly Intelligence
-- MODULE 1: End-to-End SQL Data Cleaning, Multi-Table Join & KPI Ranking Engine
-- AUTHOR: Srujanavarsha Deshnehere
-- ============================================================================

-- VIEW 1: Clean & Standardized Orders Pipeline (Data Cleaning Layer)
WITH Cleaned_Orders AS (
    SELECT DISTINCT
        Order_ID,
        Customer_ID,
        Order_Date,
        CASE 
            WHEN City IN ('BLR', 'bangalore', 'Bangalore') THEN 'Bengaluru'
            WHEN City IN ('BOM', 'Bombay') THEN 'Mumbai'
            ELSE TRIM(City)
        END AS Clean_City,
        Product_Category,
        ABS(COALESCE(Order_Amount, 0)) AS Clean_Order_Amount,
        Payment_Status
    FROM raw_orders
),

-- VIEW 2: Customer Spend & Regional Ranking Layer (JOIN + GROUP BY + Window Function)
Customer_Regional_KPIs AS (
    SELECT 
        c.Customer_ID,
        TRIM(c.Customer_Name) AS Customer_Name,
        c.Account_Tier,
        o.Clean_City,
        COUNT(o.Order_ID) AS Total_Orders,
        SUM(o.Clean_Order_Amount) AS Total_Spend,
        DENSE_RANK() OVER (
            PARTITION BY o.Clean_City 
            ORDER BY SUM(o.Clean_Order_Amount) DESC
        ) AS City_Spend_Rank
    FROM customers c
    LEFT JOIN Cleaned_Orders o 
        ON c.Customer_ID = o.Customer_ID
    GROUP BY c.Customer_ID, TRIM(c.Customer_Name), c.Account_Tier, o.Clean_City
)

-- FINAL OUTPUT: Top 3 High-Value Customers per City for Executive Dashboard
SELECT *
FROM Customer_Regional_KPIs
WHERE City_Spend_Rank <= 3;
