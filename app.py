import streamlit as st
import requests

st.set_page_config(page_title= "Churn Prediction", layout= 'centered')

st.title("Churn Prediction System")
gender= st.selectbox(label= "Select your gender", options= ['Male', 'Female'])
SeniorCitizen= st.selectbox(label= "SeniorCitizen", options= ['Yes', 'No'])
Partner=st.selectbox(label= "Partner", options= ['Yes', 'No'])
Dependents=st.selectbox(label= "Dependents", options= ['Yes', 'No'])
tenure=st.number_input("Enter the tenure", min_value= 0)
PhoneService=st.selectbox(label= "PhoneService", options= ['Yes', 'No'])
MultipleLines=st.selectbox(label= "MultipleLines", options= ['Yes', 'No','No phone service'])
InternetService=st.selectbox(label= "InternetService", options= ['DSL', 'Fiber optic','No' ])
OnlineSecurity=st.selectbox(label= "SOnlineSecurity", options= ['No' ,'Yes' ,'No internet service'])
OnlineBackup=st.selectbox(label= "OnlineBackup", options= ['No' ,'Yes' ,'No internet service'])
DeviceProtection=st.selectbox(label= "DeviceProtection", options= ['No', 'Yes', 'No internet service'])
TechSupport=st.selectbox(label= "TechSupport", options= ['Yes', 'No'])
StreamingTV=st.selectbox(label= "streamingTV", options= ['Yes', 'No'])
StreamingMovies=st.selectbox(label= "StreamingMovies", options= ['Yes', 'No'])
Contract=st.selectbox(label= "Contract", options= ['Month-to-month', 'One year'])
PaperlessBilling=st.selectbox(label= "PaperlessBilling", options= ['Yes', 'No'])
PaymentMethod=st.selectbox(label= "PaymentMethod", options= ['Electronic check', 'Mailed check', 'Bank transfer (automatic)'])
MonthlyCharges=st.number_input("Enter the Monthly Charges", min_value= 0)


enter= st.button(label= 'Click to Submit')

PREDICT_API_LINK ="http://127.0.0.1:8000/" + 'predict'

data= {
    'gender': gender,  
'SeniorCitizen':SeniorCitizen,
'Partner':Partner,
'Dependents':Dependents,
'tenure':tenure,
'PhoneService':PhoneService,
'MultipleLines':MultipleLines,
'InternetService':InternetService,
'OnlineSecurity':OnlineSecurity,
'OnlineBackup':OnlineBackup,
'DeviceProtection':DeviceProtection,
'TechSupport':TechSupport,
'StreamingTV':StreamingTV,
'StreamingMovies': StreamingMovies,
'Contract':Contract,
'PaperlessBilling':PaperlessBilling,
'PaymentMethod': PaymentMethod,
'MonthlyCharges': MonthlyCharges
}


if enter:
    if not all(value is not None for value in data.values()):
        st.error('Enter all the details')

    else:
        try:
            response= requests.post(
                url= PREDICT_API_LINK,
                json= data
            )
            if response.status_code ==200:
                model_prediction= response.json()
                st.write(model_prediction)

            else:
                st.error(f"{response.status_code} - {response.text}")

        except requests.exceptions.ConnectionError:
            st.error("Failed to connect to the API")

        
