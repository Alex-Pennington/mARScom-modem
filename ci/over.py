"""Temporary: link ci/cabs_same.cpp over libm's cabs in appc_rx."""
s = open("CMakeLists.txt").read(); a = "target_link_libraries(appc_rx PRIVATE appc)\n"; assert a in s
open("CMakeLists.txt", "w").write(s.replace(a, a + "target_sources(appc_rx PRIVATE ci/cabs_same.cpp)\ntarget_compile_definitions(appc_rx PRIVATE OVERRIDE)\n"))
