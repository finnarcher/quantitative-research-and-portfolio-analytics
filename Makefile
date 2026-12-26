CXX := clang++
CXXFLAGS := -std=c++17 -Wall -Wextra -Wpedantic
CPPFLAGS := -Icpp/include

ifeq ($(shell uname -s),Darwin)
    SDK_PATH := $(shell xcrun --show-sdk-path)
    CPPFLAGS += -isystem "$(SDK_PATH)/usr/include/c++/v1"
endif

FIXED_INCOME_TEST := cpp/build/test_fixed_income
OPTIONS_TEST := cpp/build/test_options

.PHONY: all test clean

all: $(FIXED_INCOME_TEST) $(OPTIONS_TEST)

$(FIXED_INCOME_TEST): cpp/src/fixed_income.cpp cpp/tests/test_fixed_income.cpp cpp/include/fixed_income.hpp
	mkdir -p cpp/build
	$(CXX) $(CXXFLAGS) $(CPPFLAGS) cpp/src/fixed_income.cpp cpp/tests/test_fixed_income.cpp -o $@

$(OPTIONS_TEST): cpp/src/options.cpp cpp/tests/test_options.cpp cpp/include/options.hpp
	mkdir -p cpp/build
	$(CXX) $(CXXFLAGS) $(CPPFLAGS) cpp/src/options.cpp cpp/tests/test_options.cpp -o $@

test: all
	./$(FIXED_INCOME_TEST)
	./$(OPTIONS_TEST)

clean:
	rm -f $(FIXED_INCOME_TEST) $(OPTIONS_TEST) $(SHARED_LIB)

ifeq ($(shell uname -s),Darwin)
    SHARED_LIB := cpp/build/libquant.dylib
    SHARED_FLAGS := -dynamiclib
else
    SHARED_LIB := cpp/build/libquant.so
    SHARED_FLAGS := -shared
endif

LIB_SOURCES := cpp/src/fixed_income.cpp cpp/src/options.cpp cpp/src/bindings.cpp
LIB_HEADERS := cpp/include/fixed_income.hpp cpp/include/options.hpp

.PHONY: library

library: $(SHARED_LIB)

$(SHARED_LIB): $(LIB_SOURCES) $(LIB_HEADERS)
	mkdir -p cpp/build
	$(CXX) $(CXXFLAGS) $(CPPFLAGS) -O3 -fPIC $(SHARED_FLAGS) $(LIB_SOURCES) -o $@