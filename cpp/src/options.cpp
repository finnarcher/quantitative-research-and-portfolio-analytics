#include "options.hpp"
#include <cmath>
#include <stdexcept>
#include <random>
#include <algorithm>

namespace derivatives {
    
    double normal_cdf(double x) {
        return 0.5 * std::erfc(-x / std::sqrt(2.0));
    }

    double normal_pdf(double x) {
        constexpr double PI = 3.14159265358979323846;
        return std::exp(-0.5 * x * x) / std::sqrt(2.0 * PI);
    }

    double calculate_d1(
        double spot,
        double strike,
        double risk_free_rate,
        double volatility,
        double time_to_expiry
    ) {
        if (spot <= 0 || strike <= 0 || volatility <= 0 || time_to_expiry <= 0) {
            throw std::invalid_argument("Invalid option parameters");
        }
        return (std::log(spot / strike) + (risk_free_rate + volatility * volatility / 2.0) * time_to_expiry) / (volatility * std::sqrt(time_to_expiry));
    }

    double black_scholes_price(
        double spot,
        double strike,
        double risk_free_rate,
        double volatility,
        double time_to_expiry,
        OptionType type
    ) {
        double d1 = calculate_d1(spot, strike, risk_free_rate, volatility, time_to_expiry);
        double d2 = d1 - volatility * std::sqrt(time_to_expiry);
        double discounted_strike = strike * std::exp(-risk_free_rate * time_to_expiry);
        if (type == OptionType::Call) {
            return spot * normal_cdf(d1) - discounted_strike * normal_cdf(d2);
        }
        return discounted_strike * normal_cdf(-d2) - spot * normal_cdf(-d1);
    }

    OptionGreeks black_scholes_greeks(
        double spot,
        double strike,
        double risk_free_rate,
        double volatility,
        double time_to_expiry,
        OptionType type
    ) {
        double d1 = calculate_d1(spot, strike, risk_free_rate, volatility, time_to_expiry);
        double sqrt_t = std::sqrt(time_to_expiry);
        double d2 = d1 - volatility * sqrt_t;
        double density = normal_pdf(d1);
        double discounted_strike = strike * std::exp(-risk_free_rate * time_to_expiry);
        OptionGreeks greeks;
        greeks.gamma = density / (spot * volatility * sqrt_t);
        greeks.vega = spot * density * sqrt_t;
        double theta_common = -spot * density * volatility / (2.0 * sqrt_t);
        if (type == OptionType::Call) {
            greeks.delta = normal_cdf(d1);
            greeks.theta = theta_common - risk_free_rate * discounted_strike * normal_cdf(d2);
            greeks.rho = time_to_expiry * discounted_strike * normal_cdf(d2);
        } else {
            greeks.delta = normal_cdf(d1) - 1.0;
            greeks.theta = theta_common + risk_free_rate * discounted_strike * normal_cdf(-d2);
            greeks.rho = -time_to_expiry * discounted_strike * normal_cdf(-d2);
        }
        return greeks;
    }

    MonteCarloResult monte_carlo_estimate(
        double spot,
        double strike,
        double risk_free_rate,
        double volatility,
        double time_to_expiry,
        OptionType type,
        int simulations,
        unsigned int seed
    ) {
        if (spot <= 0 || strike <= 0 || volatility <= 0 || time_to_expiry <= 0 || simulations < 2) {
            throw std::invalid_argument("Invalid simulation parameters");
        }
        std::mt19937_64 generator(seed);
        std::normal_distribution<double> normal(0.0, 1.0);

        double drift = (risk_free_rate - 0.5 * volatility * volatility) * time_to_expiry;
        double diffusion = volatility * std::sqrt(time_to_expiry);
        double mean = 0.0;
        double m2 = 0.0;

        for (int i = 1; i <= simulations; ++i) {
            double z = normal(generator);
            double terminal_price = spot * std::exp(drift + diffusion * z);
            double payoff;
            if (type == OptionType::Call) {
                payoff = std::max(terminal_price - strike, 0.0);
            } else {
                payoff = std::max(strike - terminal_price, 0.0);
            }
            double delta = payoff - mean;
            mean += delta / i;
            double delta2 = payoff - mean;
            m2 += delta * delta2;
        }
        double sample_variance = m2 / (simulations - 1);
        double discount = std::exp(-risk_free_rate * time_to_expiry);
        double price = discount * mean;
        double standard_error = discount * std::sqrt(sample_variance / simulations);
        double margin = 1.96 * standard_error;
        return {price, standard_error, price - margin, price + margin};
    }
}