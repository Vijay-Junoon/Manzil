import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="manzil",
    user="postgres",
    password="postgres"
)

cursor = conn.cursor()

def create_tables():

    query = '''
    CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    company_name TEXT NOT NULL,
    established TEXT,
    employees TEXT,
    locations TEXT,
    business_domain TEXT,
    generic_information TEXT,
    hiring_proces TEXT
    );'''

    cursor.execute(query)

    # Schema migration: check and add missing columns for existing companies table
    cursor.execute("SELECT column_name FROM information_schema.columns WHERE table_name='companies';")
    existing_columns = [row[0] for row in cursor.fetchall()]
    new_columns = {
        'established': 'TEXT',
        'employees': 'TEXT',
        'locations': 'TEXT',
        'business_domain': 'TEXT',
        'generic_information': 'TEXT',
        'hiring_proces': 'TEXT'
    }
    for col, col_type in new_columns.items():
        if col not in existing_columns:
            cursor.execute(f"ALTER TABLE companies ADD COLUMN {col} {col_type};")

    query = '''
    CREATE TABLE IF NOT EXISTS company_problems (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    difficulty TEXT,
    title TEXT NOT NULL,
    frequency FLOAT,
    acceptance_rate FLOAT,
    link TEXT,
    topics TEXT[],
    FOREIGN KEY (company_id) REFERENCES companies(id)
    );'''

    cursor.execute(query)
    conn.commit()
    print("Created Tables!")

create_tables()