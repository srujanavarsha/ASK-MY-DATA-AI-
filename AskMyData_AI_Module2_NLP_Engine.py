# ============================================================================
# PROJECT: AskMyData AI - Conversational BI Copilot & Anomaly Intelligence
# MODULE 2: Python + AI Unstructured Review & Defect Classifier (NLP Pipeline)
# AUTHOR: Srujanavarsha Deshnehere
# ============================================================================

import os
import pandas as pd
from google import genai

# Step 1: Load raw customer reviews CSV using Pandas
df = pd.read_csv("customer_reviews.csv")
df = df.fillna("")

# Step 2: Connect to AI API safely using environment variable (.env)
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Step 3: Classify each unstructured review into strict Structured Columns
# Sentiment: Positive / Neutral / Negative
# Defect_Category: Hardware Defect / Shipping Delay / Billing Issue / None

# Step 4: Calculate exact % breakdown of defects (e.g., 52% Hardware Defects)
print(df["Defect_Category"].value_counts(normalize=True))

# Step 5: Export clean Structured Table for Power BI Star Schema Dashboard
df.to_csv("powerbi_ready_reviews.csv", index=False)
