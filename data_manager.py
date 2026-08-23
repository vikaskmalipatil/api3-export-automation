import os
import pandas as pd
from datetime import datetime
import re

DATA_DIR = 'data'
os.makedirs(DATA_DIR, exist_ok=True)

BUYERS_FILE = os.path.join(DATA_DIR, 'buyers.csv')
SENT_LOG_FILE = os.path.join(DATA_DIR, 'sent_log.csv')

def init_files():
    if not os.path.exists(BUYERS_FILE):
        pd.DataFrame(columns=['email_address', 'buyer_name', 'company_name', 'website', 'country', 'source_platform', 'category', 'validation_status', 'contacted']).to_csv(BUYERS_FILE, index=False)
    if not os.path.exists(SENT_LOG_FILE):
        pd.DataFrame(columns=['email_address', 'status', 'timestamp', 'campaign', 'error']).to_csv(SENT_LOG_FILE, index=False)

init_files()
