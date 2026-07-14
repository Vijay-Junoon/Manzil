from db.db_client import conn,cursor
from pathlib import Path
ROOT = Path("company_data")
import pandas as pd

def fetch_companies():
    query = """
    select id, company_name from companies"""
    cursor.execute(query)
    data = cursor.fetchall()

    companies = {}

    for row in data:
        id = row[0]
        company_name = row[1]
        companies[company_name] = id

    return companies


def populate_problems(companies):

    query = "INSERT INTO company_problems(company_id,difficulty,title,frequency,acceptance_rate,link,topics)values(%s,%s,%s,%s,%s,%s,%s);"
    for company_folder in ROOT.iterdir():
        

        file = company_folder / '5. All.csv'

        df = pd.read_csv(file)
        company_id = companies[company_folder.name]
        for _,row in df.iterrows():
            if pd.isna(row["Topics"]):
                topics = []
            else:
                topics = [t.strip() for t in row["Topics"].split(",")]            
            cursor.execute(query,(company_id,row['Difficulty'],row['Title'],row['Frequency'],row['Acceptance Rate'],row['Link'],topics))
    
    conn.commit()
    print("Populated table!")

companies = fetch_companies()
populate_problems(companies)
