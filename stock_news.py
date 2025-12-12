import logging

import requests
from jinja2 import Environment, FileSystemLoader

from stock_price_alert_constant import NEWS_ORG_API, NEWS_ORG_BASE_URL



class StockNews:

    def __init__(self, p_s_org_name, p_s_from_date, p_s_to_date, p_v_logging_level=logging.INFO):

        self.org_name = p_s_org_name.title()
        self.from_date = p_s_from_date
        self.to_date = p_s_to_date
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(p_v_logging_level)

        self.news_org_api_data_dict_list = None

    def get_stock_news_data(self):
        """
        Get news about Org Name, from Newsorg API key, API is filtered using  news_org_api_params_dict
        :return: None
        """
        try:
            news_org_api_data_list = None
            self.logger.info('Getting stock news from NewsApi')

            news_org_api_params_dict = {'q': self.org_name,
                                        # 'from':self.from_date,
                                        # 'to':self.to_date,
                                        'searchIn': 'title',
                                        # 'domains':'yahoo.com',
                                        'language': 'en',
                                        'sortBy': 'popularity',  # publishedAt,popularity,relevancy
                                        'apiKey': NEWS_ORG_API}

            news_org_api_response = requests.get(NEWS_ORG_BASE_URL, news_org_api_params_dict)
            news_org_api_response.raise_for_status()

            self.logger.info(f"Status code from api => {news_org_api_response.status_code}")

            self.create_news_data_dict_list(news_org_api_response.json())

        except requests.RequestException as err:
            self.logger.error(f'RequestException in get_stock_news_data() => {err}')
            raise
        except Exception as err:
            self.logger.error(f'Exception in get_stock_news_data() => {err}')
            raise

    def create_news_data_dict_list(self, p_json_new_data):
        """
         Process api data into list of dicts
        :param p_json_new_data: Json data from news org api
        :return: None
        """
        try:

            self.logger.info(f"Inside {StockNews.create_news_data_dict_list.__name__} =>"
                             f"Fetching latest article from news api")
            v_total_news_articles = int(p_json_new_data['totalResults'])

            if v_total_news_articles >= 3:
                self.news_org_api_data_dict_list = p_json_new_data['articles'][:3]
            else:
                raise ValueError('No news articles found')

        except IndexError as err:
            self.logger.error(f'IndexError in create_news_data_dict_list() => {err}')
            raise
        except ValueError as err:
            self.logger.error(f'ValueError in create_news_data_dict_list() => {err}')
            raise
        except KeyError as err:
            self.logger.error(f'KeyError in create_news_data_dict_list() => {err}')
            raise
        except Exception as err:
            self.logger.error(f'Exception in create_news_data_dict_list() => {err}')
            raise

    def get_stock_news_message(self):
        """
         Forms a string of news title, news author, news description, news url
        :return: Concatenated string of news title, news author, news description, news url from jinja template
        """
        try:
            self.logger.info(f"Inside {StockNews.get_stock_news_message.__name__}. Creating news message")
            v_message_env = Environment(loader=FileSystemLoader('template/'))
            v_message_template = v_message_env.get_template('message_template.txt')

            if self.news_org_api_data_dict_list:
                v_final_message = v_message_template.render(articles=self.news_org_api_data_dict_list)

                return v_final_message

        except KeyError as err:
            self.logger.error(f'KeyError in get_stock_news_message() => {err}')
            raise
        except Exception as err:
            self.logger.error(f'Exception in get_stock_news_message() => {err}')
            raise

    def get_stock_news_mail_message(self, p_s_ticker, p_f_stock_from_price, p_f_stock_to_price,
                                    p_f_stock_pct_change):
        """
        Forms a string of news title, news author, news description, news url
        :param p_s_ticker: Ticker of stock
        :param p_f_stock_from_price: stock price at from date
        :param p_f_stock_to_price: Stock price at to date
        :param p_f_stock_pct_change:  Percentage change in stock price
        :return: Concatenated string of news title, news author, news description, news url from jinja template
        """
        try:
            self.logger.info(f"Inside {StockNews.get_stock_news_mail_message.__name__}. Creating news message")
            v_stock_details_dict = {
                'company_name':self.org_name,
                'ticker': p_s_ticker,
                'from_date': self.from_date,
                'to_date':self.to_date,
                'from_date_price':p_f_stock_from_price,
                'to_date_price':p_f_stock_to_price,
                'price_change_pct':p_f_stock_pct_change,
            }

            v_message_env = Environment(loader=FileSystemLoader('template/'))
            v_message_template = v_message_env.get_template('mail_template.html')

            if self.news_org_api_data_dict_list:
                v_final_message = v_message_template.render(articles=self.news_org_api_data_dict_list,
                                                            stock=v_stock_details_dict)

                return v_final_message

        except KeyError as err:
            self.logger.error(f'KeyError in get_stock_news_message() => {err}')
            raise
        except Exception as err:
            self.logger.error(f'Exception in get_stock_news_message() => {err}')
            raise

