import pandas as pd
import glob
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.api as sm
def speed(s):
    return float(s.split(' ')[0])

def load_per_match_data(tournament="Australian",server_hand="right-handed",returner_hand="right-handed",tour="atp",year="20"):
    # australian open
    files =  glob.glob(f'hawkeye/play_by_play/{tour}_australian_open_{year}*')
    if tournament.lower().strip() == "french":
        files = glob.glob(f'hawkeye/play_by_play/{tour}_roland_garros_{year}*S*')

    ids = pd.read_csv("hawkeye/misc/player_ids.csv",index_col='id')
    print(f"Reading {len(files)} files...")

    # direct = ['T','Body','Wide']
    # side = ['DeuceCourt']
    # num = [1,2]
    direct = [1]
    side = ['DeuceCourt','AdCourt']
    num = [1,2]

    df = pd.DataFrame(columns=['court_side',"server_id",'returner_id','year','serve_num',"speed","speed_std","spin","spin_std",'win','make','x_ball_serve_impact',
'y_ball_serve_impact',
'z_ball_serve_impact',
'y_net_serve',
'z_net_serve',
'x_serve_bounce',
'y_serve_bounce',
# 'z_serve_bounce',
'serve_return_impact_x',
'serve_return_impact_y',
'serve_return_impact_z',
'serve_return_net_y',
'serve_return_net_z',
'serve_return_bounce_x',
'serve_return_bounce_y',
"n",
# 'serve_return_bounce_z'
])#"direction","court_side","serve_num","make", "win","ev","num",'rally_length'])

    ids = pd.read_csv("hawkeye/misc/player_ids.csv",index_col='id')
    ds=0

    for file in files:
        # print(file)
        year = int(file[39:43]) if tournament.lower().strip()=='french' else int(file[41:45]) 
        columns =['server_id','returner_id',"court_side","serve_dir","serve_num",'point_end_type','point_winner_id','serve_speed_kph','spin_rpm','x_ball_serve_impact',
'y_ball_serve_impact',
'z_ball_serve_impact',
'y_net_serve',
'z_net_serve',
'x_serve_bounce',
'y_serve_bounce',
# 'z_serve_bounce',
'serve_return_impact_x',
'serve_return_impact_y',
'serve_return_impact_z',
'serve_return_net_y',
'serve_return_net_z',
'serve_return_bounce_x',
'serve_return_bounce_y',
# 'serve_return_bounce_z'
]
        temp = pd.read_csv(file,usecols=columns+['rally_length'])
        server = temp.server_id.dropna().astype(int).astype(str).to_list()[0] if tournament.lower().strip()=="french" else temp.server_id.dropna().to_list()[0]
        returner =  temp.returner_id.dropna().astype(int).astype(str).to_list()[0] if tournament.lower().strip()=="french" else temp.returner_id.dropna().to_list()[0]
        players=[server,returner]
        playerid = {server:returner,returner:server}
        if ids.loc[server].player_handedness==server_hand and ids.loc[returner].player_handedness==returner_hand:
            for d in direct:
                for s in side:
                    for n in num:
                        for p in players:
                            # print(ds)
                            ds+=1

                            av = temp[temp['court_side']==s]
                            # av = av[av['serve_dir']==d]
                            av = temp
                            # av =  av[av['serve_num']==2]

                            
                            # first =  av[av['serve_num']==1].dropna()
                            # second = av[av['serve_num']==2].dropna()
                            # first = first[first['point_end_type']!='Faulty Serve']
                            # second = second[second['point_end_type']!='Faulty Serve']
                            # diff_speeds = np.mean(list(map(speed,first.serve_speed_kph)))-np.mean(list(map(speed,second.serve_speed_kph)))

                            av = av[av['serve_num']==n]
                            av = av.dropna(subset="server_id")
                           
                            if tournament.lower().strip()=="french":
                                av = av[av['server_id'].astype(int).astype(str)==p]
                            else:
                                av =av[av['server_id']==p]
                            
                            

                            make = av[av['point_end_type']!='Faulty Serve']
                            make = make[make['point_end_type']!="DoubleFault"].reset_index()
                           
                            win = make[make['point_winner_id']==p]
                            if tournament.lower().strip()=="french":
                                win = make[make['point_winner_id'].astype(int).astype(str)==p]
                           
                            
                            neutral = make[ (make['rally_length'].astype(int)>=4)|((make['rally_length'].astype(int)<4) & (make.point_winner_id!=make.server_id))]
                            # print(neutral[['rally_length','point_winner_id','server_id']])
                            m = 0 if len(av)==0 else len(make)/len(av)
                            w = 0 if len(make)==0 else len(win)/len(make)
                            e = 0 if len(make)==0 else len(win)/len(av)
                            qr =0 if len(make)==0 else 1-len(neutral)/len(make)
                    
                           
                            speeds = (av[av.spin_rpm!=0]).dropna(subset=["serve_speed_kph","spin_rpm"])
                            speeds = speeds[speeds['serve_speed_kph']!='0 KPH']

                            serve_speeds = list(map(speed,speeds.serve_speed_kph))
                            t = pd.DataFrame({"a":serve_speeds,"b":speeds.spin_rpm})
                            t = t[t.a>=50]

                            T = make[make['serve_dir']=='T']
                            # B = make[make['serve_dir']=='Body']
                            W = make[make['serve_dir']=='Wide']
                            v = abs(np.mean(T.y_ball_serve_impact) - np.mean(W.y_ball_serve_impact))
                            # new = pd.DataFrame({"id":[p],'rally_length':np.mean(make.rally_length),"serve_return_impact_x":np.mean(make.serve_return_impact_x),"pt":len(T)/len(make),"serve_var":v,"speed":np.mean(np.mean(t.a)),"speed_std":np.std(t.a),"spin":np.mean(t.b),"spin_std":np.std(t.b),"direction":[d],"court_side":[s],"serve_num":[n],"make":[m], "win":w,"ev":[e],"num":[len(av)],"diff_speeds":diff_speeds} )  
                            new = pd.DataFrame({"server_id":[p],"returner_id":playerid[p],'year':year,"speed":np.mean(serve_speeds),"speed_std":np.std(serve_speeds),"spin":np.mean(make.spin_rpm.dropna()),"spin_std":np.std(make.spin_rpm.dropna()),'win':w,'make':m,'x_ball_serve_impact':np.mean(abs(make.x_ball_serve_impact.dropna())),'x_ball_serve_impact_std':np.std(abs(make.x_ball_serve_impact.dropna())),
'y_ball_serve_impact':np.mean(make.y_ball_serve_impact.dropna()),'y_ball_serve_impact_std':np.std(make.y_ball_serve_impact.dropna()),
'z_ball_serve_impact':np.mean(make.z_ball_serve_impact.dropna()),'z_ball_serve_impact_std':np.std(make.z_ball_serve_impact.dropna()),
'y_net_serve':np.mean(make.y_net_serve.dropna()),'y_net_serve_std':np.std(make.y_net_serve.dropna()),
'z_net_serve':np.mean(make.z_net_serve.dropna()),'z_net_serve_std':np.std(make.z_net_serve.dropna()),
'x_serve_bounce':np.mean(abs(make.x_serve_bounce.dropna())),'x_serve_bounce_std':np.std(abs(make.x_serve_bounce.dropna())),
'y_serve_bounce':np.mean(make.y_serve_bounce.dropna()),'y_serve_bounce_std':np.std(make.y_serve_bounce.dropna()),
# 'z_serve_bounce':np.mean(make.z_serve_bounce.dropna()),'z_serve_bounce_std':np.std(make.z_serve_bounce.dropna()),
'serve_return_impact_x':np.mean(abs(make.serve_return_impact_x.dropna())),'serve_return_impact_x_std':np.std(abs(make.serve_return_impact_x.dropna())),
'serve_return_impact_y':np.mean(make.serve_return_impact_y.dropna()),'serve_return_impact_y_std':np.std(make.serve_return_impact_y.dropna()),
'serve_return_impact_z':np.mean(make.serve_return_impact_z.dropna()),'serve_return_impact_z_std':np.std(make.serve_return_impact_z.dropna()),
'serve_return_net_y':np.mean(make.serve_return_net_y.dropna()),'serve_return_net_y_std':np.std(make.serve_return_net_y.dropna()),
'serve_return_net_z':np.mean(make.serve_return_net_z.dropna()),'serve_return_net_z_std':np.std(make.serve_return_net_z.dropna()),
'serve_return_bounce_x':np.mean(abs(make.serve_return_bounce_x.dropna())),'serve_return_bounce_x_std':np.std(abs(make.serve_return_bounce_x.dropna())),
'serve_return_bounce_y':np.mean(make.serve_return_bounce_y.dropna()),'serve_return_bounce_y_std':np.std(make.serve_return_bounce_y.dropna()),
# 'serve_return_bounce_z':np.mean(make.serve_return_bounce_z.dropna()),'serve_return_bounce_z_std':np.std(make.serve_return_bounce_z.dropna()),
'serve_num':n,'court_side':s,"n":qr,
                                              } )#"direction","court_side","serve_num","make", "win","ev","num",'rally_length'])
                            df = pd.concat([df,new],ignore_index=True) 
    return df  




def scatter(x,y):
    print(np.mean(x),np.mean(y),np.std(x),np.std(y))
    plt.scatter(x,y)
    plt.show()

def sig(A,B):
    print(len(A),len(B))
    t_val, p_val = stats.ttest_ind(list(A),list(B))

    alpha = 0.05
    df = len(A)+len(B)-2

    crit_t = stats.t.ppf(1 - alpha/2, df)

    print("T-value:", t_val)
    print("P-Value:", p_val)
    print("Critical t-value:", crit_t)
    return

def part1():
    aus = load_per_match_data(tournament="Australian")
    fre = load_per_match_data(tournament="French")
    for num in [1,2]:
        split = 13 if num==2 else 14
        df = fre[fre.serve_num==num]
        df2 = aus[aus.serve_num==num]

        def format(A,B):
            
            t_val, p_val = stats.ttest_ind(A, B)
           
            if p_val < 0.01:
                return f'${round(p_val,3)}\\text{{*}}\\text{{*}}$'
            elif p_val < 0.05:
                return f'${round(p_val,3)}\\text{{*}}$'
            return f'${round(p_val,3)}$'
        print(f' &{format(df.make,df2.make)} & {format(df.win.dropna(),df2.win.dropna())} & {format(df.n.dropna().astype(int),df2.n.dropna())} \\\\')


    input()
    for name in ['AO','RG']:
        for num in [1,2]:
            split = 13 if num==2 else 14
            df = fre[fre.serve_num==num]
            if name == 'AO':
                df = aus[aus.serve_num==num]
            def format(n,q):
                if q==0:
                    return f'${round(np.mean(n)*100)}\\pm{round(np.std(n)*100)}$'
                return f'${round(np.mean(n),q)}\\pm{round(np.std(n),q)}$'
            print(f'{name} & {num} & {len(df)//8}&{format(df.make.dropna(),0)} & {format(df.win.dropna(),0)} & {format(df.n.dropna(),0)} \\\\')
    
    # for n in [1,2]:
    #     df = aus[aus.serve_num==n]
    #     df2 = fre[fre.serve_num==n]

    #     # make
    #     A = df.make
    #     B = df2.make
    #     sig(A,B)
    #     print(f"Austra make {n}: {np.mean(A)}, {np.std(A)}")
    #     print(f"French make {n} {np.mean(B)}, {np.std(B)}")

    #      # make
    #     A = df.win
    #     B = df2.win
    #     sig(A,B)
    #     print(f"Austra win {n}: {np.mean(A)}, {np.std(A)}")
    #     print(f"French win {n} {np.mean(B)}, {np.std(B)}")

    #      # French make
    #     A = df2[(df2.serve_return_impact_x)>=13.5].make
    #     B = df2[(df2.serve_return_impact_x)<13.5].make
    #     sig(A,B)
    #     print(f"Far make {n}: {np.mean(A)}, {np.std(A)}")
    #     print(f"Near make  {n}: {np.mean(B)}, {np.std(B)}")

    #      # French make
    #     A = df2[(df2.serve_return_impact_x)>=13.5].win
    #     B = df2[(df2.serve_return_impact_x)<13.5].win
    #     sig(A,B)
    #     print(f"Far win {n}: {np.mean(A)}, {np.std(A)}")
    #     print(f"Near win {n}: {np.mean(B)}, {np.std(B)}")

    
    return

part1()
input()


# part 2 
# df = load_per_match_data(tournament="Australian")
# player_info = {'2019':pd.read_csv('rankings/2019-01-07.csv',index_col='id'),'2020':pd.read_csv('rankings/2020-01-06.csv',index_col='id'),'2021':pd.read_csv('rankings/2021-01-04.csv',index_col='id')}
# ids = pd.read_csv("hawkeye/misc/player_ids.csv",index_col='id').dropna()

# player_data = pd.DataFrame(
#     {'server_rank':[player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]]['rank'][0] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         # 'server_hand':[(1 if player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].hand[0]=='R' else 0) if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'server_two_backhand':[(1 if player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].backhand[0]==2 else 0) if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'server_height':[player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].height[0] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'server_weight':[player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].weight[0] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'server_turned_pro':[player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].turned_pro[0] if row.server_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'server_birthyear':[int(player_info[str(int(row.year))].loc[[row.server_id[3:].lower()]].birthdate[0][:4]) if row.server_id[3:].lower() in player_info[str(int(row.year))].index else 0  for _,row in df.iterrows()],
        
#         'returner_rank':[player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]]['rank'][0] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         # 'returner_hand':[(1 if player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].hand[0]=='R' else 0) if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'returner_two_backhand':[(1 if player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].backhand[0]==2 else 0) if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'returner_height':[player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].height[0] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'returner_weight':[player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].weight[0] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'returner_turned_pro':[player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].turned_pro[0] if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1  for _,row in df.iterrows()],
#         'returner_birthyear':[int(player_info[str(int(row.year))].loc[[row.returner_id[3:].lower()]].birthdate[0][:4]) if row.returner_id[3:].lower() in player_info[str(int(row.year))].index else -1 for _,row in df.iterrows()],}
# )
# import math
# transformed_data = pd.DataFrame(
#     {
#         "diff_in_rank":[row.server_rank-row.returner_rank for _,row in player_data.iterrows()],
#         "exp_rank":[math.exp(row.server_rank-row.returner_rank) for _,row in player_data.iterrows()]
#     }
# )



# X = pd.concat([df,player_data,transformed_data],axis=1).drop(columns=['server_id','returner_id']).replace(np.nan,0)
# print(X)
# input()
# for side in ['DeuceCourt','AdCourt']:
#     for num in [1,2]:
      
#         X1 = X[X.serve_num==num]
#         X1 = X1[X1.court_side==side]
#         y = [w for w in X1.win]
#         X1 = X1[['z_ball_serve_impact', 'serve_return_impact_x', 'serve_return_impact_y_std', 'serve_return_impact_z_std', 'serve_return_net_z_std', 'serve_return_bounce_x_std', 'server_height', 'server_birthyear', 'returner_two_backhand', 'returner_turned_pro', 'diff_in_rank']]
#         # X1=X1.drop(columns=['win','year','make','serve_num','court_side'])
#         # xtrain, xtest, ytrain, ytest = train_test_split(X1, y, test_size =0.2, random_state = 0)
#         # baseline_model = LinearRegression()
#         # c_matrix = X1.corr()
#         # # print(c_matrix)
#         # sfs = SFS(
#         #     baseline_model, 
#         #     forward=False, 
#         #     floating=False, 
#         #     scoring="neg_root_mean_squared_error", 
#         #     cv=5,
#         #     # verbose=2, # full reporting
#         # )
#         # # Perform forward selection on the training set
#         # sfs.fit(xtrain, ytrain)
#         # print(sfs.subsets_)

#         # best = min([abs(sfs.subsets_[num_features]['avg_score']) for num_features in sfs.subsets_.keys()])
#         # for num_features in sfs.subsets_.keys():
#         #     if abs(sfs.subsets_[num_features]['avg_score'])==best:
#         #         feature_names = sfs.subsets_[num_features]['feature_names']
#         #         print(feature_names)

#         # input()
        


     
#         X1 = sm.add_constant(X1, prepend=False)
#         mod = sm.OLS(y,X1)
#         res = mod.fit()
#         print(res.summary())

#         input()


    
# # df2 = load_per_match_data(tournament="French")

# # # print(np.mean(df.diff_speeds),np.std(df.diff_speeds))
# # # input()
# # # df = df[df.court_side=="DeuceCourt"]
# # # print(len(df))
# # print(df)
# # df3 = df[df.serve_num==1]
# # df4 = df2[df2.serve_num==1]

# # #cite 
# # A = df3
# # B = df4
# # t_val, p_val = stats.ttest_ind(A.spin.dropna(), B.spin.dropna())

# # alpha = 0.05
# # df = len(A)+len(B)-2

# # crit_t = stats.t.ppf(1 - alpha/2, df)

# # print("T-value:", t_val)
# # print("P-Value:", p_val)
# # print("Critical t-value:", crit_t)

# # print('T-test Result:')
# # if np.abs(t_val) >crit_t:
# #     print('Significant difference found.')
# # else:
# #     print('No significant difference.')

# # print('P-test Result:')
# # if p_val >alpha:
# #     print('Fail to reject H0. No strong evidence of difference.')
# # else:
# #     print('Reject H0. Significant difference found.')


# # print(np.mean(A.spin),np.std(A.spin))
# # print(np.mean(B.spin),np.std(B.spin))
# # input()



# # #cite 
# # A = df3
# # B = df2
# # t_val, p_val = stats.ttest_ind(A.make, B.make)

# # alpha = 0.05
# # df = len(A)+len(B)-2

# # crit_t = stats.t.ppf(1 - alpha/2, df)

# # print("T-value:", t_val)
# # print("P-Value:", p_val)
# # print("Critical t-value:", crit_t)

# # print('T-test Result:')
# # if np.abs(t_val) >crit_t:
# #     print('Significant difference found.')
# # else:
# #     print('No significant difference.')

# # print('P-test Result:')
# # if p_val >alpha:
# #     print('Fail to reject H0. No strong evidence of difference.')
# # else:
# #     print('Reject H0. Significant difference found.')

# # print(np.mean(A.make),np.std(A.make))
# # print(np.mean(B.make),np.std(B.make))
        

# df = load_per_match_data(tournament="Australian")
# # df = df[df.court_side=="DeuceCourt"]
# df2 = load_per_match_data(tournament="French")
# df = df[df.serve_num==1]
# df2 = df2[df2.serve_num==1]


# # print(len(df))
# # print(df)
# # df2 = df[df.serve_num==2]
# # df3 = df[df.serve_num==1]
# A = df.rally_length>=4
# B= df2.rally_length>=4


# #cite 
# # A = df3
# # B = df2
# t_val, p_val = stats.ttest_ind(A, B)

# alpha = 0.05
# df = len(A)+len(B)-2

# crit_t = stats.t.ppf(1 - alpha/2, df)

# print("T-value:", t_val)
# print("P-Value:", p_val)
# print("Critical t-value:", crit_t)

# print('T-test Result:')
# if np.abs(t_val) >crit_t:
#     print('Significant difference found.')
# else:
#     print('No significant difference.')

# print('P-test Result:')
# if p_val >alpha:
#     print('Fail to reject H0. No strong evidence of difference.')
# else:
#     print('Reject H0. Significant difference found.')

# print(np.mean(A),np.std(A))
# print(np.mean(B),np.std(B))
