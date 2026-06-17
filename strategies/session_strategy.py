from wcwidth import wcswidth
from core.utils.comm import Utils
from core.statistics.quantile import Quantile
from data.preprocess.session_builder import SessionBuilder
from data.preprocess.risk_ladder import RiskLadder

from ansi2html import Ansi2HTMLConverter
from data.mail.tencent import TencentMail
from datetime import datetime
import pandas as pd

import random

MAX_DAILY_OFFSET_LIMIT = 30
MAX_WEEKLY_OFFSET_LIMIT = 80
MAX_HV_W=200
MAX_HV_LIMIT=150
FIB_GODENG_RATIO=0.382

NEWS_TYPES={"N0":["无重要数据"],
    "N1":["ADP","JOLTS","初请失业金"],
    "N2":["NFP","CPI","PPI","FOMC","央行决议","地缘事件","非农就业数据","重要讲话"]}

NEWS_TYPE="N2"

class SessionStrategy:
    def __init__(self):
        self.last_mail_time=None
      

        pass

    def run(self, df_h1,df_d1,df_w1,pos):
        self.df_h1 = df_h1
        self.df_d1 = df_d1
        self.df_w1 = df_w1
        self.positions=pos
        self.output()

    def output(self):

        self.info_lines=[]
        self.need_mail=False
        self.need_mail_tag="行情预览"

        local_time=Utils.get_market_times()

        bj=local_time.get("bj")
        ny=local_time.get("ny")
        ld=local_time.get("ld")
        header = f"XAU/USD Real-Time Monitoring Dashboard [北京:{bj},纽约:{ny},伦敦:{ld}]"
  
        
        separator="=" * wcswidth(header)

        print(separator)
        self.info_lines.append(separator)

        print(header)
        self.info_lines.append(header)

        print(separator)
        self.info_lines.append(separator)


        sb = SessionBuilder()
        blocks = sb.build_blocks(self.df_h1)
        session_state=sb.calc_session_state(self.df_h1)

        session_name=session_state["session"]
        session_frame=session_state["session_frame"]
        last_close=self.df_h1['close'].iloc[-1]
        

        #print(session_frame[["Asia_range","Europe_range","US_range","Asia_direction_label","Europe_direction_label","US_direction_label","total_range"]])
        #"Asia_vol_code","Europe_vol_code","US_vol_code",

        session_data,session_desc=sb.build_session(session_name,session_frame)

        #print(session_data)

       


        self.display_line("时区信息",session_desc)

        if session_name=="Europe":
            _,asia_session=sb.build_session("Asia",session_frame)
            self.display_line("",asia_session)

        if session_name=="US":
            _,asia_session=sb.build_session('Asia',session_frame)
            _,europe_session=sb.build_session('Europe',session_frame)
            self.display_line("",asia_session)
            self.display_line("",europe_session)


            
        s_range_filed=f"{session_name}_range"

        session_prev=session_frame.iloc[-2]
        session_last=session_frame.iloc[-1]

        ref_range_session_prev=session_prev["total_range"]

     
        ref_range_session_completion=session_last["total_range"]
        ref_range_session_avg=session_frame["total_range"].mean()
        ref_range_session_total=session_frame["total_range"].quantile(0.7)

        ref_range_session_completion=Utils.fmt_num(ref_range_session_completion)
        ref_range_session_total=Utils.fmt_num(ref_range_session_total) 
        ref_range_session_avg=Utils.fmt_num(ref_range_session_avg) 
        ref_range_session_prev=Utils.fmt_num(ref_range_session_prev)

        ref_range_session_val=ref_range_session_total+ref_range_session_prev+ref_range_session_avg
        ref_range_session_val=ref_range_session_val/3
        ref_range_session_val=Utils.fmt_num(ref_range_session_val)


        session_completion=f"全时:{ref_range_session_completion},均值:{ref_range_session_avg},参考:{ref_range_session_val},昨日:{ref_range_session_prev},分位点:P70,剩余:{max(0,ref_range_session_val-ref_range_session_completion)}"
        self.display_line("",session_completion)



        block1=blocks[-2]
        block2=blocks[-1]

        block1_l=block1['low']
        block1_h=block1['high']
        block1_o=block1['open']
        block1_c=block1['close']


        block1_r=block1['extension']
        block1_d=block1['direction']

        block1_o=Utils.fmt_num(block1_o)
        block1_c=Utils.fmt_num(block1_c)
        
        block1_l=Utils.fmt_num(block1_l)
        block1_h=Utils.fmt_num(block1_h)
        block1_r=Utils.fmt_num(block1_r)
        block1_t=block1['hours']


        block2_l=block2['low']
        block2_h=block2['high']

        block2_o=block2['open']
        block2_c=block2['close']


        block2_r=block2['extension']
        block2_d=block2['direction']

        block2_o=Utils.fmt_num(block2_o)
        block2_c=Utils.fmt_num(block2_c)

        block2_l=Utils.fmt_num(block2_l)
        block2_h=Utils.fmt_num(block2_h)
        block2_r=Utils.fmt_num(block2_r)
        block2_t=block2['hours']
        print("\n")
        self.info_lines.append("\n")

        
 
        block1_dir=Utils.color_text("涨","green") if block1_d.upper()=="UP" else Utils.color_text("跌","red")
        block2_dir=Utils.color_text("涨","green") if block2_d.upper()=="UP" else Utils.color_text("跌","red")

        

        self.display_line("波段信息",f"Block#1,L:{block1_l},H:{block1_h},O:{block1_o},C:{block1_c},R:{block1_r},T:{block1_t},D:{block1_dir}")
        self.display_line("       ",f"Block#2,L:{block2_l},H:{block2_h},O:{block2_o},C:{block2_c},R:{block2_r},T:{block2_t},D:{block2_dir}")


        cur_low=max(block1_l,block2_l)
        cur_high=min(block1_h,block2_h)

        self.display_line("       ",f"Block#3,L:{cur_low},H:{cur_high},R:{cur_high-cur_low}")


        session_h1_range=session_state["session_h1_range"]
        session_h1_range=Utils.fmt_num(session_h1_range)

        session_range=session_data["session_range"]

        next_upper_bound=cur_low+session_h1_range
        next_lower_bound=cur_high-session_h1_range

        next_upper_bound=Utils.fmt_num(next_upper_bound)
        next_lower_bound=Utils.fmt_num(next_lower_bound)

        print("\n")
        self.info_lines.append("\n")

        wave_alert=f"波段:{next_lower_bound} - {next_upper_bound},理由:波段循环交替,波幅:{next_upper_bound-next_lower_bound},参考:{session_h1_range}"

        

        if Utils.is_within_range_ex(last_close,next_lower_bound):
            # self.need_mail=True
            # self.need_mail_tag="波段循环"
            wave_alert=Utils.color_text(wave_alert,"green")

        if Utils.is_within_range_ex(last_close,next_upper_bound):
            # self.need_mail=True
            # self.need_mail_tag="波段循环"
            wave_alert=Utils.color_text(wave_alert,"red")

        self.display_line("决策参考",wave_alert)
      

        

       
        session_high=session_data["session_high"]
        session_low=session_data["session_low"]

        session_range_ref_p60=session_data["session_range_ref_p60"]
        session_range_ref_p80=session_data["session_range_ref_p80"]
        session_range_ref_avg=session_data["session_range_ref_avg"]



       


        price_mid_d1 = self.df_d1['mid'].iloc[-1]
        price_avg_d1 = self.df_d1['avg'].iloc[-1]
        price_avg_d2 = self.df_d1['avg'].iloc[-2]
        price_avg_d3 = self.df_d1['avg'].iloc[-3]
        price_avg_d4 = self.df_d1['avg'].iloc[-4]
        price_avg_d5 = self.df_d1['avg'].iloc[-5]

        price_avg_d1=Utils.fmt_num(price_avg_d1)
        price_avg_d2=Utils.fmt_num(price_avg_d2)
        price_avg_d3=Utils.fmt_num(price_avg_d3) 
        price_avg_d4=Utils.fmt_num(price_avg_d4) 
        price_avg_d5=Utils.fmt_num(price_avg_d5) 

        
        d1_mid_p50=self.df_d1["mid"].quantile(0.5)
        MAX_DAILY_OFFSET_LIMIT=Utils.fmt_num(d1_mid_p50)

        # d1_fib_point=MAX_DAILY_OFFSET_LIMIT*FIB_GODENG_RATIO
        # d1_fib_point=Utils.fmt_num(d1_fib_point)


        d_space_p=MAX_DAILY_OFFSET_LIMIT*FIB_GODENG_RATIO
        d_space_p=Utils.fmt_num(d_space_p)

        d_space_a=price_avg_d1-d_space_p
        d_space_a=Utils.fmt_num(d_space_a)

        d_space_b=price_avg_d1+d_space_p
        d_space_b=Utils.fmt_num(d_space_b)
        
        threshold=5

        d_space_l=d_space_a+threshold
        d_space_h=d_space_b-threshold

        alert_d1=f"日线:{d_space_a} - {d_space_l},理由:日线均值回归,{d_space_h} - {d_space_b},浮动:{d_space_p}"

        #if d_space_a<last_close<d_space_l:
        if Utils.is_within_range_ex(last_close,d_space_a):
            # self.need_mail=True
            # self.need_mail_tag="日线均值回归"
            alert_d1=Utils.color_text(alert_d1,"green")
     
        #if d_space_h<last_close<d_space_b:
        if Utils.is_within_range_ex(last_close,d_space_b):
            # self.need_mail=True
            # self.need_mail_tag="日线均值回归"
            alert_d1=Utils.color_text(alert_d1,"red")


        self.display_line("",alert_d1)

        pressure_time_alart="压力时间:23:30 - 24:00"
        TRADE_ACTION="时区/偏离/回归/中继突破"
        TRADE_ACTION=Utils.color_text(TRADE_ACTION,"green")

        if session_range>=session_range_ref_avg:   
            TRADE_ACTION="波段/偏离/回归/中继突破"
            TRADE_ACTION=Utils.color_text(TRADE_ACTION,"red")
            
        self.display_line("",f"模式:{TRADE_ACTION},{pressure_time_alart}")

        print("\n")
        self.info_lines.append("\n")


        p1=price_avg_d1-MAX_DAILY_OFFSET_LIMIT
        p2=price_avg_d1+MAX_DAILY_OFFSET_LIMIT
        p3=last_close-p1
        p3=Utils.fmt_num(p3)
        p3=max(p3,0)

        p4=p2-last_close
        p4=Utils.fmt_num(p4)
        p4=max(p4,0)

        target_price=f"{p1},{p2} - {p3},{p4}"

        session_est_low=session_high-session_range_ref_p80
        session_est_high=session_low+session_range_ref_p80

        session_point_low=last_close-session_est_low
        session_point_high=session_est_high-last_close

        session_point_low=Utils.fmt_num(session_point_low)
        session_point_high=Utils.fmt_num(session_point_high)


        self.ladder = RiskLadder(lower_price=session_est_low,upper_price=session_est_high,step=5.0, width=20)
     

        daily_offset=abs(last_close-price_avg_d1)
        daily_offset=Utils.fmt_num(daily_offset)

        alert_session=f"{session_est_low},{session_est_high} - {max(0, session_point_low)},{max(0, session_point_high)},预期波幅:{session_range_ref_p80},剩余:{max(0,session_range_ref_p80-session_range)}"

        self.display_line("目标价位",f"时区:{alert_session}")
        self.display_line("",f"日线:{target_price},预期偏离:{MAX_DAILY_OFFSET_LIMIT},剩余:{max(0,MAX_DAILY_OFFSET_LIMIT-daily_offset)}")

        estimate_d1=Quantile.estimate_range(self.df_d1, last_close)
        estimate_w1=Quantile.estimate_range(self.df_w1, last_close)

        est_w1_remaining_point=estimate_w1["price_ranges"][0]["remaining_points"]
        est_w1_remaining_q_val=estimate_w1["price_ranges"][0]["q_val"]

        w1_exp_low,w1_exp_high =estimate_w1["price_ranges"][0]["fixed"]

        w1_point_low =estimate_w1["price_ranges"][0]["profit_short"]
        w1_point_high =estimate_w1["price_ranges"][0]["profit_long"]

        est_w1_remaining_point=Utils.fmt_num(est_w1_remaining_point)


        w1_r=self.df_w1['range'].iloc[-1]
        w1_r=Utils.fmt_num(w1_r)
        w1_target_price=f"{w1_exp_low},{w1_exp_high} - {w1_point_low},{w1_point_high}"
        WVCR=w1_r/est_w1_remaining_q_val
        WVCR=Utils.fmt_num(WVCR, 2)
        self.display_line("",f"周线:{w1_target_price},预期波幅:{est_w1_remaining_q_val},剩余:{est_w1_remaining_point},比率:{WVCR},分类:{Utils.get_wvcr_info(WVCR)['desc']}")
        
        print("\n")
        self.info_lines.append("\n")

        daily_offset=abs(last_close-price_avg_d1)
        daily_offset=Utils.fmt_num(daily_offset)


        daily_offset_text=f"日线偏离:{daily_offset}"

   
        if daily_offset>=MAX_DAILY_OFFSET_LIMIT/2:
            daily_offset_text=Utils.color_text(daily_offset_text,"red")
            
            if self.last_mail_time is None or (datetime.now()-self.last_mail_time).total_seconds()>=300:
                self.need_mail=True
                self.need_mail_tag="日线均值偏离"
                self.last_mail_time=datetime.now()





        price_avg_w1 = self.df_w1['avg'].iloc[-1]
        price_avg_w2 = self.df_w1['avg'].iloc[-2]
        price_avg_w3 = self.df_w1['avg'].iloc[-3]
        
        price_avg_w1=Utils.fmt_num(price_avg_w1)
        price_avg_w2=Utils.fmt_num(price_avg_w2)
        price_avg_w3=Utils.fmt_num(price_avg_w3) 

        weekly_offset=abs(last_close-price_avg_w1)
        weekly_offset=Utils.fmt_num(weekly_offset)
        
        w1_mid_p50=self.df_w1["mid"].quantile(0.5)
        MAX_WEEKLY_OFFSET_LIMIT=Utils.fmt_num(w1_mid_p50)

        #print(MAX_WEEKLY_OFFSET_LIMIT)

        weekly_offset_text=f"周线偏离:{weekly_offset}"

        if weekly_offset>=MAX_WEEKLY_OFFSET_LIMIT:
            weekly_offset_text=Utils.color_text(weekly_offset_text,"yellow")

            if self.last_mail_time is None or (datetime.now()-self.last_mail_time).total_seconds()>=300:
                self.need_mail=True
                self.need_mail_tag="周线均值偏离"
                self.last_mail_time=datetime.now()
  

        d1_h=self.df_d1['high'].iloc[-1]
        d1_l=self.df_d1['low'].iloc[-1]
        d1_r=self.df_d1['range'].iloc[-1]

        
        d1_h=Utils.fmt_num(d1_h)
        d1_l=Utils.fmt_num(d1_l)
        d1_r=Utils.fmt_num(d1_r) 


        w1_h=self.df_w1['high'].iloc[-1]
        w1_l=self.df_w1['low'].iloc[-1]
        w1_r=self.df_w1['range'].iloc[-1]

        
        w1_h=Utils.fmt_num(w1_h)
        w1_l=Utils.fmt_num(w1_l)
        w1_r=Utils.fmt_num(w1_r) 


        self.display_line("最新价格",f"{last_close}",note=f"{daily_offset_text},{weekly_offset_text}")
        self.display_line("日线均值", f"{Utils.is_within_range(last_close,price_avg_d1)},{Utils.is_within_range(last_close,price_avg_d2)},{Utils.is_within_range(last_close,price_avg_d3)}",note=f"日线波幅:{d1_r},最低:{d1_l},最高:{d1_h}")
        self.display_line("周线均值", f"{Utils.is_within_range(last_close,price_avg_w1)},{Utils.is_within_range(last_close,price_avg_w2)},{Utils.is_within_range(last_close,price_avg_w3)}",note=f"周线波幅:{w1_r},最低:{w1_l},最高:{w1_h}")





        dv=self.df_d1['range'].quantile(0.5)
        wv=self.df_w1['range'].quantile(0.5)
 

        dv=Utils.fmt_num(dv)
        wv=Utils.fmt_num(wv)


        hv_d1=self.df_d1['range'].iloc[-1]
        hv_d2=self.df_d1['range'].iloc[-2]
        hv_d3=self.df_d1['range'].iloc[-3]
        hv_d4=self.df_d1['range'].iloc[-4]
        hv_d5=self.df_d1['range'].iloc[-5]
        hv_d1=Utils.fmt_num(hv_d1)
        hv_d2=Utils.fmt_num(hv_d2)
        hv_d3=Utils.fmt_num(hv_d3) 
        hv_d4=Utils.fmt_num(hv_d4) 
        hv_d5=Utils.fmt_num(hv_d5) 

        hv_w1=self.df_w1['range'].iloc[-1]
        hv_w2=self.df_w1['range'].iloc[-2]
        hv_w3=self.df_w1['range'].iloc[-3]
        hv_w4=self.df_w1['range'].iloc[-4]
        hv_w5=self.df_w1['range'].iloc[-5]

        hv_w1=Utils.fmt_num(hv_w1)
        hv_w2=Utils.fmt_num(hv_w2)
        hv_w3=Utils.fmt_num(hv_w3) 
        hv_w4=Utils.fmt_num(hv_w4) 
        hv_w5=Utils.fmt_num(hv_w5) 

        
        self.display_line("历史波动", f"{hv_d1},{hv_d2},{hv_d3},{hv_d4},{hv_d5} - {hv_w1},{hv_w2},{hv_w3},{hv_w4},{hv_w5}",note=f"{dv} - {wv}")
       
        print("\n")
        self.info_lines.append("\n")

        
        for item in estimate_d1["price_ranges"]:

            fixed_low, fixed_high =item["fixed"]
            fixed_low=Utils.fmt_num(fixed_low)
            fixed_high=Utils.fmt_num(fixed_high)


            profit_long=item["profit_long"]
            profit_short=item["profit_short"]
            


            level=item["level"]
            q_val =item["q_val"]
            remaining_points=item["remaining_points"]
            q_val=Utils.fmt_num(q_val)
            remaining_points=Utils.fmt_num(remaining_points)

            desc=f"低位:{fixed_low},高位:{fixed_high},分位点:{level},极值:{q_val},剩余:{remaining_points}"
            if remaining_points<=0:
                desc=Utils.color_text(desc,"red")

                

            self.display_line("日线置信" if item["level"] == "P50" else "", f'{profit_short},{profit_long}',note=desc)

        print("\n")
        self.info_lines.append("\n")
        
        for item in estimate_w1["price_ranges"]:

            fixed_low, fixed_high =item["fixed"]
            fixed_low=Utils.fmt_num(fixed_low)
            fixed_high=Utils.fmt_num(fixed_high)


            profit_long=item["profit_long"]
            profit_short=item["profit_short"]
            


            level=item["level"]
            q_val =item["q_val"]
            remaining_points=item["remaining_points"]
            q_val=Utils.fmt_num(q_val)
            remaining_points=Utils.fmt_num(remaining_points)

            desc=f"低位:{fixed_low},高位:{fixed_high},分位点:{level},极值:{q_val},剩余:{remaining_points}"
            if remaining_points<=0:
                desc=Utils.color_text(desc,"red")

            self.display_line("周线置信" if item["level"] == "P50" else "", f'{profit_short},{profit_long}',note=desc)
        
        #当前持仓
        # print("\n")
        # self.info_lines.append("\n")
        position=self.positions
        buy_volume=position["buy_volume"]
        sell_volume=position["sell_volume"]
        net_volume=position["net_volume"]
        # profit_rate=position["profit_rate"]
        # lost_price=position["lost_price"]
        pos_text=f"多单:{Utils.fmt_num(buy_volume,2)},空单:{Utils.fmt_num(sell_volume,2)},净手数:{Utils.fmt_num(net_volume,2)}"#,浮盈比例:{profit_rate}%,止损价格:{lost_price}
        #self.display_line("当前持仓",pos_text)

        print("\n")
        self.info_lines.append("\n")


        
        
        tips=Utils.color_text(f"宏观数据及节假日空间波动参考日线二档价位:{NEWS_TYPES[NEWS_TYPE]}", "green")

        if NEWS_TYPE=="N2":
            tips=Utils.color_text(f"宏观数据及节假日空间波动参考日线二档价位:{NEWS_TYPES[NEWS_TYPE]}", "red")
            #tips=Utils.color_text(tips, "red")
      
         
        self.display_line("入场提示", tips)

        
        

        self.display_line("风险日志", f"美国节假日需注意机构恶意操作,切断网络,禁止下单,记录时间:2025/11/28 下午13:20,感恩节")
        #print(self.info_lines[-1])

        self.ladder.render(Utils.fmt_num(last_close))

 
        

        if self.need_mail:
            if ref_range_session_completion<=30:
                self.need_mail=False  



        now=datetime.now()
        if now.minute %15==0:
            self.need_mail=True
            self.need_mail_tag="行情预览"

        if self.need_mail:
            self.send_info_mail()




        


    def send_info_mail(self):


        #print(self.info_lines)

        conv = Ansi2HTMLConverter(inline=True,dark_bg=True)
        ansi_text=""
        for line in self.info_lines:
            ansi_text+=line+"\n"

        html = conv.convert(ansi_text, full=False)

        html = f"""
            <pre style="font-family: Consolas, monospace; line-height: 1.4;  padding: 10px; border-radius: 5px;">
            {html}
            </pre>
            """

  

        # with open("test.html", "w", encoding="utf-8") as f:
        #     f.write(html)



        local_time=Utils.get_market_times()

        bj=local_time.get("bj")    

        TencentMail.send(self,f"XAU/USD-{self.need_mail_tag}-{bj}",html)
   
    def display_line(self, label, value, width=25, note=None):
        """
        显示一行数据（CJK 安全，对齐稳定）

        参数:
            label (str): 数据标签
            value (Any): 数据值
            width (int): 标签显示宽度（按视觉宽度）
            note (str, optional): 备注说明
        """
        label = str(label)
        value = str(value)

        # 标签宽度超限时，安全截断并加 ...
        if wcswidth(label) > width:
            label = self.safe_truncate(label, width - 3) + "..."

        label = self.pad_text(label, width)

        line = f"{label} : {value}"

        if note:
            line += f" ({note})"
            
        print(line)
        self.info_lines.append(line)

    def safe_truncate(self,text: str, max_width: int) -> str:
        """
        按显示宽度安全截断字符串（不截断半个汉字）
        """
        result = ""
        cur_width = 0

        for ch in text:
            ch_width = wcswidth(ch)
            if cur_width + ch_width > max_width:
                break
            result += ch
            cur_width += ch_width

        return result
    def pad_text(self,text: str, width: int) -> str:
        """
        按显示宽度右填充空格
        """
        text_width = wcswidth(text)
        padding = max(width - text_width, 0)
        return text + " " * padding


    def force_close_all(self):
        positions=mt5.positions_get(symbol=self.symbol)
             
        if len(positions)>0:
            for position in positions:

                req = dict(
                action=mt5.TRADE_ACTION_DEAL,
                symbol=position.symbol,
                volume=position.volume,
                position=position.ticket
                )
                
                spread=mt5.symbol_info_tick(self.symbol)

                            
                if position.type==0:
                    req["type"]=mt5.ORDER_TYPE_SELL
                    req["price"]=spread.bid
                else:
                    req["type"]=mt5.ORDER_TYPE_BUY
                    req["price"]=spread.ask

                req["type_filling"]=mt5.ORDER_FILLING_IOC
              
                result =mt5.order_send(req)
        

                if result is not None and result.retcode != mt5.TRADE_RETCODE_DONE:
                    print("平仓失败，错误提示：{}=>{}".format(result.retcode,result.comment))
                else:
                    print("平仓单号：{}，持仓：{}".format(position.ticket,position.volume))
    
    def limit_send(self,signal_type, open_price):
        self.limit_remove()
        price=self.num_format(open_price,2)
        request = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": self.symbol,
        "volume": self.volume,
        "type": mt5.ORDER_TYPE_BUY_LIMIT,
        "price": price,
       # "type_time": mt5.ORDER_TIME_GTC, # Good till cancelled
        "type_filling": mt5.ORDER_FILLING_IOC, #市场流动性 ORDER_FILLING_IOC= 按指定价尽可能多的执行
        "comment": "Api Limit Order",
        }

        if signal_type=="short":
            request["type"]=mt5.ORDER_TYPE_SELL_LIMIT
            # request["tp"]=price-self.tp
            # request["sl"]=price+self.sl,
        
        
        result = mt5.order_send(request)
        

        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"挂单失败，错误代码: {result.retcode}=>{result.comment}")
        else:
            print(f"挂单成功! 订单编号: {result.order}")

    
    def limit_remove(self):
        orders = mt5.orders_get()  
        if orders is None:
            print(f"无法获取挂单，错误代码: {mt5.last_error()}")
        else:
            if len(orders)<=0:
                return

            print(f"当前有 {len(orders)} 个挂单")

            # 遍历所有挂单并删除
            for order in orders:
                # 构建删除订单请求
                delete_request = {
                "action": mt5.TRADE_ACTION_REMOVE, # 删除订单操作
                "order": order.ticket, # 挂单的订单编号
                }

                # 发送删除订单请求
                result = mt5.order_send(delete_request)

                # 检查删除结果
                if result.retcode != mt5.TRADE_RETCODE_DONE:
                    print(f"删除挂单 {order.ticket} 失败，错误代码: {result.retcode}=>{result.comment}")
                else:
                    print(f"挂单 {order.ticket} 删除成功")

            return config

    def compute_profit_risk(self):
        account=mt5.account_info()
  
        self.profit_rate=0
        self.lost_price=0

        if account.balance==0:
            return

        self.profit_rate=(account.profit/account.balance)*100
        self.profit_rate=Utils.fmt_num(self.profit_rate,2)

        lost_price=account.balance*self.lost
        self.lost_price=Utils.fmt_num(lost_price,2)
            
        
        #强制平仓
        if account.profit<0 and abs(account.profit)>=lost_price:
            #print()
            print(f"\n触发强平")
            # rt=self.color_value("触发强平","red")
            # rd=self.color_value("保护本金为第一原则，请谨慎操作！！！","red")
            # self.display_line("触发强平",rd)
            # #self.force_close_all()



        



 