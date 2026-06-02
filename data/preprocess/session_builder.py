from core.utils.comm import Utils
class SessionBuilder:
    def __init__(self):
        pass

    def build_session(self, session,session_frame):

        session_node=session_frame.iloc[-1]
        session_prev=session_frame.iloc[-2]

        s_open=f"{session}_open"
        s_close=f"{session}_close"
        s_high=f"{session}_high"
        s_low=f"{session}_low"
        s_range=f"{session}_range"
        s_direction_label=f"{session}_direction_label"
        s_direction=f"{session}_direction"
        s_efficiency=f"{session}_efficiency"

        session_range_ref_prev=session_prev[s_range]

        session_range_ref_prev=Utils.fmt_num(session_range_ref_prev)

         

        s_open=session_node[s_open]
        s_close=session_node[s_close]
        s_high=session_node[s_high]
        s_low=session_node[s_low]
        s_range=session_node[s_range]
        s_direction_label=session_node[s_direction_label]
        s_direction=session_node[s_direction]  
        s_efficiency=session_node[s_efficiency] 

        s_session_cn = "亚洲" if session == "Asia" else "欧洲" if session == "Europe" else "美洲"

       

        s_ref_range=f"{session}_range"
        session_frame=session_frame.iloc[:-1]
        s_ref_range_p80=session_frame[s_ref_range].quantile(0.8)
        s_ref_range_p60=session_frame[s_ref_range].quantile(0.6)

        session_range_ref_avg=session_frame[s_ref_range].mean()



        s_efficiency=Utils.fmt_num(s_efficiency,1)
        s_open=Utils.fmt_num(s_open)
        s_close=Utils.fmt_num(s_close)
        s_high=Utils.fmt_num(s_high)
        s_low=Utils.fmt_num(s_low)
        s_range=Utils.fmt_num(s_range)
        s_direction=Utils.fmt_num(s_direction)

        s_ref_range_p60=Utils.fmt_num(s_ref_range_p60)
        s_ref_range_p80=Utils.fmt_num(s_ref_range_p80)
        session_range_ref_avg=Utils.fmt_num(session_range_ref_avg)

        s_direction_label=Utils.color_text("涨","green") if s_direction_label.upper()=="UP" else Utils.color_text("跌","red")

        session_avg=s_high+s_low
        session_avg=session_avg/2

        session_avg=Utils.fmt_num(session_avg)

        session_range_ref_p60=s_ref_range_p60
        session_range_ref_p80=s_ref_range_p80
        #,F:{s_efficiency}
        s_session=f"{s_session_cn},H:{s_high},L:{s_low},O:{s_open},C:{s_close},均价:{session_avg},波幅:{s_range},昨日:{session_range_ref_prev},均值:{session_range_ref_avg},参考:{s_ref_range_p80},状态:{s_direction_label},D:{s_direction},剩余:{max(0,s_ref_range_p80-s_range)}"


        return {'session_avg':session_avg,'session_high':s_high,'session_low':s_low,'session_range':s_range,'session_range_ref_prev':session_range_ref_prev,'session_range_ref_avg':session_range_ref_avg,'session_range_ref_p60':session_range_ref_p60,'session_range_ref_p80':session_range_ref_p80},s_session



    def calc_current_session_state(self,df):
        
        session_name= df['session'].iloc[-1]
        date= df['date'].iloc[-1]

        df_session = df.groupby(['date', 'session']).agg({
                  'open': 'first',
        'close': 'last',
        'high': 'max',
        'low': 'min'
        }).reset_index()

        df_session['range'] = df_session['high'] - df_session['low']

        df_session['direction'] = df_session['close'] - df_session['open']
        df_session['efficiency'] = (
            abs(df_session['direction']) / df_session['range']
        ).fillna(0)

        df_session['direction_label'] = df_session['direction'].apply(
        lambda x: 'UP' if x > 0 else ('DOWN' if x < 0 else 'FLAT'))

        df_pivot_frame = df_session.pivot(index='date', columns='session')

        df_pivot_frame.columns = [
            f"{col[1]}_{col[0]}" for col in df_pivot_frame.columns
        ]

        df_pivot_frame['total_range'] = df_pivot_frame[['Asia_range','Europe_range','US_range']].sum(axis=1, skipna=True)



        filtered_session = df[(df["session"] == session_name)]

        session_h1_range=filtered_session["range"].quantile(0.9)
        session_h1_range_max=filtered_session["range"].quantile(0.98)

        return {
           
            "session_frame":df_pivot_frame,
            "session_h1_range":session_h1_range,
            "session_h1_range_max":session_h1_range,
            "session":session_name,
        }


    def build_blocks(self, df,min_hours=1, max_hours=3):

        blocks = []

        df = df.sort_values("datetime").reset_index(drop=True)
        df["hour"] = df["datetime"].dt.hour

        i = 0

        while i < len(df) - 1:

            start = i
            direction = None

            high = df.loc[i, "high"]
            low = df.loc[i, "low"]

            j = i + 1

            while j < len(df):

                curr = df.loc[j]
                prev = df.loc[j - 1]

                # 确定方向
                if direction is None:
                    direction = (
                        "up"
                        if curr["close"] >= df.loc[start, "open"]
                        else "down"
                    )

                # 更新区间高低点
                high = max(high, curr["high"])
                low = min(low, curr["low"])

                hours = j - start + 1

                # 前一根实体范围
                eff_low = min(prev["open"], prev["close"])
                eff_high = max(prev["open"], prev["close"])

                # 反向破坏
                if direction == "up" and curr["close"] < eff_low:
                    break

                if direction == "down" and curr["close"] > eff_high:
                    break

                # 达到最大小时数
                if hours >= max_hours:
                    break

                j += 1

            block_hours = j - start + 1

            if block_hours >= min_hours:

                sub = df.iloc[start:j + 1]

                extension = high - low

                block = {
                    "direction": direction,

                    "session": Utils.get_session(sub.iloc[-1]["hour"]),
                    "date": sub.iloc[-1]["date"],

                    # block 开收盘
                    "open": float(sub.iloc[0]["open"]),
                    "close": float(sub.iloc[-1]["close"]),

                    # block 高低点
                    "high": float(high),
                    "low": float(low),

                    # block 范围
                    "extension": round(extension, 2),

                    # block 时长
                    "hours": block_hours,
                }

                blocks.append(block)

            i = j

        return blocks