import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI,HTTPException #FastAPI is a class that allows us to create a web application using Python.
import psycopg2 #psycopg2 is a library that allows us to connect to a PostgreSQL database using Python. 
from pydantic import BaseModel #BaseModel is a class that allows us to create data models that can be used to validate the data passed in the body of the request.
from fastapi.middleware.cors import CORSMiddleware


load_dotenv()
app = FastAPI() #We create an instance of the FastAPI class, which will be our web application.

# Add the CORSMiddleware to the FastAPI application
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows specific origins defined in the list above
    allow_credentials=False,  # Allows cookies, authorization headers, or TLS client certificates
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers (Authorization, Content-Type, etc.)
)

# connection = psycopg2.connect(
#     host='localhost',      #host is the address of the database server. In this case, it is running on the same machine as the web application, so we use "localhost".
#     port='5432',           #port is the port number that the database server is listening on. The default port for PostgreSQL is 5432.
#     database='postgres',   #database is the name of the database we want to connect to. In this case, it is called "postgres".
#     user='postgres',       #user is the username we want to use to connect to the database. In this case, it is "postgres".
#     password='vatsa'       #password is the password for the user we are using to connect to the database. In this case, it is "vatsa".
# )

connection = psycopg2.connect(os.getenv("DATABASE_URL"))

connection.autocommit = True


class Student(BaseModel): #We create a class called Student that inherits from the BaseModel class. This class will be used to validate the data passed in the body of the request.
    id:int = None # here we use None as default value because when we create a new student record, we do not want to pass the id in the body of the request. The id will be generated automatically by the database. so we use None as default value.
    name:str = None
    course:str = None 
    # this is known as class based validation. we can use this class to validate the data passed in the body of the request. we can also use this class to create a new student record in the database.

#Get All Students
@app.get('/students') #This is a decorator that tells FastAPI that the following function should be called when a GET request is made to the root URL ("/"). #/Students is API endpoint

def get_all_students():                           #here you can use any name for the function, but it should be descriptive of what the function does. and fast api runs this function when a GET request is made to the root URL ("/").
    # return 'welcome' #if you want to return just a string, you can return it directly. FastAPI will automatically convert it to JSON format.  
    # if you want to return anything it should be in JSON but here we are returning dictionary. FastAPI will automatically convert it to JSON format.
    
    cursor = connection.cursor()                  #We create a cursor object, which allows us to execute SQL queries on the database. left side is variable name and right side is the method of connection object.
    cursor.execute('SELECT * FROM students')      #We execute a SQL query to select all rows from the "students" table. left side is method of cursor object and right side is the SQL query.
    
    # now how i will get what has returned by the query. so we will use fetchall() method of cursor object to get all rows returned by the query.
   
    rows = cursor.fetchall()                      #fetchall() method returns a list of tuples, where each tuple represents a row in the table. left side is variable name and right side is the method of cursor object.
    # print(rows)  #[(101, 'Steve', 'AI'),(102, 'Elon', 'REACT'),(101, 'John', 'ML') ] #this is the output of the query. it is a list of tuples, where each tuple represents a row in the table. 
    
    result = []                                    
    for row in rows:                             # rows is list and it will iterate 2 because there are 2 tuples in the list (102, 'Elon', 'REACT') row[0] = 102 so this way
        result.append({
            'id': row[0], 
            'name': row[1], 
            'course': row[2]
        }) 
    cursor.close()
    return result
                          
    
    # [ {'id': 102, 'name': 'Elon', 'course': 'REACT'}, {}]
    
    
    # que: get single student
@app.get('/students/{id}')                    #This is a decorator that tells FastAPI that the following function should be called when a GET request is made to the URL "/students/{id}". {id} is a path parameter that will be passed to the function.

def get_single_student(id: int):  # here int validates that the id passed in the URL is an integer. if it is not an integer, FastAPI will return a 422 Unprocessable Entity error.
    try:
        cursor = connection.cursor()              # here cusor fetch data from database and we will use it to get single student data from database.
        cursor.execute('SELECT * FROM students WHERE id = %s', (id,))  # here %s is placeholder and we write (id,)beacuse it is tuple and at starting letter there is commaafter that
        
        row = cursor.fetchone()
        
        cursor.close()

        return {
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    except:
            raise HTTPException(status_code=404, detail='ID not found')

# Create student record
@app.post('/students') # here POST method is used to create a new student record in the database. This is a decorator that tells FastAPI that the following function should be called when a POST request is made to the URL "/students".

# how the content of body passed 
#  def create_student_record(student: dict): # here student is a dictionary that contains the data passed in the body of the request. FastAPI will automatically convert the JSON data to a Python dictionary.
#     print(student)                        # OUTPUT: {'id': 103, 'name': 'John', 'course': 'ML'} # this is the data passed in the body of the request. it is a dictionary that contains the data of the new student record.
    # here dictionary cannot validate the data passes so we use class to validate the data passed in the body of the request. we will create a class called Student that will validate the data passed in the body of the request.
    
def create_student_record(student: Student): # here student is the instance of Student class
    try:
        #  print(student.id, student.name, student.course) # OUTPUT: 103 John ML # this is the data passed in the body of the request. it is an instance of the Student class that contains the data of the new student record.
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES (%s, %s, %s)', (student.id, student.name, student.course))
        connection.commit() # here coonnectin.comit() method is used to save the changes made to the database. if we do not use this method, the changes will not be saved to the database.
        cursor.close()
        
        raise HTTPException(status_code=201, detail='Student record created successfully') # here we return a HTTPException with status code 201 and a message that the student record was created successfully.
    
    except psycopg2.IntegrityError:                      # here we catch the IntegrityError exception that is raised when we try to insert a record with a duplicate primary key. in this case, the id is the primary key and it should be unique.
        connection.rollback() # here we rollback the changes made to the database. if we do not use this method, the changes will not be saved to the database and the next time we try to insert a record with a duplicate primary key, it will raise an IntegrityError exception again.
        raise HTTPException(status_code=400, detail='ID already exists') # here we raise a HTTPException with status code 400 and a message that the id already exists.

# replace or Update student record
@app.put('/students/{id}') # here PUT method is used to update an existing student record
def update_student_record(id: int, student: Student): # here id is the path parameter that is passed in the URL and student is the instance of Student class that contains the data of the student record to be updated. precedence of path parameter is more than body parameter. so if we pass id in both path and body, the value of id in path will be used to update the record.
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id = %s, name = %s, course = %s WHERE id = %s', (student.id, student.name, student.course, id)) # here we pass only id because it is a path parameter 
        if(cursor.rowcount == 0): # here we check if the rowcount is 0, it means that the record with the given id does not exist in the database. so we raise a HTTPException with status code 404 and a message that the id does not exist.
            connection.rollback()
            raise HTTPException(status_code=404, detail='ID does not exist')
        connection.commit()
        cursor.close()
        
        raise HTTPException(status_code=200, detail='Student record updated successfully')
    
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=400, detail='New Id already exists')
    
# PATCH method is used to update a specific field of an existing student record
@app.patch('/students/{id}')

def partial_update(id: int, student: Student):
    cursor = connection.cursor()
    if(student.id != None): # here we check if the id is not None, it means that the id is passed in the body of the request. so we update the id of the student record with the given id. if the id is None, it means that the id is not passed in the body of the request. so we do not update the id of the student record.
        cursor.execute('UPDATE students SET id = %s WHERE id = %s', (student.id, id))
    if(student.name != None):
        cursor.execute('UPDATE students SET name = %s WHERE id = %s', (student.name, id))
    if(student.course != None):
        cursor.execute('UPDATE students SET course = %s WHERE id = %s', (student.course, id))
        
    if(cursor.rowcount == 0): # here we check if the rowcount is 0, it means that the record with the given id does not exist in the database. so we raise a HTTPException with status code 404 and a message that the id does not exist.
        connection.rollback()
        raise HTTPException(status_code=404, detail='ID does not exist')    
    connection.commit()
    cursor.close()
    
    raise HTTPException(status_code=200, detail='Record Partially updated')
 

# Delete student record
@app.delete('/students/{id}') # here DELETE method is used to delete an existing student record
def delete_student_record(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM students WHERE id = %s', (id,))
    if(cursor.rowcount == 0): # here we check if the rowcount is 0, it means that the record with the given id does not exist in the database. so we raise a HTTPException with status code 404 and a message that the id does not exist.
        connection.rollback()
        raise HTTPException(status_code=404, detail='ID does not exist')
    connection.commit()
    cursor.close()
    
    raise HTTPException(status_code=200, detail='Student record deleted successfully')