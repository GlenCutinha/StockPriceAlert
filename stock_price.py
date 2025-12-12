import logging

import requests

from stock_price_alert_constant import ALPHAVANTAGE_API_KEY, ALPHAVANTAGE_BASE_URL



class StockPrice:

    def __init__(self, p_s_stock_ticker, p_s_stock_exchange='', p_v_logging_level=logging.INFO):
        self.stock_ticker = p_s_stock_ticker
        self.stock_exchange = p_s_stock_exchange
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(p_v_logging_level)

        self.stock_t_minus_one_price = None
        self.stock_t_minus_two_price = None
        self.stock_price_change_percent = None
        self.stock_percentage_change = None
        self.stock_from_date_str = None
        self.stock_to_date_str = None


    def fetch_stock_data_from_api(self):
        """
        Fetch stock data from Alphavantage api
        :return:None
        """
        self.logger.info(f'Inside method =>{StockPrice.fetch_stock_data_from_api.__name__}')
        try:
            v_stock_date_price_list = None

            alv_param_dict = {
                'function':'TIME_SERIES_DAILY',
                'symbol':self.stock_ticker,
                'apikey':ALPHAVANTAGE_API_KEY,
            }
            self.logger.info(f"Fetching data from alphavantage api for Ticker:{self.stock_ticker} "
                             f"Exchange:{self.stock_exchange}")
            alv_stock_daily_response = requests.get(ALPHAVANTAGE_BASE_URL, params=alv_param_dict)
            alv_stock_daily_response.raise_for_status()

            self.logger.info(f"Status code from Alphavantage api: {alv_stock_daily_response.status_code}")

            v_stock_date_price_list = self.process_stock_data(alv_stock_daily_response.json())

            if v_stock_date_price_list:
                self.process_stock_date_price(v_stock_date_price_list)

        except requests.RequestException as err:
            self.logger.error(f'RequestError while fetching data from Alphavantage api in get_stock_data() => {err}')
            raise
        except Exception as err:
            self.logger.error(f'RequestError while fetching data from Alphavantage api in get_stock_data()=> {err}')
            raise


    def process_stock_data(self, p_json_api_data):
        """
        Fetch data from Daily stock price , and process last 2 days of data
        :param p_json_api_data: Json data from Alpha vantage API
        :return: List containing T-1, and T-2 stock prices and dates
        """
        try:
            self.logger.info(f'Inside method =>{StockPrice.process_stock_data.__name__}'
                             f"Fetching data from json response for the key:'Time Series (Daily)")

            alv_stock_daily_response_time_series_dict = p_json_api_data['Time Series (Daily)']

            v_data_counter = 0
            v_stock_price_list = []

            self.logger.info("Fetching Data for last 2 days for trading")
            if alv_stock_daily_response_time_series_dict:
                for stock_date in alv_stock_daily_response_time_series_dict:
                    v_data_counter += 1
                    self.logger.info(f"Date:{stock_date}: "
                                     f"Price:{alv_stock_daily_response_time_series_dict[stock_date]['4. close']}")

                    # store date and stock price in tuple and append tuple to list
                    v_stock_price_tuple = (stock_date,
                                           float(alv_stock_daily_response_time_series_dict[stock_date]['4. close']),
                                           )
                    v_stock_price_list.append(v_stock_price_tuple)
                    # exit loop once first 2 days data are processed
                    if v_data_counter == 2:
                        break

            return v_stock_price_list
        except ValueError as err:
            self.logger.error(f'ValueError while fetching data from Alphavantage api in process_stock_data()=> {err}')
            raise
        except KeyError as err:
            self.logger.error(f'KeyError while fetching data from Alphavantage api in process_stock_data()=> {err}')
            raise
        except Exception as err:
            self.logger.error(f'RequestError while fetching data from Alphavantage api in process_stock_data()=> {err}')
            raise


    def process_stock_date_price(self, p_stock_price_data_list):
        """
        Process stock data from list to attributes
        :param p_stock_price_data_list: List containing stock dates and corresponding prices
        :return: None
        """
        self.logger.info(f'Inside method =>{StockPrice.process_stock_date_price.__name__}')
        try:
            if p_stock_price_data_list:
                self.stock_to_date_str, self.stock_t_minus_one_price = p_stock_price_data_list[0]
                self.stock_from_date_str, self.stock_t_minus_two_price = p_stock_price_data_list[1]
                self.logger.info(f'Successfully fetched price and dates for last 2 days trading data')
        except IndexError as err:
            self.logger.error(f'IndexError while fetching data from Alphavantage api in process_stock_date_price()=> '
                              f'{err}')
            raise
        except Exception as err:
            self.logger.error(f'RequestError while fetching data from Alphavantage api in process_stock_date_price()=> '
                              f'{err}')
            raise


    def calculate_stock_percentage_change(self):
        """
        Calculate stock price percentage changes
        :return: None
        """
        try:
            self.logger.info(f"Calculating stock price change percentage")
            self.stock_percentage_change = ((self.stock_t_minus_two_price - self.stock_t_minus_one_price) /
                                            self.stock_t_minus_two_price) * 100

            # rounding off amount up 2 digits and multiplying by -1
            self.stock_percentage_change = round(self.stock_percentage_change,2) * -1

            self.logger.info(f"Total Percentage change :{self.stock_percentage_change}")
        except ValueError as err:
            self.logger.error(f'ValueError while calculating percentage change in calculate_stock_percentage_change()=>'
                              f'{err}')
            raise
        except Exception as err:
            self.logger.error(f'RequestError while calculating percentage change in '
                              f'calculate_stock_percentage_change()=> {err}')
            raise



