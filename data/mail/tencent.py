
import yagmail



class TencentMail:
    def __init__(self):
        pass
    @staticmethod      
    def send(self, subject, content):
        yag = yagmail.SMTP("372970853@qq.com", "russgoqnasdnbhaa",host='smtp.qq.com', port=465, smtp_ssl=True)
        #content=yagmail.inline("screen.png")
        r=yag.send(to=['59922012@qq.com','1310651206@qq.com'], subject=subject, contents=content)
