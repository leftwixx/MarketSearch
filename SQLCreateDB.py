from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive
from Secrets import Secrets
import pandas as pd
import sqlalchemy
import mysql.connector
from sqlalchemy import create_engine
from sqlalchemy import text
import pygsheets

client = pygsheets.authorize(service_account_file="market-search-2023-48a880c79a7c.json")
spreadsht = client.open("2023-2025 Market Sheet") #change the title too
worksht = spreadsht.worksheet("title", "Master")

months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
years = ['22', '23', '24', '25'] # every year, add the year
dates = ['Ticker'] + ['Company'] + [j+i for i in years for j in months]

rownumber = 2
df = pd.DataFrame()

for rownumber in range(2, 336):
    data = worksht.get_values("A" + str(rownumber), "AX" + str(rownumber)) #Every year, change this so that it has 12 more columns
    df2 = pd.DataFrame(data, columns = dates)
    df = pd.concat([df, df2], axis=0, ignore_index=True)
    print(df)

print(df)

mydb = mysql.connector.connect(
  host=Secrets.host,
  user=Secrets.user,
  password=Secrets.password,
  database=Secrets.database
)
mycursor = mydb.cursor()
mycursor.execute("CREATE TABLE IF NOT EXISTS sales (id INT AUTO_INCREMENT PRIMARY KEY)")

engine = create_engine(Secrets.engine)

df.to_sql(name = 'sales', con=engine, if_exists='replace')

#print(df)
#df.to_sql(name='sales', con=engine, if_exists='replace', index=False)

#with engine.connect() as conn:
#    conn.execute(text("CREATE DATABASE IF NOT EXISTS Market_Data"))
#    conn.execute(text("USE Market_Data"))
#    df.to_sql(name='sales', con=conn, if_exists='replace', index=False)
#    #result = conn.execute(text("SELECT * FROM users")).fetchall()


#print(engine.execute("SELECT * FROM Market_Data").fetchall())


