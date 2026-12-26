#include "options.hpp"

#include <iostream>
#include <cmath>
#include <cassert>


void test_greeks_numerically() {
    using derivatives::OptionType;
    OptionType types[] = {
        OptionType::Call,
        OptionType::Put
    };
    for (OptionType type : types) {
        auto price_at = [type](double s, double r, double v, double t) {
            return derivatives::black_scholes_price(s, 100.0, r, v, t, type);
        };
        auto greeks = derivatives::black_scholes_greeks(100.0, 100.0, 0.05, 0.20, 1.0, type);
        double hs = 0.01;
        double h = 0.0001;
        double base = price_at(100.0, 0.05, 0.20, 1.0);
        double up = price_at(100.0 + hs, 0.05, 0.20, 1.0);
        double down = price_at(100.0 - hs, 0.05, 0.20, 1.0);
        double delta = (up - down) / (2 * hs);
        double gamma = (up - 2 * base + down) / (hs * hs);
        double vega = (price_at(100.0, 0.05, 0.20 + h, 1.0) - price_at(100.0, 0.05, 0.20 - h, 1.0)) / (2 * h);
        double theta = -(price_at(100.0, 0.05, 0.20, 1.0 + h) - price_at(100.0, 0.05, 0.20, 1.0 - h)) / (2 * h);
        double rho = (price_at(100.0, 0.05 + h, 0.20, 1.0) - price_at(100.0, 0.05 - h, 0.20, 1.0)) / (2 * h);

        assert(std::abs(delta - greeks.delta) < 1e-4);
        assert(std::abs(gamma - greeks.gamma) < 1e-4);
        assert(std::abs(vega - greeks.vega) < 1e-4);
        assert(std::abs(theta - greeks.theta) < 1e-4);
        assert(std::abs(rho - greeks.rho) < 1e-4);
    }
    std::cout << "Numerical Greeks tests passed.\n";
}

int main() {
    double call = derivatives::black_scholes_price(100.0, 100.0, 0.05, 0.20, 1.0, derivatives::OptionType::Call);
    double put = derivatives::black_scholes_price(100.0, 100.0, 0.05, 0.20, 1.0, derivatives::OptionType::Put);
    
    assert(std::abs(call - 10.45058357) < 1e-6);
    assert(std::abs(put - 5.57352602) < 1e-6);
    std::cout << "Call price: " << call << "\n";
    std::cout << "Put price: " << put << "\n";
    std::cout << "Black-Scholes tests passed.\n";

    auto greeks = derivatives::black_scholes_greeks(100.0, 100.0, 0.05, 0.20, 1.0, derivatives::OptionType::Call);
    
    assert(std::abs(greeks.delta - 0.63683065) < 1e-6);
    assert(std::abs(greeks.gamma - 0.01876202) < 1e-6);
    assert(std::abs(greeks.vega - 37.52403469) < 1e-6);
    std::cout << "Delta: " << greeks.delta << "\n";
    std::cout << "Gamma: " << greeks.gamma << "\n";
    std::cout << "Vega: " << greeks.vega << "\n";
    std::cout << "Theta: " << greeks.theta << "\n";
    std::cout << "Rho: " << greeks.rho << "\n";

    int sample_sizes[] = {1000, 10000, 100000, 1000000};
    for (int n : sample_sizes) {
        auto result = derivatives::monte_carlo_estimate(100.0, 100.0, 0.05, 0.20, 1.0, derivatives::OptionType::Call, n);
        std::cout << "\nSimulations: " << n << "\n";
        std::cout << "Estimated price: " << result.price << "\n";
        std::cout << "Standard error: " << result.standard_error << "\n";
        std::cout << "95% confidence interval: [" << result.lower_95 << ", " << result.upper_95 << "]\n";
        std::cout << "Absolute error: " << std::abs(result.price - call) << "\n";
    }

    test_greeks_numerically();
    
    return 0;
}