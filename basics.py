from fastapi import FastAPI, Path, HTTPException, Query
import json
from fastapi.responses import JSONResponse
from pydantic import BaseModel, computed_field, Field, field_validator
from typing import Annotated, Literal, Optional
import re


class Patient(BaseModel):
    pid: Annotated[str, Field(..., description= "The Id of the patient", examples= ['P001'])]
    name:Annotated[str, Field(..., description= "The name of the Patient", max_length= 50)]
    city: Annotated[str, Field(..., description= "The city where the patient Lives", examples= ['Kathmandu'])]
    age: Annotated[int, Field(..., description= "The age of the patient", gt= 0, lt= 120)]
    gender:Annotated[Literal['male', 'female'], Field(..., description= "The gender of the patient")]  
    height:Annotated[float, Field(..., description= "The height of the Patient", gt= 0.0)]
    weight: Annotated[float, Field(..., description= "The weight of the patient", gt= 0.0)]


    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.height/(self.weight**2), 2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi <18.5:
            return "underweight"
        elif self.bmi <25:
            return "normal"
        
        elif self.bmi < 30:
            return "normal"
        
        else:
            return "Overweight"
        
    
    @field_validator('pid', mode= 'after')
    @classmethod
    def validate_pid(cls, value):
        matched= re.match( r"^P\d{3}$", value)

        if not bool(matched):
            raise ValueError("The pattern didnt match")
        
        return value


class UpdatePatient(BaseModel):

    name:Annotated[str | None, Field( description= "The name of the Patient", max_length= 50)]= None
    city: Annotated[Optional[str], Field(default= None, description= "The city where the patient Lives", examples= ['Kathmandu'])]
    age: Annotated[int |None, Field( description= "The age of the patient", gt= 0, lt= 120)] = None
    gender:Annotated[Literal['male', 'female'] | None, Field( description= "The gender of the patient")]  = None
    height:Annotated[float | None, Field( description= "The height of the Patient", gt= 0.0)]= None
    weight: Annotated[float | None, Field(description= "The weight of the patient", gt= 0.0)]= None



def load_data():
    with open('./patients.json', 'r') as file:
        file= file.read()
        data= json.loads(file)
        return data
    

def save_data(data):
    with open ("patients.json", 'w') as file:
        json.dump(data, file)
app= FastAPI()


@app.get("/")
def home():
    return {'message': 'Patient Management System'}


@app.get('/about')
def about():
    return {'message': 'This is a patient management system API'}


@app.get('/view')
def view():
    return load_data()



#path parameters; variable in the path name and the argument in function must be same
#In FastAPI, the Path function is used to declare metadata, validation rules, and documentation for path parameters.
@app.get('/patients/{patient_id}')
def get_patient(patient_id: str= Path(..., description= "The ID of the patient", example= 'P001')):
    data= load_data()

    if data.get(patient_id, ''):
        return data.get(patient_id)
    
    raise HTTPException(status_code= 404, detail= 'Patient Not found')




#query parameter
#Query function is same like path function, but we can set default value too
@app.get("/sorted_details")
def sorted_details(sort_by: str= Query(..., description= 'The value for which the data need to be sorted'),
                   order: str= Query(default= 'asc', description= 'The value which defines the value should be sorted on ascending or descending')):
    
    if sort_by not in ['bmi', 'height', 'weight']:
        raise HTTPException(status_code= 400, detail= "Please choose from ['bmi', 'height']")
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code= 400, detail= "Please choose between ['asc', 'desc']")
    
    data= load_data()
    sorted_data= dict(sorted(data.items(), key= lambda x: x[1].get(f"{sort_by}"), reverse= True if order== 'desc' else False))
    return sorted_data



#post method
@app.post("/create_patient")
def create_patient(patient: Patient):
      #all of the backgroung task like crating pydantic object on tha basis of input given by user(request model), validating it  and passing it to function is automatically done by FastAPI

    #load the data
    data= load_data()

    #check if the pid already exist in the data
    for key in data.keys():
        if patient.pid== key:
            raise HTTPException(status_code= 400, detail= 'Patient Id already Exists')
        

    #write the data in json
    data[patient.pid]= patient.model_dump(exclude= ['pid'])
    save_data(data)

    return JSONResponse(status_code= 201, content= {'message': 'patient Created Successfully'})

    
@app.put("/edit/{patient_id}")
def edit_patient(patient_id: str, updated_info: UpdatePatient):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code= 404, detail= "Patient Not found")
    
    patient_info= data[patient_id]
    updated_info_dict= updated_info.model_dump(exclude_unset= True)

    for key, value in updated_info_dict.items():
        patient_info[key]= value

    if 'weight' or 'height' in updated_info_dict.keys():
        patient_info['bmi']= round(patient_info['height']/(patient_info['weight']**2), 2)


        if patient_info['bmi'] <18.5:
            patient_info['verdict'] ="underweight"
        elif patient_info['bmi'] <25:
            patient_info['verdict'] ="normal"
        
        elif patient_info['bmi'] < 30:
            patient_info['verdict'] ="normal"
        
        else:
            patient_info['verdict'] ="Overweight"

    
    save_data(data)
        

    return JSONResponse(status_code= 201, content= {'message': 'Successfully Edited'})
        

@app.delete("/delete_patient")
def delete_patient(patient_id:str):
    data= load_data()
    if patient_id not in data:
        raise HTTPException(status_code= 404, detail= "Patient not found")
    
    del data[patient_id]

    save_data(data)
    return JSONResponse(status_code= 201, content= {'message': "successfully deleted"})
    



