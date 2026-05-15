import json
from numbers import Real

from flask import Flask, Response, request

from logic.airport_temp import get_temperature_celsius
from logic.expression import evaluate
from logic.stock_price import get_stock_price

app = Flask(__name__)

PARAMS = ("queryAirportTemp", "queryStockPrice", "queryEval")


def _json_response(value) -> Response:
    return Response(
        json.dumps(value),
        status=200,
        mimetype="application/json",
    )


def _normalize_number(value: Real):
    if isinstance(value, bool):
        return value
    if float(value).is_integer():
        return int(value)
    return float(value)


def _present_params():
    return [name for name in PARAMS if request.args.get(name) not in (None, "")]


@app.get("/")
def handle_query():
    present = _present_params()
    if len(present) != 1:
        return _json_response(None)

    param = present[0]
    try:
        if param == "queryAirportTemp":
            result = get_temperature_celsius(request.args[param])
        elif param == "queryStockPrice":
            result = get_stock_price(request.args[param])
        else:
            # Query strings decode '+' as space; restore plus for expressions.
            expr = request.args[param].replace(" ", "+")
            result = evaluate(expr)
        return _json_response(_normalize_number(result))
    except Exception:
        return _json_response(None)
