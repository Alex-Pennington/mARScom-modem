#include <cstdio>
#include "turbo.h"
int main() { for (auto r : {appc::Rate::R3200, appc::Rate::R6400, appc::Rate::R9600}) std::printf("TAB %.17g\n", appc::SymbolMap(r).posterior_var(0.1)); }
