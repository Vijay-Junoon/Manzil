from langchain_groq import ChatGroq
from langchain.agents import create_agent
from dotenv import load_dotenv

load_dotenv()
from models.models import CompanyInfo

import os
KYC_INFO_API = os.getenv('KYC_INFO_API')

model = ChatGroq(
    model = "llama-3.3-70b-versatile",
    api_key = KYC_INFO_API
)

agent = create_agent(
    model = model,
    response_format = CompanyInfo
)

def generateInfo(company_name):
    prompt = f"You are an Industrial Specialist. Your role is to generate company information according to response format and return it. In the response format, for 'generic_information' add 3-4 points regarding the company.The company is: {company_name}"
    
    response = agent.invoke({
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            })

    info = response.get('structured_response')
    return info

