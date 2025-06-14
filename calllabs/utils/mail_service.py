from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import COMMASPACE
import smtplib
import os

from calllabs.config.constants import MAIL_SETTINGS
from calllabs.utils import singleton

@singleton
class email:
    def __init__(self, **kwargs):
        self.from_ = MAIL_SETTINGS.get("from")
        self.password = MAIL_SETTINGS.get("password")
        self.smtp = MAIL_SETTINGS.get("server")
        self.smtp_port = MAIL_SETTINGS.get("port")
        
    def create_mime(self):
        msg = MIMEMultipart('alternative')
        msg['From'] = self.from_
        msg['Subject'] = self.subject
        msg.attach(MIMEText(self.body, "html"))

        to_addrs = self.to_addres if isinstance(self.to_addres, list) else [self.to_addres]
        msg['To'] = ", ".join(to_addrs)

        if self.cc_addres:
            cc_addrs = self.cc_addres if isinstance(self.cc_addres, list) else [self.cc_addres]
            msg['Cc'] = ", ".join(cc_addrs)
            to_addrs.extend(cc_addrs)

        s = smtplib.SMTP(self.smtp, self.smtp_port)
        s.starttls()
        s.login(self.from_, self.password)
        s.send_message(msg=msg, from_addr=self.from_, to_addrs=to_addrs)
        s.quit()

    def send_notification(self, **kwargs):
        try:
            self.to_addres = kwargs.get('to')
            self.cc_addres = kwargs.get('cc', [])
            self.body = kwargs.get('body')
            self.subject = kwargs.get('subject')
            self.create_mime()
            return True
        except Exception as e:
            print(f"Error occur due to : {e}")
            return False

