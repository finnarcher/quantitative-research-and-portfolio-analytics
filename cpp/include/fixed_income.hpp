#pragma once

namespace fixed_income {

    double present_value(
        double cash_flow,
        double discount_rate,
        int periods
    );

    double bond_price(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year = 2
    );

    double yield_to_maturity(
        double market_price,
        double face_value,
        double annual_coupon_rate,
        int periods,
        int payments_per_year = 2
    );

    double macaulay_duration(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year = 2
    );

    double modified_duration(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year = 2
    );

    double bond_convexity(
        double face_value,
        double annual_coupon_rate,
        double annual_yield,
        int periods,
        int payments_per_year = 2
    );

}