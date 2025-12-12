import argparse
import logging
from datetime import datetime
import os

from stock_news import StockNews
from stock_price import StockPrice
from stock_price_alert import StockPriceAlertMessage
from stock_price_alert_constant import  LOG_FILE_NAME,STOCK_UP_INDICATOR, STOCK_DOWN_INDICATOR



def setup_logger(p_s_ticker, p_s_log_level=logging.INFO, p_s_file_console_switch=True):
    """
     Creates logger object to log information during program execution
    :param p_s_ticker: Ticker passed during program execution. Used in creating filename for FileHandler
    :param p_s_log_level: Logging level for app, default value is set to  logging.INFO
    :param p_s_file_console_switch: Boolean value to switch logs between FileHandler or ConsoleHandler,
                                    default value is set to True for Filehandler
    :return: logger object
    """
    try:

        # creating logs directory if not existing
        if not os.path.exists(f'.{os.sep}logs'):
            os.mkdir(f'.{os.sep}logs')

        if not os.path.exists(f'.{os.sep}logs{os.sep}{p_s_ticker}'):
            os.mkdir(f'.{os.sep}logs{os.sep}{p_s_ticker}')

        log_dir = f'.{os.sep}logs{os.sep}{p_s_ticker}{os.sep}'

        # root logger
        main_logger = logging.getLogger()
        main_logger.setLevel(p_s_log_level)

        # date and message format for logger
        date_format = "%Y-%m-%d %H:%M:%S"
        formatter = logging.Formatter("%(asctime)s-%(module)s-%(levelname)s-%(message)s", datefmt=date_format)

        if p_s_file_console_switch:
            # Filehandler
            current_datetime_obj = datetime.now()
            log_file_name = f"{log_dir}{p_s_ticker}_{LOG_FILE_NAME}_{current_datetime_obj.strftime('%Y%m%d%H%M%S')}.log"
            file_handler = logging.FileHandler(f"{log_file_name}")
            file_handler.setFormatter(formatter)
            main_logger.addHandler(file_handler)
        else:
            # console handler
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            main_logger.addHandler(console_handler)

        main_logger.info(f'Logger created')

        return main_logger
    except OSError as err:
        print(f"OSError occurred during logger creation => {err}")
        raise
    except ValueError as err:
        print(f"ValueError occurred during logger creation => {err}")
        raise
    except Exception as err:
        print(f"Exception occurred during logger creation => {err}")
        raise



def parse_stock_alert_args():
    """
     Parses arguments from sys.argv[] during program execution
    :return: parser namespace object
    """
    try:
        parser = argparse.ArgumentParser(description=f"Program to check stock price based on ticker passed and send alert"
                                                     f" via SMS if there large change in stock prices for T-1 and T-2 days"
                                                     f". Alert are sent on whatsapp app.")
        parser.add_argument('ticker', action='store', help='Ticker name of stock passed to program')
        parser.add_argument('org_name',action='store', help='Company/Org Name of stock passed to program')

        parser.add_argument('-s', '--stock_exchange', action='store', dest='stock_exchange', default='',
                            help='stock exchange where stock is being traded (eg. NYSE, BSE, NSE...)')
        parser.add_argument('-t','--threshold', action='store', dest='threshold', type=float, default=0.5,
                            help='threshold percentage value of stock price change between 2 days.')
        parser.add_argument('-w','--whatsapp',dest='whatsapp',action='store_true', default=False,
                            help='Alert message to be sent via whatsapp message')
        parser.add_argument('-e','--email',dest='email', action='store_true',default=True,
                            help='Alert message to be sent via email message')
        parser.add_argument('-m', '--sms', dest='sms', action='store_true', default=False,
                            help='Alert message to be sent via sms message')
        parser_args_namespace = parser.parse_args()

        return parser_args_namespace
    except ValueError as verr:
        print(f"ValueError in function {parse_stock_alert_args.__name__} => {verr}")
        raise
    except Exception as err:
        print(f"ValueError in function {parse_stock_alert_args.__name__} => {err}")
        raise




if __name__ == "__main__":
    parsed_args_namespace_obj = parse_stock_alert_args()

    # assign parsed arguments to variables
    v_ticker = parsed_args_namespace_obj.ticker
    v_org_name = parsed_args_namespace_obj.org_name
    v_stock_exchange = parsed_args_namespace_obj.stock_exchange
    v_threshold = parsed_args_namespace_obj.threshold
    v_send_mail = parsed_args_namespace_obj.email
    v_send_sms = parsed_args_namespace_obj.sms
    v_send_whatsapp = parsed_args_namespace_obj.whatsapp
    v_stock_up_down_symbol = None

    logger = setup_logger(v_ticker)

    logger.info(f'Arguments passed to program : {parsed_args_namespace_obj}')

    try:
        # creating stock price object , getting stock data from alpha vantage api and calculating percentage change
        logger.info(f"Creating stock price object")
        v_stock_price_obj = StockPrice(v_ticker)
        v_stock_price_obj.fetch_stock_data_from_api()
        v_stock_price_obj.calculate_stock_percentage_change()

        if abs(v_stock_price_obj.stock_percentage_change) >= v_threshold:
            logger.info(f"Creating stock news object")
            # creating stock news object and fetching news about stock from api
            v_stock_news_obj = StockNews(v_org_name,
                                         v_stock_price_obj.stock_from_date_str,
                                         v_stock_price_obj.stock_to_date_str)

            logger.info('Getting news data from API')
            v_stock_news_obj.get_stock_news_data()
            v_stock_news = None

            # Alert indicator emoji based on price percent change
            if v_stock_price_obj.stock_percentage_change > 0:
                v_stock_up_down_symbol = f"{STOCK_UP_INDICATOR} up by {v_stock_price_obj.stock_percentage_change}%"
            elif v_stock_price_obj.stock_percentage_change < 0:
                v_stock_up_down_symbol = f"{STOCK_DOWN_INDICATOR} down by {v_stock_price_obj.stock_percentage_change}%"


            # creating alert message object
            logger.info(f"Creating alert message object")
            v_stock_alert_obj = StockPriceAlertMessage(v_ticker,v_stock_up_down_symbol,v_stock_news)

            # send email alert
            if v_send_mail:
                logger.info(f"Sending mail alert")
                v_stock_alert_obj.message = v_stock_news_obj.get_stock_news_mail_message(v_ticker,
                                                                                         v_stock_price_obj.stock_t_minus_two_price,
                                                                                         v_stock_price_obj.stock_t_minus_one_price,
                                                                                         v_stock_price_obj.stock_percentage_change)
                v_stock_alert_obj.send_email_alert()

            # send sms alert
            if v_send_sms:
                logger.info(f"Sending sms alert")
                v_stock_alert_obj.message = v_stock_news_obj.get_stock_news_message()
                v_stock_alert_obj.send_sms_alert()

            # send whatsapp alert
            if v_send_whatsapp:
                logger.info(f"Sending whatsapp alert")
                v_stock_alert_obj.message = v_stock_news_obj.get_stock_news_message()
                v_stock_alert_obj.send_whatsapp_alert()
        else:
            logger.info(f'No alert sent stock price change percentage is less than threshold => '
                        f'{v_stock_price_obj.stock_percentage_change}')
    except Exception as err:
        logger.error(f'Error in {__name__}: {type(err)}')
        raise
