import pandas as pd
import datetime
import numpy as np
def lookup(id,week):
    current_week = datetime.date.fromisoformat(week)
    df2 = pd.read_csv(f'rankings/{current_week}.csv',index_col='id')
    return df2.loc[[id.lower()[3:]]]


def merge(file,court_side,direction):
   
    df = pd.read_csv(file).replace(np.nan,'0',regex=True)

    df2 = pd.DataFrame()
    df3 = pd.DataFrame(columns=df.columns)
    for i, row in df.iterrows():
        server = 0
        returner = 0
        try:
            server=lookup(row.server_id,'2020-01-13')
            returner = lookup(row.returner_id,'2020-01-13')
            row.player1
            row.player2
        except:
            continue
        if server.hand[row.server_id.lower()[3:]]!='R' or returner.hand[row.returner_id.lower()[3:]]!='R':
            return pd.DataFrame()
        # if  int(row.serve_num)!=1 or row.serve_dir!=direction or row.court_side != court_side:
        #     continue
            
        if len(df2)==0:
            df2 = pd.concat([server.add_suffix('_server').reset_index(), returner.add_suffix('_returner').reset_index()], axis=1)
            df2.insert(0,"new_id",[i])
            df2.set_index("new_id")
            df3.loc[len(df3)] = row
        else: 
            y = pd.concat([server.add_suffix('_server').reset_index(), returner.add_suffix('_returner').reset_index()], axis=1)
            y.insert(0,"new_id",[i])
            df2 = pd.concat([df2,y])
            df3.loc[len(df3)] = row
    if len(df2)==0:
        return df2
    df2 = df2.set_index("new_id").reset_index()
    df = pd.concat([df3,df2],axis=1)
    # print(any([np.isnan(x) for x in df.turned_pro_server]))
    return df
   


if __name__=="__main__":
    main()