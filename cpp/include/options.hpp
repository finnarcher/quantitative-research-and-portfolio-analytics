#pragma once

namespace derivatives {

    enum class OptionType {Call, Put};

    double black_scholes_price(
        double spot,
        double strike,
        double risk_free_rate,
        double volatility,
        double time_to_expiry,
        OptionType type
    );

    struct OptionGreeks {
        double delta;
        double gamma;
        double vega;
        double theta;
        double rho;
    };

    OptionGreeks black_scholes_greeks(
        double spot,
        double strike,
        double risk_free_rate,
        double volatility,
        double time_to_expiry,
        OptionType type
    );

    struct MonteCarloResult {
        double price;
        double standard_error;
        double lower_95;
        double upper_95;
    };

    MonteCarloResult monte_carlo_estimate(
        double spot,
        double strike,
        double risk_free_rate,
        double volatility,
        double time_to_expiry,
        OptionType type,
        int simulations,
        unsigned int seed = 42
    );
}