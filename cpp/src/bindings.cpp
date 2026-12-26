#include "fixed_income.hpp"
#include "options.hpp"
#include <stdexcept>

template <typename Result, typename Function>
int write_result(Result* output, Function calculate) noexcept {
    if (output == nullptr) {
        return 1;
    }
    try {
        *output = calculate();
        return 0;
    } catch (const std::invalid_argument&) {
        return 1;
    } catch (...) {
        return 2;
    }
}

struct BondAnalytics {
    double price;
    double modified_duration;
    double convexity;
};

extern "C" int qr_bond_analytics(
    double face,
    double coupon,
    double yield,
    int periods,
    int frequency,
    BondAnalytics* output
) noexcept {
    return write_result(output, [&]() {
        return BondAnalytics{fixed_income::bond_price(face, coupon, yield, periods, frequency), fixed_income::modified_duration(face, coupon, yield, periods, frequency), fixed_income::bond_convexity(face, coupon, yield, periods, frequency)};
    });
}

derivatives::OptionType get_option_type(int type) {
    if (type == 0) {
        return derivatives::OptionType::Call;
    }
    if (type == 1) {
        return derivatives::OptionType::Put;
    }
    throw std::invalid_argument("Invalid option type");
}

struct OptionAnalytics {
    double price;
    double delta;
    double gamma;
    double vega;
    double theta;
    double rho;
};

extern "C" int qr_option_analytics(
    double spot,
    double strike,
    double rate,
    double volatility,
    double time,
    int type,
    OptionAnalytics* output
) noexcept {
    return write_result(output, [&]() {
        auto option_type = get_option_type(type);
        auto greeks = derivatives::black_scholes_greeks(spot, strike, rate, volatility, time, option_type);
        return OptionAnalytics{derivatives::black_scholes_price(spot, strike, rate, volatility, time, option_type), greeks.delta, greeks.gamma, greeks.vega, greeks.theta, greeks.rho};
    });
}

extern "C" int qr_monte_carlo(
    double spot,
    double strike,
    double rate,
    double volatility,
    double time,
    int type,
    int simulations,
    unsigned int seed,
    derivatives::MonteCarloResult* output
) noexcept {
    return write_result(output, [&]() {
        return derivatives::monte_carlo_estimate(spot, strike, rate, volatility, time, get_option_type(type), simulations, seed);
    });
}

extern "C" int qr_bond_price(
    double face_value,
    double coupon_rate,
    double yield,
    int periods,
    int payments_per_year,
    double* output
) noexcept {
    return write_result(output, [&]() {
        return fixed_income::bond_price(face_value, coupon_rate, yield, periods, payments_per_year);
    });
}