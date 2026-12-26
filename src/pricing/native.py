import ctypes
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

LIB_NAME = (
    "libquant.dylib"
    if sys.platform == "darwin"
    else "libquant.so"
)

LIB_PATH = ROOT / "cpp" / "build" / LIB_NAME
lib = ctypes.CDLL(str(LIB_PATH))

lib.qr_bond_price.argtypes = [
    ctypes.c_double,
    ctypes.c_double,
    ctypes.c_double,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.POINTER(ctypes.c_double)
]

lib.qr_bond_price.restype = ctypes.c_int

class BondAnalytics(ctypes.Structure):
    _fields_ = [("price", ctypes.c_double), ("modified_duration", ctypes.c_double), ("convexity", ctypes.c_double)]

class OptionAnalytics(ctypes.Structure):
    _fields_ = [("price", ctypes.c_double), ("delta", ctypes.c_double), ("gamma", ctypes.c_double), ("vega", ctypes.c_double), ("theta", ctypes.c_double), ("rho", ctypes.c_double)]

class MonteCarloResult(ctypes.Structure):
    _fields_ = [("price", ctypes.c_double), ("standard_error", ctypes.c_double), ("lower_95", ctypes.c_double), ("upper_95", ctypes.c_double)]

BOND_ARGS = [ctypes.c_double] * 3 + [ctypes.c_int] * 2
OPTION_ARGS = [ctypes.c_double] * 5 + [ctypes.c_int]

lib.qr_bond_price.argtypes = BOND_ARGS + [ctypes.POINTER(ctypes.c_double)]
lib.qr_bond_analytics.argtypes = BOND_ARGS + [ctypes.POINTER(BondAnalytics)]
lib.qr_option_analytics.argtypes = OPTION_ARGS + [ctypes.POINTER(OptionAnalytics)]
lib.qr_monte_carlo.argtypes = OPTION_ARGS + [ctypes.c_int, ctypes.c_uint, ctypes.POINTER(MonteCarloResult)]

lib.qr_bond_analytics.restype = ctypes.c_int
lib.qr_option_analytics.restype = ctypes.c_int
lib.qr_monte_carlo.restype = ctypes.c_int

def call_native(function, result_type, *args):
    output = result_type()
    status = function(*args, ctypes.byref(output))

    if status == 1:
        raise ValueError("Invalid financial parameters")

    if status != 0:
        raise RuntimeError("C++ calculation failed")

    return output

def bond_price(face_value, coupon_rate, yield_rate, periods, payments_per_year=2):
    return call_native(lib.qr_bond_price, ctypes.c_double, face_value, coupon_rate, yield_rate, periods, payments_per_year).value

def bond_analytics(face, coupon, yield_rate, periods, frequency = 2):
    return call_native(lib.qr_bond_analytics, BondAnalytics, face, coupon, yield_rate, periods, frequency)

def option_analytics(spot, strike, rate, volatility, time, type = 0):
    return call_native(lib.qr_option_analytics, OptionAnalytics, spot, strike, rate, volatility, time, type)

def monte_carlo(spot, strike, rate, volatility, time, type = 0, simulations = 100000, seed = 42):
    return call_native(lib.qr_monte_carlo, MonteCarloResult, spot, strike, rate, volatility, time, type, simulations, seed)

if __name__ == "__main__":
    price = bond_price(1000.0, 0.05, 0.06, 10, 2)

    print(f"C++ bond price: ${price:.4f}")

    bond = bond_analytics(1000, 0.05, 0.06, 10)

    print("Bond:", bond.price)
    print("Duration:", bond.modified_duration)
    print("Convexity:", bond.convexity)

    option = option_analytics(100, 100, 0.05, 0.20, 1)

    print("\nOption:", option.price)
    print("Delta:", option.delta)

    mc = monte_carlo(100, 100, 0.05, 0.20, 1)

    print("\nMonte Carlo:", mc.price)
    print("Standard error:", mc.standard_error)
    print("95% CI:", mc.lower_95, mc.upper_95)