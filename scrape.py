# https://api.wtatennis.com/tennis/players/ranked?page=0&pageSize=50&type=rankSingles&sort=asc&metric=SINGLES&name=&at=2020-01-28&nationality=
# https://www.wtatennis.com/players/318033/barty_ashleigh
import requests
from bs4 import BeautifulSoup
import datetime
import pandas as pd
import time
import random


starting_week = datetime.date.fromisoformat('2019-01-07')
players = {}
for i in range(0,52*4):
    current_week =starting_week+datetime.timedelta(weeks=i)

    url = f"https://www.atptour.com/en/rankings/singles?dateWeek={current_week}&rankRange=1-250"
    print(url)
    response = requests.get(url)

    with open("index.html","w") as f:
        f.write(response.text)

    df = pd.DataFrame(columns=['id','birthdate','date','first_name','last_name','age','rank','hand','backhand','height','weight','age','turned_pro']) 
    rank = 1
    with open("index.html",'r') as f:
        response = f.read()
        soup = BeautifulSoup(response, 'html.parser')
        table = []
        tables = soup.find_all('li', class_="name center")
        for row in tables:
            link = row.a.get('href')
            split = link.split('/')
            name = split[3]
            id = split[4]
            if id in players:
                response = players[id]
                df.loc[len(df)]=[id,response['BirthDate'],current_week,response['FirstName'],response['LastName'],response['Age'],rank,response['PlayHand']['Id'],response['BackHand']['Id'],response['HeightIn'],response['WeightLb'],response['Age'],response['ProYear']]
            else:
                url = f"https://www.atptour.com/en/-/www/players/hero/{id}?v=1"
                response = requests.get(url)
                response = response.json()
                df.loc[len(df)]=[id,response['BirthDate'],current_week,response['FirstName'],response['LastName'],response['Age'],rank,response['PlayHand']['Id'],response['BackHand']['Id'],response['HeightIn'],response['WeightLb'],response['Age'],response['ProYear']]
                players[id] = {"BirthDate":response['BirthDate'],"FirstName":response['FirstName'],"LastName":response['LastName'],"Age":response['Age'],"PlayHand":{"Id":response['PlayHand']['Id']},"BackHand":{"Id":response['BackHand']['Id']},"HeightIn":response['HeightIn'],"WeightLb":response['WeightLb'],"Age":response['Age'],"ProYear":response['ProYear']}
            rank+=1

    df.to_csv(f"{current_week}.csv",index=False)
    time.sleep(random.randint(15,30))
