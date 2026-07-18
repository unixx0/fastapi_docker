from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from typing import Annotated, Literal, Dict
from pydantic import BaseModel, Field, field_validator, computed_field
import joblib
import pandas as pd

app= FastAPI()

class UserInput(BaseModel):
    gender: Annotated[Literal['Male', 'Female'], Field(..., description= "The gender of the person")]
    SeniorCitizen: Annotated[Literal['Yes', 'No'], Field(..., description= "Whether the person is senior or not")]
    Partner: Annotated[Literal['Yes', 'No'], Field(..., description= "Whether s/he as partner or not")]
    Dependents: Annotated[Literal['Yes', 'No'], Field(..., description= "Whether s/he has dependents or not")]
    tenure: Annotated[int | float, Field(..., description= "The tenure of the subscription", ge= 0)]
    PhoneService: Annotated[Literal['Yes', 'No'], Field(..., description= "Whether the perosn has phone service or not")]
    MultipleLines: Annotated[Literal['Yes', 'No', 'No phone service'], Field(..., description= "Whether s/he as partner or not")]
    InternetService: Annotated[Literal['DSL', 'Fiber optic','No' ], Field(..., )]
    OnlineSecurity: Annotated[Literal['No', 'Yes', 'No internet service'], Field(...)]
    OnlineBackup: Annotated[Literal['No', 'Yes', 'No internet service'], Field(...)]
    DeviceProtection: Annotated[Literal['No', 'Yes', 'No internet service'], Field(...)]
    TechSupport: Literal['Yes', 'No']
    StreamingTV: Literal['Yes', 'No']
    StreamingMovies:Literal['Yes', 'No']
    Contract:Literal['Month-to-month', 'One year']
    PaperlessBilling: Literal['Yes', 'No']
    PaymentMethod: Literal['Electronic check', 'Mailed check', 'Bank transfer (automatic)']
    MonthlyCharges: int| float
    

    @field_validator('SeniorCitizen', mode= 'after')
    @classmethod
    def convert_seniorcitizen(cls, value)-> int:
        if value== 'Yes':
            return 1
        else:
            return 0


    @computed_field
    @property
    def TotalCharges(self)-> float | int:
        return self.tenure * self.MonthlyCharges

class ModelOutput(BaseModel):
    response: Dict[str, Dict]
    FinalPrediction: str
    Probability_of_each_class: Dict[str, float]


model= joblib.load("churn_model.pkl")

# we can also verify the output of the api like this
@app.post('/predict', response_model= ModelOutput)
def churn_predictor(data: UserInput):
    data= pd.DataFrame([
        data.model_dump()
    ])

    prediction= int(model.predict(data)[0])
    prediction_proba= model.predict_proba(data)[0].tolist()
    classes= model.classes_.tolist()
    proba_dict= dict(zip(classes, list(map(lambda x: round(x, 4), prediction_proba))))
    return JSONResponse(status_code= 200, content= {'response': {
        'Probability_of_each_class': proba_dict,
        'FinalPrediction': "Customer will leave the subscription" if prediction == 1 else "Customer willnot leave the subscription"
    }})





