import smtplib
from email.message import EmailMessage
import logging

from twilio.rest import Client
from twilio.base.exceptions import TwilioException, TwilioRestException

from stock_price_alert_constant import FROM_MAIL, FROM_EMAIL_PASS_KEY ,TO_MAIL
from stock_price_alert_constant import (TWILIO_SID, TWILIO_AUTH_ID, WHATSAPP_FROM_PHN_NO, WHATSAPP_TO_PHN_NO,
                                        MOBILE_FROM_PHN_NO, MOBILE_TO_PHN_NO)


class StockPriceAlertMessage:

    def __init__(self, p_s_stock_name, p_s_up_down_message,p_s_message, p_v_logging_level=logging.INFO):
        self.stock_name =  p_s_stock_name
        self.message = p_s_message
        self.logger =  logging.getLogger(__name__)
        self.logger.setLevel(p_v_logging_level)

        self.stock_alert_subject = f"{self.stock_name} Alert!🚨:{p_s_up_down_message}"
        self.logger.info('Logger set')

        self.from_mail = None
        self.to_mail  = None
        self.from_phn_no = None
        self.to_phn_no = None

    def send_email_alert(self):
        """
        Send email alert about stock to the end user
        :return:None
        """
        try:
            self.logger.info('Inside send_email_alert')
            self.from_mail = FROM_MAIL
            self.to_mail = TO_MAIL
            msg =  EmailMessage()
            # msg.set_content(self.message)
            msg.add_alternative(self.message, subtype='html')

            self.logger.info(f"{self.from_mail} ==> {self.to_mail}")

            msg['Subject'] = self.stock_alert_subject
            msg['From'] = self.from_mail
            msg['To'] = self.to_mail


            with smtplib.SMTP('smtp.gmail.com',port=587, timeout=20) as smtp_conn:
                smtp_conn.starttls()
                smtp_conn.login(user=FROM_MAIL, password=FROM_EMAIL_PASS_KEY)
                smtp_conn.send_message(msg)

            self.logger.info(f"Email message sent")

        except smtplib.SMTPException as err:
            self.logger.error(f"SMTPException in send_email_alert() =>{err}")
            raise
        except Exception as err:
            self.logger.error(f"Exception in send_email_alert() =>{err}")
            raise

    def send_sms_alert(self):
        """
        Send sms alert about stock to the end user
        :return:None
        """
        try:
            self.from_phn_no = MOBILE_FROM_PHN_NO
            self.to_phn_no = MOBILE_TO_PHN_NO
            self.send_twilio_message()
        except ValueError as err:
            self.logger.error(f"ValueError occurred in send_sms_alert() => {err}")
            raise
        except Exception as err:
            self.logger.error(f"Exception in send_sms_alert() =>{err}")
            raise


    def send_whatsapp_alert(self):
        """
        Send whatsapp alert about stock to the end user
        :return:None
        """
        try:
            self.from_phn_no = WHATSAPP_FROM_PHN_NO
            self.to_phn_no = WHATSAPP_TO_PHN_NO
            self.send_twilio_message()
        except ValueError as err:
            self.logger.error(f"ValueError occurred in send_whatsapp_alert() => {err}")
            raise
        except Exception as err:
            self.logger.error(f"Exception occurred in send_whatsapp_alert() => {err}")
            raise

    def send_twilio_message(self):
        """
        Send message via twilio api
        :return:
        """
        try:
            twilio_message = f"{self.stock_alert_subject} \n\n {self.message}"

            twilio_client = Client(TWILIO_SID, TWILIO_AUTH_ID)

            final_message = twilio_client.messages.create(to=self.to_phn_no,
                                                          from_=self.from_phn_no,
                                                          body=twilio_message)
        except TwilioRestException as err:
            self.logger.error(f"TwilioRestException occurred in send_twilio_message() => {err}")
            raise
        except TwilioException as err:
            self.logger.error(f"TwilioException occurred in send_twilio_message() => {err}")
            raise
        except ValueError as err:
            self.logger.error(f"ValueError occurred in send_twilio_message() => {err}")
            raise
        except Exception as err:
            self.logger.error(f"Exception occurred in send_twilio_message() => {err}")
            raise

