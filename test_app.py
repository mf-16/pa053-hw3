import json
import time
import unittest

from app import app


class RestServiceTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def _get(self, query_string=None):
        return self.client.get("/", query_string=query_string)

    def _json_body(self, response):
        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            response.content_type.startswith("application/json"),
            response.content_type,
        )
        return json.loads(response.get_data(as_text=True))

    def _assert_number(self, value):
        self.assertIsInstance(value, (int, float))
        self.assertNotIsInstance(value, bool)

    def _assert_null(self, response):
        self.assertIsNone(self._json_body(response))


class QueryEvalTests(RestServiceTests):
    def _eval(self, expression, expected):
        response = self._get(query_string={"queryEval": expression})
        self.assertEqual(self._json_body(response), expected)

    def test_addition(self):
        self._eval("2+3", 5)

    def test_subtraction(self):
        self._eval("10-4", 6)

    def test_multiplication(self):
        self._eval("6*7", 42)

    def test_division_integer(self):
        self._eval("8/2", 4)

    def test_division_float(self):
        self._eval("10/4", 2.5)

    def test_parentheses(self):
        self._eval("(2+3)*4", 20)

    def test_plus_decoded_as_space(self):
        response = self._get(query_string={"queryEval": "(2 3)*4"})
        self.assertEqual(self._json_body(response), 20)

    def test_nested_parentheses(self):
        self._eval("((1+2)*3)+4", 13)

    def test_operator_precedence(self):
        self._eval("2+3*4", 14)

    def test_unary_minus(self):
        self._eval("-(2+3)", -5)

    def test_large_expression(self):
        self._eval("(100-25)/5+3*2", 21)

    def test_single_number(self):
        self._eval("42", 42)

    def test_invalid_character_returns_null(self):
        self._assert_null(self._get(query_string={"queryEval": "2&3"}))

    def test_empty_expression_returns_null(self):
        self._assert_null(self._get(query_string={"queryEval": ""}))


class QueryAirportTempTests(RestServiceTests):
    VALID_IATA = ("PRG", "JFK", "LHR", "CDG", "FRA", "VIE", "AMS", "MUC", "BCN", "DUB")

    def _temp(self, iata):
        response = self._get(query_string={"queryAirportTemp": iata})
        value = self._json_body(response)
        self._assert_number(value)
        return value

    def test_prg(self):
        self._temp("PRG")

    def test_jfk(self):
        self._temp("JFK")

    def test_lhr(self):
        self._temp("LHR")

    def test_cdg(self):
        self._temp("CDG")

    def test_fra(self):
        self._temp("FRA")

    def test_vie(self):
        self._temp("VIE")

    def test_ams(self):
        self._temp("AMS")

    def test_muc(self):
        self._temp("MUC")

    def test_bcn(self):
        self._temp("BCN")

    def test_dub(self):
        self._temp("DUB")

    def test_lowercase_iata(self):
        self._temp("prg")

    def test_invalid_iata_returns_null(self):
        self._assert_null(self._get(query_string={"queryAirportTemp": "ZZZ"}))

    def test_invalid_length_returns_null(self):
        self._assert_null(self._get(query_string={"queryAirportTemp": "PRAG"}))


class QueryStockPriceTests(RestServiceTests):
    VALID_TICKERS = ("AAPL", "MSFT", "GOOG", "IBM", "TSLA", "META", "NVDA", "INTC", "ORCL", "CSCO")

    def _price(self, symbol):
        time.sleep(0.3)
        response = self._get(query_string={"queryStockPrice": symbol})
        value = self._json_body(response)
        self._assert_number(value)
        self.assertGreater(value, 0)
        return value

    def test_aapl(self):
        self._price("AAPL")

    def test_msft(self):
        self._price("MSFT")

    def test_goog(self):
        self._price("GOOG")

    def test_ibm(self):
        self._price("IBM")

    def test_tsla(self):
        self._price("TSLA")

    def test_meta(self):
        self._price("META")

    def test_nvda(self):
        self._price("NVDA")

    def test_intc(self):
        self._price("INTC")

    def test_orcl(self):
        self._price("ORCL")

    def test_csco(self):
        self._price("CSCO")

    def test_lowercase_ticker(self):
        self._price("aapl")

    def test_invalid_ticker_returns_null(self):
        self._assert_null(self._get(query_string={"queryStockPrice": "INVALID"}))

    def test_too_long_ticker_returns_null(self):
        self._assert_null(self._get(query_string={"queryStockPrice": "TOOLONG"}))


class ParameterRuleTests(RestServiceTests):
    def test_no_params_returns_null(self):
        self._assert_null(self._get())

    def test_two_params_returns_null(self):
        self._assert_null(
            self._get(query_string={"queryEval": "1", "queryStockPrice": "AAPL"})
        )

    def test_all_three_params_returns_null(self):
        self._assert_null(
            self._get(
                query_string={
                    "queryEval": "1",
                    "queryStockPrice": "AAPL",
                    "queryAirportTemp": "PRG",
                }
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
