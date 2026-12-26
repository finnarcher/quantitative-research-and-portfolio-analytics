#include "fixed_income.hpp"
#include <iostream>
#include <cmath>
#include <cassert>

int main() {
    double result = fixed_income::present_value(100.0, 0.05, 2);
    assert(std::abs(result - 90.70294785) < 1e-6);
    std::cout << "Present value: " << result << "\n";
    std::cout << "Present value test passed.\n";

    double par = fixed_income::bond_price(1000.0, 0.05, 0.05, 10, 2);
    double discount = fixed_income::bond_price(1000.0, 0.05, 0.06, 10, 2);
    double premium = fixed_income::bond_price(1000.0, 0.05, 0.04, 10, 2);

    assert(std::abs(par - 1000.0) < 1e-6);
    assert(discount < 1000.0);
    assert(premium > 1000.0);

    std::cout << "Par bond: " << par << "\n";
    std::cout << "Discount bond: " << discount << "\n";
    std::cout << "Premium bond: " << premium << "\n";
    std::cout << "Bond pricing tests passed.\n";

    double ytm = fixed_income::yield_to_maturity(discount, 1000.0, 0.05, 10, 2);
    assert(std::abs(ytm - 0.06) < 1e-8);
    double par_ytm = fixed_income::yield_to_maturity(par, 1000.0, 0.05, 10, 2);
    assert(std::abs(par_ytm - 0.05) < 1e-8);
    std::cout << "Yield to maturity: " << ytm * 100 << "%\n";
    std::cout << "Yield calculation tests passed.\n";

    double duration = fixed_income::macaulay_duration(1000.0, 0.0, 0.05, 10, 2);
    assert(std::abs(duration - 5.0) < 1e-8);
    std::cout << "Zero-coupon duration: " << duration << "\n";
    std::cout << "Modified duration: " << fixed_income::modified_duration(1000.0, 0.05, 0.05, 10, 2) << "\n";
    std::cout << "Convexity: " << fixed_income::bond_convexity(1000.0, 0.05, 0.05, 10, 2) << "\n";

    double base_yield = 0.05;
    double h = 0.0001;
    double base_price = fixed_income::bond_price(1000.0, 0.05, base_yield, 10, 2);
    double price_up = fixed_income::bond_price(1000.0, 0.05, base_yield + h, 10, 2);
    double price_down = fixed_income::bond_price(1000.0, 0.05, base_yield - h, 10, 2);
    double numerical_duration = -(price_up - price_down) / (2 * h * base_price);
    double numerical_convexity = (price_up - 2 * base_price + price_down) / (h * h * base_price);
    double analytical_duration = fixed_income::modified_duration(1000.0, 0.05, base_yield, 10, 2);
    double analytical_convexity = fixed_income::bond_convexity(1000.0, 0.05, base_yield, 10, 2);
    
    assert(std::abs(numerical_duration - analytical_duration) < 1e-5);
    assert(std::abs(numerical_convexity - analytical_convexity) < 1e-4);
    std::cout << "Numerical differentiation tests passed.\n";

    double shocks[] = {-0.01, 0.01};

    for (double shock : shocks) {
        double shocked_price = fixed_income::bond_price(1000.0, 0.05, base_yield + shock, 10, 2);
        double actual_change = shocked_price / base_price - 1;
        double duration_change = -analytical_duration * shock;
        double convexity_change = duration_change + 0.5 * analytical_convexity * shock * shock;

        std::cout << "\nYield shock: " << shock * 100 << "%\n";
        std::cout << "Actual change: " << actual_change * 100 << "%\n";
        std::cout << "Duration estimate: " << duration_change * 100 << "%\n";
        std::cout << "Convexity estimate: " << convexity_change * 100 << "%\n";

        assert(std::abs(actual_change - convexity_change) < std::abs(actual_change - duration_change));
    }
    return 0;
}