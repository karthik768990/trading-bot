import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import get_logger, setup_logging
from bot.orders import dispatch_order, format_order_response
from bot.validators import ValidationError, validate_order_params

load_dotenv()
setup_logging()
logger = get_logger("cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol (e.g. BTCUSDT)",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        help="Order quantity (e.g. 0.001)",
    )
    parser.add_argument(
        "--price",
        default=None,
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        default=None,
        help="Stop price (required for STOP_MARKET orders)",
    )

    return parser


def print_order_summary(params: dict):
    print()
    print("=" * 52)
    print("            ORDER REQUEST SUMMARY")
    print("=" * 52)
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Type       : {params['order_type']}")
    print(f"  Quantity   : {params['quantity']}")
    if "price" in params:
        print(f"  Price      : {params['price']}")
    if "stop_price" in params:
        print(f"  Stop Price : {params['stop_price']}")
    print("=" * 52)
    print()


def main():
    parser = build_parser()
    args = parser.parse_args()

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        logger.error("BINANCE_API_KEY or BINANCE_API_SECRET not set in environment or .env file.")
        print("\n[ERROR] Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file.\n")
        sys.exit(1)

    logger.info(
        f"CLI invoked | symbol={args.symbol} side={args.side} type={args.order_type} qty={args.quantity}"
    )

    try:
        validated = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as e:
        logger.error(f"Validation failed: {e}")
        print(f"\n[VALIDATION ERROR] {e}\n")
        sys.exit(1)

    print_order_summary(validated)
    logger.info(f"Validated order params: {validated}")

    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    try:
        response = dispatch_order(client, validated)
    except BinanceAPIError as e:
        logger.error(f"Binance API error: {e}")
        print(f"\n[API ERROR] {e}\n")
        sys.exit(1)
    except ConnectionError as e:
        logger.error(f"Connection error: {e}")
        print(f"\n[NETWORK ERROR] {e}\n")
        sys.exit(1)
    except TimeoutError as e:
        logger.error(f"Timeout error: {e}")
        print(f"\n[TIMEOUT ERROR] {e}\n")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Unexpected error while placing order: {e}")
        print(f"\n[UNEXPECTED ERROR] {e}\n")
        sys.exit(1)

    print(format_order_response(response))
    print("\n[SUCCESS] Order placed successfully.\n")
    logger.info("Order placed successfully.")


if __name__ == "__main__":
    main()
