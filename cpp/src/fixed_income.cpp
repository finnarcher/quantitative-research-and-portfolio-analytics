#include "fixed_income.hpp"
#include <cmath>
#include <stdexcept>

namespace fixed_income {
    double present_value(double cash_flow, double discount_rate, int periods) {
        if (discount_rate <= -1.0 || periods < 0) {
            throw std::invalid_argument("Invalid discount parameters");
        }
        return cash_flow / std::pow(1.0 + discount_rate, periods);
    }

    double bond_price(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year
    ) {
        if (face_value <= 0 || annual_coupon_rate < 0 || periods <= 0 || payments_per_year <= 0) {
            throw std::invalid_argument("Invalid bond parameters");
        }
        double coupon = face_value * annual_coupon_rate / payments_per_year;
        double period_yield = annual_yield / payments_per_year;
        double price = present_value(face_value, period_yield, periods);
        for (int t = 1; t <= periods; ++t) {
            price += present_value(coupon, period_yield, t);
        }
        return price;
    }

    double yield_to_maturity(
        double market_price,
        double face_value,
        double annual_coupon_rate,
        int periods,
        int payments_per_year
    ) {
        if (market_price <= 0 || payments_per_year <= 0) {
            throw std::invalid_argument("Invalid yield parameters");
        }

        double lower = -0.99 * payments_per_year;
        double upper = 1.0;
        auto price_at = [&](double yield) {
            return bond_price(face_value, annual_coupon_rate, yield, periods, payments_per_year);
        };

        if (price_at(lower) < market_price || price_at(upper) > market_price) {
            throw std::runtime_error("Yield is outside search bounds");
        }

        for (int i = 0; i < 100; ++i) {
            double mid = (lower + upper) / 2.0;
            if (upper - lower < 1e-10) {
                return mid;
            }
            if (price_at(mid) > market_price) {
                lower = mid;
            } else {
                upper = mid;
            }
        }
        throw std::runtime_error("Yield solver did not converge");
    }

    double macaulay_duration(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year
    ) {
        double price = bond_price(face_value, annual_coupon_rate, annual_yield, periods, payments_per_year);
        double coupon = face_value * annual_coupon_rate / payments_per_year;
        double period_yield = annual_yield / payments_per_year;
        double weighted_time = 0.0;
        for (int t = 1; t <= periods; ++t) {
            double cash_flow = coupon;
            if (t == periods) {
                cash_flow += face_value;
            }
            double pv = present_value(cash_flow, period_yield, t);
            double time = static_cast<double>(t) / payments_per_year;
            weighted_time += time * pv;
        }
        return weighted_time / price;
    }

    double modified_duration(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year
    ) {
        return macaulay_duration(face_value, annual_coupon_rate, annual_yield, periods, payments_per_year) / (1.0 + annual_yield / payments_per_year);
    }

    double bond_convexity(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year
    ) {
        double price = bond_price(face_value, annual_coupon_rate, annual_yield, periods, payments_per_year);
        double coupon = face_value * annual_coupon_rate / payments_per_year;
        double period_yield = annual_yield / payments_per_year;
        double weighted_curvature = 0.0;
        for (int t = 1; t <= periods; ++t) {
            double cash_flow = coupon;
            if (t == periods) {
                cash_flow += face_value;
            }
            double pv = present_value(cash_flow, period_yield, t);
            weighted_curvature += pv * static_cast<double>(t) * (t + 1);
        }
        double denominator = payments_per_year * (1.0 + period_yield);
        return weighted_curvature / (price * denominator * denominator);
    }
}