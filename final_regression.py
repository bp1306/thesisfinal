import pandas as pd
import numpy as np

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

import numpy as np
import matplotlib.pyplot as plt

from final_api import query, speed

from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import RFECV
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold

if input() == 'test':
    df = query(tournament="Australian",side='All',server_hand='All',returner_hand='All')
    player_info = {'2019':pd.read_csv('rankings/2019-01-07.csv',index_col='id'),'2020':pd.read_csv('rankings/2020-01-06.csv',index_col='id'),'2021':pd.read_csv('rankings/2021-01-04.csv',index_col='id')}
    ids = pd.read_csv("hawkeye/misc/player_ids.csv",index_col='id').dropna()
    df.server_id = df.server_id.astype(str)
    df.returner_id = df.returner_id.astype(str)
    df = df[df.serve_speed_kph !=np.nan]
    df.serve_speed_kph = df.serve_speed_kph.astype(str)

    X = pd.DataFrame(
        {
            'court_side':[side=='DeuceCourt' for side in df.court_side],
            'first_serve':[num==1 for num in df.serve_num],
            'point_winner_id':df.point_winner_id,
            'server_id':df.server_id,
            'returner_id':df.returner_id,
            'rally_length':df.rally_length,
            #Player info
            'server_rank':[player_info[str(int(row.year))].loc[row.server_id[3:].lower()]['rank'] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'server_hand':[(1 if player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].hand[0]=='R' else 0) if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'server_two_backhand':[(1 if player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].backhand[0]==2 else 0) if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'server_height':[player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].height[0] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'server_weight':[player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].weight[0] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'server_turned_pro':[player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].turned_pro[0] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'server_birthyear':[int(player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].birthdate[0][:4]) if row.server_id[3:].lower() in player_info[str(int(row.year))].index else 0  for _,row in df.iterrows()],
            
            'returner_rank':[player_info[str(int(row.year))].loc[row.returner_id[3:].lower()]['rank'] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'returner_hand':[(1 if player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].hand[0]=='R' else 0) if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'returner_two_backhand':[(1 if player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].backhand[0]==2 else 0) if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'returner_height':[player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].height[0] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'returner_weight':[player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].weight[0] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'returner_turned_pro':[player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].turned_pro[0] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
            'returner_birthyear':[int(player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].birthdate[0][:4]) if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1 for _,row in df.iterrows()],
            
            
            # Pre-point info
            'server_points': list(df.server_score),
            'server_games': [row.p1_cum_games if row.server_id==row.player1 else row.p2_cum_games for _,row in df.iterrows()],
            'server_sets': [row.p1_cum_sets if row.server_id==row.player1 else row.p2_cum_sets for _,row in df.iterrows()],
            
            'returner_points': df.returner_score,
            'returner_games': [row.p1_cum_games if row.returner_id==row.player1 else row.p2_cum_games for _,row in df.iterrows()],
            'returner_sets': [row.p1_cum_sets if row.returner_id==row.player1 else row.p2_cum_sets for _,row in df.iterrows()],

            # 'court_side': [1 if court_side=="DeuceCourt" else 0 for court_side in df.court_side],
            'point_num': list(df.point_num),
            'game_num': list(df.game_num),
            'set_num': list(df.set_num),
            'is_tiebreak': list(df.is_tiebreak),

            # In point info
            "T":[1 if dir=='T' else 0 for dir in df.serve_dir] ,
            "Body":[1 if dir=='Body' else 0 for dir in df.serve_dir] ,
            "Wide":[1 if dir=='Wide' else 0 for dir in df.serve_dir] ,
        
        'serve_speed':list(map(speed,df.serve_speed_kph)),
        'spin_rpm':df.spin_rpm,
        
        'x_serve_impact':abs(df.x_ball_serve_impact),
        'y_serve_impact':df.y_ball_serve_impact,
        'z_serve_impact':df.z_ball_serve_impact,
        
        #    'x_serve_net':abs(df.x_net_serve),
        'y_serve_net':df.y_net_serve,
        'z_serve_net':df.z_net_serve,
        
        'x_serve_bounce':abs(df.x_serve_bounce),
        'y_serve_bounce':df.y_serve_bounce,
        #    'z_serve_bounce':df.z_serve_bounce,
        
        
        'serve_return_impact_x':abs(df.serve_return_impact_x),
        'serve_return_impact_y':df.serve_return_impact_y,
        'serve_return_impact_z':df.serve_return_impact_z,

        #    'serve_return_net_x':abs(df.serve_return_net_x),
        'serve_return_net_y':df.serve_return_net_y,
        'serve_return_net_z':df.serve_return_net_z,

        'serve_return_bounce_x':abs(df.serve_return_bounce_x),
        'serve_return_bounce_y':df.serve_return_bounce_y,
        #    'serve_return_bounce_z':df.serve_return_bounce_z,


        }
    ).reset_index()

    additional_info = pd.DataFrame(
        {
            'is_break_point': [1 if row.returner_points>=3 and row.returner_points>row.server_points else 0 for _,row in X.iterrows()],
            'is_deuce': [1 if row.server_points>=3 and row.server_points==row.returner_points else 0 for _,row in X.iterrows()],
            'is_new_balls': [1 if game_num==1 or game_num==8 or (game_num>8 and (game_num-8)%9==0) else 0 for game_num in X.game_num],
            'games_with_balls': [game_num if game_num<8 else (game_num-8)%9 for game_num in X.game_num],
            'up_break': [1 if row.server_games>row.returner_games else 0 for _,row in X.iterrows()],
            'down_break': [1 if row.server_games < row.returner_games-1 else 0 for _,row in X.iterrows()],
            'serving_for_set': [1 if (row.server_games == 5 or row.server_games==6) and row.server_games>row.returner_games else 0 for _,row in X.iterrows()],     
            'serving_to_stay_in_set': [1 if (row.returner_games == 5 or row.returner_games==6) and row.returner_games>row.server_games else 0 for _,row in X.iterrows()],     
            'serving_for_match': [1 if row.server_sets==2 and (row.server_games == 5 or row.server_games==6) and row.server_games>row.returner_games else 0 for _,row in X.iterrows()],     
            'serving_to_stay_in_match': [1 if row.returner_sets==2 and (row.returner_games == 5 or row.returner_games==6) and row.returner_games>row.server_games else 0 for _,row in X.iterrows()],     
            # demo
            'diff_in_rank': [row.server_rank-row.returner_rank for _,row in X.iterrows()],
        }
    )

    print("Original Point:",len(X))
    X = pd.concat([X,additional_info],axis=1).drop(columns=['index']).dropna()
    X = X[X.server_rank!=-1]
    X = X[X.server_hand!=-1]
    X = X[X.server_two_backhand!=-1]
    X = X[X.server_height!=-1]
    X = X[X.server_weight!=-1]
    X = X[X.server_turned_pro!=-1]
    X = X[X.server_birthyear!=-1]
    X = X[X.returner_rank!=-1]
    X = X[X.returner_hand!=-1]
    X = X[X.returner_two_backhand!=-1]
    X = X[X.returner_height!=-1]
    X = X[X.returner_weight!=-1]
    X = X[X.returner_turned_pro!=-1]
    X = X[X.returner_birthyear!=-1]
    print("After NA Point", len(X))


    X.to_csv("data")

X = pd.read_csv("data")
print((set(query(returner_hand='any',server_hand='any').returner_id)))
input()

# print(len(X))



Y = X
for b in [True,False]:
    for a in [True,False]:
        X =Y
        min_features_to_select = 1  # Minimum number of features to consider
        clf = LogisticRegression()
        X=X[X.court_side==b]
        side ='Ad Court'
        if b:
            side = 'Deuce Court'
        
        num ='2nd'
        if a:
            num = '1st'

        X=X[X.first_serve==a]
        y = pd.Series([0 if row.rally_length>3 or (row.rally_length<4 and row.point_winner_id==row.returner_id) else 1 for  _,row in X.iterrows()])
        X = X.drop(columns=['court_side','point_winner_id','server_id','returner_id','rally_length'])
        Xt = StandardScaler().fit_transform(X)
        cv = StratifiedKFold(5)
        rfecv = RFECV(
            estimator=clf,
            step=1,
            cv=cv,
            scoring="accuracy",
            min_features_to_select=min_features_to_select,
            n_jobs=2,
        )

        rfecv.fit(Xt, y)
        # print(f"Optimal number of features: {rfecv.n_features_}")
        import matplotlib.pyplot as plt
        import pandas as pd

        data = {
            key: value
            for key, value in rfecv.cv_results_.items()
            if key in ["n_features", "mean_test_score", "std_test_score"]
        }
        cv_results = pd.DataFrame(data)
        plt.figure()
        plt.xlabel("Number of features selected")
        plt.ylabel("Mean test accuracy")
        plt.errorbar(
            x=cv_results["n_features"],
            y=cv_results["mean_test_score"],
            yerr=cv_results["std_test_score"],
        )
        plt.title(f"Recursive Feature Elimination \nwith correlated features\n{side} {num} serves")
        plt.show()

        data = []
        for i in range(cv.n_splits):
            mask = rfecv.cv_results_[f"split{i}_support"][
                rfecv.n_features_ - 1
            ]  # mask of features selected by the RFE
            features_selected = np.ma.compressed(np.ma.masked_array(X.columns, mask=1 - mask))
            # print(f"Features selected in fold {i}: {features_selected}")
            if i == 0:
                data = set(features_selected)
            else:
                data= data.intersection(list(features_selected))

        # print(data,len(data))
        X = X[list(data)]
        Xt = StandardScaler().fit_transform(X)
        X_train, X_test, y_train, y_test = train_test_split(Xt, y, test_size=0.2)
        clf = LogisticRegression()
        clf.fit(X_train,y_train)

        # print(clf.score(X_test,y_test))
        for i in range(len(clf.coef_[0])):
            print(f"{str(X.columns[i])} & {round((np.exp(clf.coef_[0][i])),2)}")
        print( f'&&{len(X)} & {round((sum(y)/len(y))*100)}\\% & {len(list(data))} & {round(clf.score(X_test,y_test)*100)}\\%\\\\')
