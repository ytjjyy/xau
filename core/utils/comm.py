from datetime import datetime
from zoneinfo import ZoneInfo
import os


class Utils:
    @staticmethod    
    def fmt_num(num,digits=0):
        str_num = str(num)
        if '.' in str_num:
            return float(str_num[:str_num.index('.') + 1 + digits])
        return float(str_num)

    @staticmethod      
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def diff_le_10(a,b,diff=10):
        return abs(a-b)<=diff

    @staticmethod
    def get_session(hour):
        if 0 <= hour < 8:
            return "Asia"
        elif 8 <= hour < 16:
            return "Europe"
        else:
            return "US"

    @staticmethod   
    def get_market_times():
    
        times = {
            "ny": datetime.now(ZoneInfo("America/New_York")),
            "ld": datetime.now(ZoneInfo("Europe/London")),
            "bj": datetime.now(ZoneInfo("Asia/Shanghai"))
        }
        
        formatted_times = {k: v.strftime("%Y-%m-%d %H:%M") for k, v in times.items()}
        
        return formatted_times
    @staticmethod      
    def color_text(text, color):
        """
        color 可选：red, green, yellow,cyan, 
        """
        colors = {
            "red": "\033[91m",
            "green": "\033[92m",
            "yellow": "\033[93m",
            "blue": "\033[94m",
            "cyan": "\033[96m",
            "magenta": "\033[95m",
            "white": "\033[97m",
            "reset": "\033[0m"
        }
        return f"{colors.get(color, '')}{text}{colors['reset']}"
    
    @staticmethod
    def is_within_range_ex(a, b, threshold=10):
        diff = abs(a - b)

        return diff <= threshold

    
    @staticmethod
    def is_within_range(a, b, threshold=10):

        diff = abs(a - b)
        touch = diff <= threshold

       
        if touch:
            return Utils.color_text(b,"yellow")
        else:
            return b