# create a base image
FROM python:3.11.14

#create a working directory
WORKDIR /app


#copy all the files into the working directory
COPY . /app


#install requirements into the image
RUN pip install -r requirements.txt


#expose port(the port where it will run inside container)
EXPOSE 8000


#write command which will execute the churn_api file inside container
CMD ["uvicorn", "churn_api:app", "--host", "0.0.0.0", "--port", "8000"]