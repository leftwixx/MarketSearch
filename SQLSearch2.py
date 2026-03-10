from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium import webdriver
from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive
from datetime import date
from datetime import datetime
from Secrets import Secrets
import pandas as pd
import mysql.connector
from sqlalchemy import create_engine
import pygsheets
import os.path
import time

mydb = mysql.connector.connect(
  host=Secrets.host,
  user=Secrets.user,
  password=Secrets.password,
  database=Secrets.database
)
mycursor = mydb.cursor()
mycursor.execute("SELECT * FROM market_data.sales")
result = mycursor.fetchall()

months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
years = ['22', '23', '24', '25'] #add the year to this list
dates = ['Ticker'] + ['Company'] + [j+i for i in years for j in months]

df = pd.DataFrame()
for x in result:
    df2 = pd.DataFrame([list(x[1:])], columns = dates)
    df = pd.concat([df, df2], axis=0, ignore_index=True)
    print(df)

mydb.close()

month = datetime.now().month
year = datetime.now().year

previousmonth = (year - 2022) * 12 + month
print(previousmonth)
print(dates[previousmonth])

get_data_month = month - 1
if get_data_month == 0:
    get_data_month = 12

get_data_year = year
if month == 1:
    get_data_year = year - 1

ticker_column = df['Ticker']
ticker_list = []
print(ticker_column)
for x in ticker_column:
    ticker_list.append(x)
print(ticker_list)
get_column = df[dates[previousmonth]]
revenue_list = []
print(get_column)
for x in get_column:
    revenue_list.append(x)
print(revenue_list)

service = Service()
options = webdriver.ChromeOptions()
driver = webdriver.Chrome(service=service, options=options)

stopped = True
iterator = 0
for x in ticker_list:

    if(revenue_list[iterator] != ''):
        print(ticker_list[iterator] +" has value " + revenue_list[iterator])

    if revenue_list[iterator] == '-':
        stopped = True
        while stopped:
            try:
                driver.get("https://emops.twse.com.tw/server-java/t05st10_ifrs_e?id=&key=&TYPEK=all&step=31&co_id=" + str(x) + "&YEAR=" + str(get_data_year) + "&MONTH=" + str(get_data_month))
                driver.implicitly_wait(2)
                time.sleep(2)
                revenue_list[iterator] = driver.find_element(By.XPATH, "//*[@id=\"company_e\"]/table/tbody/tr[3]/td[2]").text
                print("New Value: " + revenue_list[iterator])
                
                if(revenue_list[iterator] != ''):
                    stopped = False
            except:
                try:
                    if driver.find_element(By.CLASS_NAME, "textError").text == "No match data was found." or driver.find_element(By.CLASS_NAME, "textError").text == "No match company was found.":
                        print("No Data")
                        stopped = False
                except:
                    print("Too Fast")
                    stopped = True
    iterator += 1
    print("")


driver.close()

print(revenue_list)

df2 = pd.DataFrame({dates[previousmonth]: revenue_list})
print(df2)

df[dates[previousmonth]] = df2[dates[previousmonth]]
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
mydb.close()


APPLELINK = "https://drive.google.com/file/d/1z-jntSfURj6EvBvpx6RPi4NrdLET94RK/view?usp=sharing"
NVIDIALINK = "https://drive.google.com/file/d/1ShomKbIomxMUcx9cwKVL0xc-fysK665p/view?usp=sharing"

companies_column = df.get('Company').tolist()
#print(companies_column)

for x in range(1,50):
    df.replace(companies_column[x], "=HYPERLINK(\"" + APPLELINK + "\",\"" + companies_column[x] + "\")", inplace = True)

for x in range(255,274):
    df.replace(companies_column[x], "=HYPERLINK(\"" + NVIDIALINK + "\",\"" + companies_column[x] + "\")", inplace = True)


client = pygsheets.authorize(service_account_file="market-search-2023-48a880c79a7c.json")
spreadsht = client.open("2023-2025 Market Sheet")
worksht = spreadsht.worksheet("title", "Master")
worksht.set_dataframe(df,(1,1))

"""
gauth = GoogleAuth(os.path.abspath("settings.yaml"))
gauth.LocalWebserverAuth()
drive = GoogleDrive(gauth)
outfile = 'TWN Monthly Sales_' + date.today().strftime("%m-%d-%Y") + ".csv"
df.to_csv(outfile, index=False)
gfile = drive.CreateFile({'parents': [{'id': Secrets.gfileid}], 'title': outfile})
gfile.SetContentFile(outfile)
gfile.Upload()
"""