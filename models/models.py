from pydantic import BaseModel,Field


class CompanyInfo(BaseModel):
    companyName:str = ""
    established: str = ""
    employees: str = ""
    locations: str = ""
    business_domain:str = ""
    generic_information: str = ""
    hiring_proces: str = ""