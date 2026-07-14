from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import os
import sys

# Ensure project root is in python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.db_client import conn, cursor
from src.agents.generateKYCInfo import generateInfo

app = FastAPI(title="Manzil Company Dashboard Server")

@app.get("/", response_class=HTMLResponse)
def read_root():
    """Serves the dashboard home page."""
    try:
        with open("templates/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>templates/index.html not found! Run the application from the project root.</h1>", status_code=404)

@app.get("/api/companies")
def get_companies():
    """Returns a list of all companies in the database for autocomplete."""
    cursor.execute("SELECT id, company_name FROM companies ORDER BY company_name;")
    rows = cursor.fetchall()
    return [{"id": row[0], "name": row[1]} for row in rows]

@app.get("/api/company/{company_id}")
def get_company_details(company_id: int, force_reextract: bool = False):
    """
    Fetches details for a single company.
    If cached info doesn't exist, queries the Groq LLM agent to populate it.
    """
    cursor.execute("""
        SELECT company_name, established, employees, locations, business_domain, generic_information, hiring_proces 
        FROM companies 
        WHERE id = %s;
    """, (company_id,))
    row = cursor.fetchone()
    
    if not row:
        return {"error": "Company not found"}, 404
        
    company_name = row[0]
    established = row[1]
    employees = row[2]
    locations = row[3]
    business_domain = row[4]
    generic_information = row[5]
    hiring_proces = row[6]

    # Call LLM extraction if there is no cache or if re-extraction is forced
    has_cache = all([established, employees, locations, business_domain, generic_information, hiring_proces])
    
    if force_reextract or not has_cache:
        print(f"Cache miss or force re-extraction for '{company_name}'. Querying Groq agent...")
        try:
            info = generateInfo(company_name)
            if info:
                # Update DB cache
                cursor.execute("""
                    UPDATE companies 
                    SET established = %s,
                        employees = %s,
                        locations = %s,
                        business_domain = %s,
                        generic_information = %s,
                        hiring_proces = %s
                    WHERE id = %s;
                """, (
                    info.established or "",
                    info.employees or "",
                    info.locations or "",
                    info.business_domain or "",
                    info.generic_information or "",
                    info.hiring_proces or "",
                    company_id
                ))
                conn.commit()
                
                # Update local variables for the API response
                established = info.established
                employees = info.employees
                locations = info.locations
                business_domain = info.business_domain
                generic_information = info.generic_information
                hiring_proces = info.hiring_proces
                print(f"Successfully cached details for '{company_name}'.")
        except Exception as e:
            print(f"Error extracting information via LLM agent for '{company_name}': {e}")
            # If the database transaction failed, rollback so the connection remains usable
            conn.rollback()

    # Query interview questions associated with this company
    cursor.execute("""
        SELECT title, difficulty, acceptance_rate, link, topics, frequency 
        FROM company_problems 
        WHERE company_id = %s 
        ORDER BY frequency DESC, title ASC;
    """, (company_id,))
    prob_rows = cursor.fetchall()

    questions = []
    topic_counts = {}
    total_topic_occurrences = 0

    for prow in prob_rows:
        title = prow[0]
        difficulty = prow[1]
        acceptance_rate = prow[2]
        link = prow[3]
        topics = prow[4] if prow[4] is not None else []
        frequency = prow[5]

        questions.append({
            "title": title,
            "difficulty": difficulty,
            "acceptance_rate": acceptance_rate,
            "link": link,
            "topics": topics,
            "frequency": frequency
        })

        for topic in topics:
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
            total_topic_occurrences += 1

    # Calculate dynamic topic distribution percentages
    topic_distribution = []
    if total_topic_occurrences > 0:
        sorted_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)
        for topic, count in sorted_topics:
            percentage = round((count / total_topic_occurrences) * 100, 1)
            topic_distribution.append({
                "topic": topic,
                "count": count,
                "percentage": percentage
            })

    return {
        "id": company_id,
        "company_name": company_name,
        "established": established,
        "employees": employees,
        "locations": locations,
        "business_domain": business_domain,
        "generic_information": generic_information,
        "hiring_proces": hiring_proces,
        "questions": questions,
        "topic_distribution": topic_distribution
    }

if __name__ == "__main__":
    import uvicorn
    # Start uvicorn server directly if run as main script
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
