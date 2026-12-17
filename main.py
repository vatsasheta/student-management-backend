from fastapi import FastAPI #FastAPI is a class that allows us to create a web application using Python.
import psycopg2 #psycopg2 is a library that allows us to connect to a PostgreSQL database using Python. 


app = FastAPI() #We create an instance of the FastAPI class, which will be our web application.

connection = psycopg2.connect(
    host='localhost',      #host is the address of the database server. In this case, it is running on the same machine as the web application, so we use "localhost".
    port='5432',           #port is the port number that the database server is listening on. The default port for PostgreSQL is 5432.
    database='postgres',   #database is the name of the database we want to connect to. In this case, it is called "postgres".
    user='postgres',       #user is the username we want to use to connect to the database. In this case, it is "postgres".
    password='vatsa'       #password is the password for the user we are using to connect to the database. In this case, it is "vatsa".
)

#Get All Students
@app.get('/Students') #This is a decorator that tells FastAPI that the following function should be called when a GET request is made to the root URL ("/"). #/Students is API endpoint

def get_all_students():                           #here you can use any name for the function, but it should be descriptive of what the function does. and fast api runs this function when a GET request is made to the root URL ("/").
    # return 'welcome' #if you want to return just a string, you can return it directly. FastAPI will automatically convert it to JSON format.  
    # if you want to return anything it should be in JSON but here we are returning dictionary. FastAPI will automatically convert it to JSON format.
    cursor = connection.cursor()                  #We create a cursor object, which allows us to execute SQL queries on the database. left side is variable name and right side is the method of connection object.
    cursor.execute('SELECT * FROM students')      #We execute a SQL query to select all rows from the "students" table. left side is method of cursor object and right side is the SQL query.
    
    # now how i will get what has returned by the query. so we will use fetchall() method of cursor object to get all rows returned by the query.
   
    rows = cursor.fetchall()                      #fetchall() method returns a list of tuples, where each tuple represents a row in the table. left side is variable name and right side is the method of cursor object.
    print(rows)  #{(101, 'Steve', 'AI'),(102, 'Elon', 'REACT'),(101, 'John', 'ML') } #this is the output of the query. it is a list of tuples, where each tuple represents a row in the table. 
    
    result = []                                    
    for row in rows:                             # rows is list and it will iterate 2 because there are 2 tuples in the list (102, 'Elon', 'REACT') row[0] = 102 so this way
        result.append({
            'id': row[0], 
            'name': row[1], 
            'course': row[2]
        }) 
        return result     
                          
    
    # [ {'id': 102, 'name': 'Elon', 'course': 'REACT'}, {}]