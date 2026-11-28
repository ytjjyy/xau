from core.utils.comm import Utils

class Quantile:
    @staticmethod
    def compute_quantiles(series, quantiles=[0.25,0.5,0.75,0.95]):
        return {f"P{int(q*100)}": series.quantile(q) for q in quantiles}

    @staticmethod
    def compute_summary(df):
        closes = df["close"]
        stats = Quantile.compute_quantiles(closes)
        stats.update({"mean": closes.mean(), "std": closes.std()})
        return stats
    @staticmethod

    def profit_factor(position_side, entry_price, target_price):

        if position_side.lower() == 'buy':
            profit = (target_price - entry_price)

        else:
            profit = (entry_price - target_price)

        profit=max(0, profit)    

             

        return round(profit, 0)

    @staticmethod    
    def estimate_range(df,current_price,confidence_levels=[0.5, 0.75, 0.85, 0.95, 0.99]):
        df = df.copy()
        
        today_range = df.iloc[-1]["range"]

        #df=df.iloc[:-1]

        last_low = df['low'].iloc[-1]
        last_high = df['high'].iloc[-1]
        last_low=Utils.fmt_num(last_low)
        last_high=Utils.fmt_num(last_high)
        current_price=Utils.fmt_num(current_price)

        price_ranges = []
        for q in confidence_levels:
            q_val = df["range"].quantile(q)
            q_val=Utils.fmt_num(q_val,0)
            remaining = max(0, q_val - today_range)
            label = f"P{int(q*100)}"
      
         
            fixed_low=last_high-q_val
            fixed_high=last_low+q_val

    

            profit_long=Quantile.profit_factor('buy',current_price,fixed_high)
            profit_short=Quantile.profit_factor('sell',current_price,fixed_low)

 

            price_ranges.append({
                "level": label,
                "profit_long":profit_long,
                "profit_short":profit_short,
                "q_val": q_val,
                "remaining_points": remaining,
        
                "fixed":(fixed_low,fixed_high)
            })


        return {
            "price_ranges": price_ranges
        }