import pandas as pd
import glob
import numpy as np
from sklearn.linear_model import LogisticRegression
from scipy import stats
import numpy as np
import matplotlib.pyplot as plt

def load_aggregate_data(tournament,year,tour,side,serve_num,direction,server_hand,returner_hand):
    situation_columns = ['serve_num','is_tiebreak','point_num','game_num','set_num','server_id','returner_id','court_side','point_winner_id','player1','player2','server_score','p1_cum_games','p1_cum_sets','returner_score','p2_cum_games','p2_cum_sets']
    in_point_columns = ['server_id','returner_id','court_side','point_winner_id',"serve_dir","serve_num",'point_end_type','serve_speed_kph','spin_rpm','x_ball_serve_impact','y_ball_serve_impact','z_ball_serve_impact','x_net_serve','y_net_serve','z_net_serve','x_serve_bounce','y_serve_bounce','z_serve_bounce','serve_return_impact_x','serve_return_impact_y','serve_return_impact_z','serve_return_net_x','serve_return_net_y','serve_return_net_z','serve_return_bounce_x','serve_return_bounce_y','serve_return_bounce_z']
    columns = list(set(in_point_columns + ['rally_length'] + situation_columns))
    files =  glob.glob(f'hawkeye/play_by_play/{tour}_australian_open_{year}*')
    if tournament.lower().strip() == "french":
        files = glob.glob(f'hawkeye/play_by_play/{tour}_roland_garros_{year}*S*')

    df = pd.DataFrame(columns=columns)
    ids = pd.read_csv("hawkeye/misc/player_ids.csv",index_col='id').dropna()
    print(f"Reading {len(files)} files...")
    for file in files:
        try:
            temp = pd.read_csv(file,usecols=columns)
        except:
            print(file)
            continue
        server = temp.server_id.dropna().astype(int).astype(str).to_list()[0] if tournament.lower().strip()=="french" else temp.server_id.dropna().to_list()[0]
        returner =  temp.returner_id.dropna().astype(int).astype(str).to_list()[0] if tournament.lower().strip()=="french" else temp.returner_id.dropna().to_list()[0]
        curr_year = int(file[39:43]) if tournament.lower().strip()=='french' else int(file[41:45]) 
        temp = pd.concat([temp,pd.DataFrame({"year":[curr_year for i in range(len(temp))]})],axis=1)
        if server_hand.lower()=='all' or (ids.loc[server].player_handedness==server_hand and ids.loc[returner].player_handedness==returner_hand):
            df = pd.concat([df,temp],ignore_index=True)
    print(f"Read {len(df)} entries...")

    if side.lower().strip()!="all":
        df = df[df.court_side==side]
    print(f" {side} entries...: {len(df)}")
    if str(serve_num).lower().strip()!="all":
        df = df[df.serve_num==serve_num]
    print(f" {serve_num} serve entries...: {len(df)}")
    if direction.lower().strip()!="all":
        df = df[df.serve_dir==direction]
    print(f" {direction} direction entries...: {len(df)} from {q} files")
    return df

    
def query(stat="", tournament="australian",year="20",tour="atp",side="DeuceCourt",serve_num="all",direction="all",server_hand="right-handed",returner_hand="right-handed"):
    df = load_aggregate_data(tournament,year,tour,side,serve_num,direction,server_hand,returner_hand)
    if stat.lower().strip()=="make":
        return(make(df))
    if stat.lower().strip()=="made":
        return(made(df))
    else: return df


def make(df):
    made_serves = df[df['point_end_type']!='Faulty Serve'] 
    made_serves = made_serves[made_serves.point_end_type!='DoubleFault'] 
    return(len(made_serves)/len(df))

def made(df):
    made_serves = df[df['point_end_type']!='Faulty Serve'] 
    made_serves = made_serves[made_serves.point_end_type!='DoubleFault'] 
    return made_serves

def heatmap(x,y,bins=25,title='Frequency Heatmap of Australian Open 1st Serve Return Impact Locations'):
    map, xedges, yedges = np.histogram2d(x, y, bins=bins,range=[[0,20],[-8,8]])
    extent = [xedges[0], xedges[-1], yedges[0], yedges[-1]]

    plt.clf()
    plt.text(x=10,y=7,s=f"n={len(x)}, bins={bins}x{bins}",horizontalalignment='center')

    plt.axhline(y=8.23/2,xmin=0,xmax=23.77/2/20).set(color="Black",label='Test')
    plt.axhline(y=0,xmin=0,xmax=6.4/20).set(color="Black")
    plt.axhline(y=-8.23/2,xmin=0,xmax=23.77/2/20).set(color="Black")
    plt.axvline(x=23.77/2,ymin=1-7.9/2/16,ymax=7.9/2/16).set(color="Black")
    plt.axvline(x=6.4,ymin=1-7.9/2/16,ymax=7.9/2/16).set(color="Black")
    plt.axvline(x=0.2,ymin=1-(7.9/2/16-0.91/16) ,ymax=(7.9/2/16-0.91/16)).set(linestyle='-.',linewidth='3',color='Grey')
    plt.imshow(map.T, extent=extent, origin='lower').set_cmap('Reds')
    plt.colorbar()
    plt.text(x=7.2,y=2,s="Deuce Court")
    plt.text(x=7.3,y=-2,s="Ad Court")
    plt.text(x=0.3,y=1,s="Net",rotation=-90)
    plt.text(x=0.3,y=-1.5,s="Net",rotation=-90)
    plt.title(title)
    plt.xlabel("Serve Impact X (m)")
    plt.ylabel("Serve Impact Y (m)")
   
    plt.show()

def heatmap2(x,y,cutoff,bins=50,title='Frequency Heatmap of Australian Open 1st Serve Return Impact Locations'):
    map, xedges, yedges = np.histogram2d(x, y, bins=bins,range=[[0,20],[0,2.5]])
    extent = [xedges[0], xedges[-1], yedges[0], yedges[-1]]

    plt.clf()
   
    plt.axvline(x=0.05,ymin=0 ,ymax=(1.07/2.5)).set(linestyle='-.',linewidth='3',color='Grey')
    plt.axvline(x=6.4,ymin=0 ,ymax=0.1).set(color='black')
    plt.axvline(x=23.77/2,ymin=0 ,ymax=0.1).set(color='black')

    plt.imshow(map.T, extent=extent, origin='lower',aspect='auto').set_cmap('Reds')
    plt.colorbar()
    plt.text(x=10,y=7,s=f"n={len(x)}, bins={bins}",horizontalalignment='center')
    plt.text(x=0.3,y=.3,s="Net")
    plt.text(x=5.6,y=.3,s="Service Line")
    plt.text(x=23.77/2.3+.3,y=0.3,s="Baseline")
    # plt.text(x=0.3,y=1,s="Net",rotation=-90)
    # plt.text(x=0.3,y=-1.5,s="Net",rotation=-90)
    plt.title(title)
    plt.xlabel("Serve Impact X (m)")
    plt.ylabel("Serve Impact Z (m)")
    plt.show()

def scatter(x,y):
    print(np.mean(x),np.mean(y),np.std(x),np.std(y))
    plt.scatter(x,y)
    plt.show()


def speed(s):
    return float(s.split(' ')[0])


def serve_return_impact_heatmap(df,serve_num,title='title'):
    df = df[df.serve_num==serve_num]
    df = df[df.point_end_type!='Faulty Serve']
    df = df[df.point_end_type!='DoubleFault']
    # df = df[df.point_winner_id==df.server_id]
    x = abs(df.serve_return_impact_x.dropna())
    y = df.serve_return_impact_y.dropna()
    print(f"num_serves: {len(x)}")
    # print(list(x[:100]),np.mean(x))
    # input()
    heatmap(x,y,title=title)

def side_ways_heatmap(df,serve_num,title='title'):
    df = df[df.serve_num==serve_num]
    df = df[df.point_end_type!='Faulty Serve']
    df = df[df.point_end_type!='DoubleFault']
    df = df[df.court_side=='DeuceCourt']
    df = df[df.serve_dir=='T']
    x = abs(df.serve_return_impact_x.dropna())
    y = df.serve_return_impact_z.dropna()
    print(f"num_serves: {len(x)}")
    # print(df.serve_return_impact_x.dropna()[df.serve_return_impact_x.dropna()>13])
    # print(df.serve_return_impact_y)
    print(np.mean(df.serve_return_impact_z.dropna()[df.serve_return_impact_x.dropna()>13]),np.std(df.serve_return_impact_z.dropna()[df.serve_return_impact_x.dropna()>13]))
    print(np.mean(df.serve_return_impact_z.dropna()[df.serve_return_impact_x.dropna()<=13]),np.std(df.serve_return_impact_z.dropna()[df.serve_return_impact_x.dropna()<=13]))
    t_val, p_val = stats.ttest_ind(df.serve_return_impact_z.dropna()[df.serve_return_impact_x.dropna()>13],df.serve_return_impact_z.dropna()[df.serve_return_impact_x.dropna()<=13] )
    # print(list(x[:100]),np.mean(x))
    # input()
    print(round(p_val,3))
    heatmap2(x,y,13,title=title)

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


def part1():
    aus = query(tournament="Australian")
    aus.serve_return_impact_x = abs(aus.serve_return_impact_x)
   
    # serve_return_impact_heatmap(aus,1,title="Frequency Heatmap of Australian Open 1st Serve Return Impact Locations")
    # serve_return_impact_heatmap(aus,2,title="Frequency Heatmap of Australian Open 2nd Serve Return Impact Locations")
    aus = aus[aus.point_end_type!='Faulty Serve']
    aus = aus[aus.point_end_type!='DoubleFault']
    aus.serve_return_impact_x = abs(aus.serve_return_impact_x)

    fre = query(tournament="French")
    fre.serve_return_impact_x = abs(fre.serve_return_impact_x)
    fre = fre[fre.point_end_type!='Faulty Serve']
    fre = fre[fre.point_end_type!='DoubleFault']
   
    # serve_return_impact_heatmap(fre,1,title="Frequency Heatmap of Roland Garros 1st Serve Return Impact Locations")
    # serve_return_impact_heatmap(fre,2,title="Frequency Heatmap of Roland Garros 2nd Serve Return Impact Locations")
    # side_ways_heatmap(aus,2,title='Frequency Heatmap of Australian Open 2nd Serve T Return Impact Locations')
    # side_ways_heatmap(aus,1,title='Frequency Heatmap of Australian Open 1st Serve T Return Impact Locations')

    side_ways_heatmap(fre,2,title='Frequency Heatmap of Roland Garros 1st Serve T Return Impact Locations')

    # side_ways_heatmap(fre,2,title='Frequency Heatmap of Roland Garros 2nd Serve T Return Impact Locations')

    input()

   

    for name in ['RG Near', 'RG Far']:
        for num in [1,2]:
            split = 13 if num==2 else 14
            df = fre[fre.serve_num==num]
            df = df.dropna(subset="server_id")
            df = df[df.serve_return_impact_x>split] if name=='RG Far' else df[df.serve_return_impact_x<=split]
            
            make = df[df['point_end_type']!='Faulty Serve']
            make = make[make['point_end_type']!="DoubleFault"].reset_index()
           
            win = make[make['point_winner_id'].astype(int).astype(str)==make['server_id'].astype(int).astype(str)]
            
            
            neutral = make[(make['rally_length'].astype(int)>=4)|((make['rally_length'].astype(int)<4) & (make.point_winner_id!=make.server_id))]
            # print(neutral[['rally_length','point_winner_id','server_id']])
            m = 0 if len(df)==0 else len(make)/len(df)
            w = 0 if len(make)==0 else len(win)/len(make)
            e = 0 if len(make)==0 else len(win)/len(df)
            qr =0 if len(make)==0 else 1-len(neutral)/len(make)
            def format(n,q):
                if q==0:
                    return f'${round((n)*100)}$'
                return f'${round(np.mean(n),q)}\\pm{round(np.std(n),q)}$'
            print(f'{name} & {num} & {len(df)}&{format(m,0)} & {format(w,0)} & {format(qr,0)} \\\\')
    input()
 # for name in ['AO','RG']:
    for num in [1,2]:
        split = 13 if num==2 else 14
        df = fre[fre.serve_num==num]
        df = df[df.serve_return_impact_x<=split]
        df2 = fre[fre.serve_num==num]
        df2 = df2[df2.serve_return_impact_x>split] 

        speeds = list(map(speed,df.serve_speed_kph.dropna()))
        speeds2 =list(map(speed,df2.serve_speed_kph.dropna()))
        def format(A,B):
            
            t_val, p_val = stats.ttest_ind(A, B)
           
            if p_val < 0.01:
                return f'${round(p_val,3)}\\text{{*}}\\text{{*}}$'
            elif p_val < 0.05:
                return f'${round(p_val,3)}\\text{{*}}$'
            return f'${round(p_val,3)}$'
        print(f'& {num} &{format(speeds,speeds2)} & {format(df.spin_rpm.dropna(),df2.spin_rpm.dropna())} & {format(df.rally_length.dropna().astype(int),df2.rally_length.dropna().astype(int))} \\\\')

    input()
    # for name in ['AO','RG']:
    for num in [1,2]:
        split = 13 if num==2 else 14
        df = fre[fre.serve_num==num]
        df2 = aus[aus.serve_num==num]

        speeds = list(map(speed,df.serve_speed_kph.dropna()))
        speeds2 =list(map(speed,df2.serve_speed_kph.dropna()))
        def format(A,B):
            
            t_val, p_val = stats.ttest_ind(A, B)
           
            if p_val < 0.01:
                return f'${round(p_val,3)}\\text{{*}}\\text{{*}}$'
            elif p_val < 0.05:
                return f'${round(p_val,3)}\\text{{*}}$'
            return f'${round(p_val,3)}$'
        print(f'AO vs RG & {num} &{format(speeds,speeds2)} & {format(df.spin_rpm.dropna(),df2.spin_rpm.dropna())} & {format(df.rally_length.dropna().astype(int),df2.rally_length.dropna().astype(int))} \\\\')

    input()

    for name in ['AO','RG']:
        for num in [1,2]:
            split = 13 if num==2 else 14
            df = fre[fre.serve_num==num]
            if name == 'AO':
                df = aus[aus.serve_num==num]

            speeds = list(map(speed,df.serve_speed_kph.dropna()))
            def format(n,q):
                if q==0:
                    return f'${round(np.mean(n))}\\pm{round(np.std(n))}$'
                return f'${round(np.mean(n),q)}\\pm{round(np.std(n),q)}$'
            print(f'{name} & {num} & {len(df)}&{format(speeds,0)} & {format(df.spin_rpm,0)} & {format(df.rally_length.dropna(),2)} \\\\')

    for name in ['RG Near', 'RG Far']:
        for num in [1,2]:
            split = 13 if num==2 else 14
            df = fre[fre.serve_num==num]
            df = df[df.serve_return_impact_x>split] if name=='RG Far' else df[df.serve_return_impact_x<=split]

            speeds = list(map(speed,df.serve_speed_kph.dropna()))
            def format(n,q):
                if q==0:
                    return f'${round(np.mean(n))}\\pm{round(np.std(n))}$'
                return f'${round(np.mean(n),q)}\\pm{round(np.std(n),q)}$'
            print(f'{name} & {num} & {len(df)}&{format(speeds,0)} & {format(df.spin_rpm,0)} & {format(df.rally_length.dropna(),2)}  \\\\')
                  
   
                  
    input()
    for n in [1,2]:
        #Comp speed
        split = 13 if n==2 else 14

        df = aus[aus.serve_num==n]
        df2 = fre[fre.serve_num==n]
        A = list(map(speed,df.serve_speed_kph.dropna()))
        B = list(map(speed,df2.serve_speed_kph.dropna()))
        sig(A,B)
        print(f"Austra speed {n}: {np.mean(A)}, {np.std(A)}")
        print(f"French speed {n} {np.mean(B)}, {np.std(B)}")

        #Comp spin
        A = df.spin_rpm.dropna()
        B = df2.spin_rpm.dropna()
        sig(A,B)
        print(f"Aus spin {n}: {np.mean(A)}, {np.std(A)}")
        print(f"FRen spin {n}: {np.mean(B)}, {np.std(B)}")

        #Comp rally
        A = df.rally_length.dropna()
        B = df2.rally_length.dropna()
        sig(A,B)
        print(f"Aus rally {n}: {np.mean(A)}, {np.std(A)}")
        print(f"FRen rally {n}: {np.mean(B)}, {np.std(B)}")
        

        # French speed
        A = list(map(speed,df2[(df2.serve_return_impact_x)>=split].serve_speed_kph.dropna()))
        B = list(map(speed,df2[(df2.serve_return_impact_x)<split].serve_speed_kph.dropna()))
        sig(A,B)
        print(f"Far Serve Speeds {n}: {np.mean(A)}, {np.std(A)}")
        print(f"Near Serve Speeds {n}: {np.mean(B)}, {np.std(B)}")

        # French spin
        A = df2[(df2.serve_return_impact_x)>=split].spin_rpm.dropna()
        B = df2[(df2.serve_return_impact_x)<split].spin_rpm.dropna()
        sig(A,B)
        print(f"Far Serve Spin {n}: {np.mean(A)}, {np.std(A)}")
        print(f"Near Serve Spin {n}: {np.mean(B)}, {np.std(B)}")

        # French rally
        A = df2[(df2.serve_return_impact_x)>=split].rally_length.dropna()
        B = df2[(df2.serve_return_impact_x)<split].rally_length.dropna()
        sig(A,B)
        print(f"Far Serve rally {n}: {np.mean(A)}, {np.std(A)}")
        print(f"Near Serve rally {n}: {np.mean(B)}, {np.std(B)}")


        far = df2[(df2.serve_return_impact_x)>=split]
        near = df2[(df2.serve_return_impact_x)<split]
                            
        win_far = far[far['point_winner_id']==far['server_id']]
        win_near = near[near['point_winner_id']==near['server_id']]
        print(len(win_far)/len(far))
        print(len(win_near)/len(near))

    
    return


part1()

input()

# df = pd.read_csv("Australian")
# def format(n,q):
#     if q==0:
#         return f'${round((n)*100)}$'
#     return f'${round(np.mean(n),q)}%$'
