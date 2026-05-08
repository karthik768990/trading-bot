from bot.client import BinanceClient
from bot.logging_config import get_logger

logger = get_logger("orders")


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: str) -> dict:
    logger.info(f"Placing MARKET {side} order | symbol={symbol} qty={quantity}")
    response = client.place_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )
    logger.info(f"MARKET order response: {response}")
    return response


def place_limit_order(
    client: BinanceClient, symbol: str, side: str, quantity: str, price: str
) -> dict:
    logger.info(f"Placing LIMIT {side} order | symbol={symbol} qty={quantity} price={price}")
    response = client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce="GTC",
    )
    logger.info(f"LIMIT order response: {response}")
    return response


def place_stop_market_order(
    client: BinanceClient, symbol: str, side: str, quantity: str, stop_price: str
) -> dict:
    logger.info(
        f"Placing STOP_MARKET {side} order | symbol={symbol} qty={quantity} stopPrice={stop_price}"
    )
    response = client.place_order(
        symbol=symbol,
        side=side,
        type="STOP_MARKET",
        quantity=quantity,
        stopPrice=stop_price,
    )
    logger.info(f"STOP_MARKET order response: {response}")
    return response


def dispatch_order(client: BinanceClient, validated_params: dict) -> dict:
    order_type = validated_params["order_type"]
    symbol = validated_params["symbol"]
    side = validated_params["side"]
    quantity = validated_params["quantity"]

    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        return place_limit_order(client, symbol, side, quantity, validated_params["price"])
    elif order_type == "STOP_MARKET":
        return place_stop_market_order(
            client, symbol, side, quantity, validated_params["stop_price"]
        )
    else:
        raise ValueError(f"Unsupported order type: {order_type}")


def format_order_response(response: dict) -> str:
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "N/A")
    avg_price = response.get("avgPrice", response.get("price", "N/A"))
    symbol = response.get("symbol", "N/A")
    side = response.get("side", "N/A")
    order_type = response.get("type", "N/A")
    client_order_id = response.get("clientOrderId", "N/A")

    lines = [
        "=" * 52,
        "           ORDER RESPONSE SUMMARY",
        "=" * 52,
        f"  Order ID       : {order_id}",
        f"  Client Order ID: {client_order_id}",
        f"  Symbol         : {symbol}",
        f"  Side           : {side}",
        f"  Type           : {order_type}",
        f"  Status         : {status}",
        f"  Executed Qty   : {executed_qty}",
        f"  Avg Price      : {avg_price}",
        "=" * 52,
    ]
    return "\n".join(lines)
