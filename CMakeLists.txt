# SPDX-License-Identifier: GPL-3.0-or-later
cmake_minimum_required(VERSION 3.16)
project(mARScom_modem CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

# Match the separate rounding of the serial conformance reference on ARM64.
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  add_compile_options(-fno-fast-math -ffp-contract=off)
endif()

find_package(Threads REQUIRED)

set(APPC_DIR ${CMAKE_CURRENT_SOURCE_DIR}/third_party/m110b-appc)
add_library(appc STATIC
  ${APPC_DIR}/src/appc_rx.cpp ${APPC_DIR}/src/appc_tx.cpp ${APPC_DIR}/src/dsp.cpp
  ${APPC_DIR}/src/fec.cpp ${APPC_DIR}/src/turbo.cpp ${APPC_DIR}/src/chanest.cpp ${APPC_DIR}/src/paramchan.cpp ${APPC_DIR}/src/tables.cpp ${APPC_DIR}/src/wav.cpp)
target_include_directories(appc PUBLIC ${APPC_DIR}/src)
target_compile_options(appc PRIVATE -Wall -Wextra)
add_executable(appc_rx ${APPC_DIR}/tools/appc_rx.cpp)
target_link_libraries(appc_rx PRIVATE appc)
# Its table checks, known answers measured on real air, and loopback of every mode
# (appc_test). The channel simulator is test-only.
add_executable(appc_test ${APPC_DIR}/tests/test_appc.cpp ${APPC_DIR}/src/channel.cpp)
target_link_libraries(appc_test PRIVATE appc Threads::Threads)
# WAV writer used by gale-tx. It writes a file and keys no radio.
add_executable(appc_tx ${APPC_DIR}/tools/appc_tx.cpp ${APPC_DIR}/src/channel.cpp)
target_link_libraries(appc_tx PRIVATE appc)


# The upstream 110A/D project has its own project-level build options.
# Build it separately with -S third_party/m110-modem.
add_library(modem_dsp INTERFACE)
target_include_directories(modem_dsp INTERFACE src)
foreach(tool bench_channel channel_cut s5066_appa_test)
  add_executable(${tool} tests/${tool}.cpp)
  target_link_libraries(${tool} PRIVATE modem_dsp Threads::Threads)
endforeach()
include(CTest)
if(BUILD_TESTING)
  add_test(NAME appa COMMAND s5066_appa_test)
  add_test(NAME channel COMMAND bench_channel 8000000 1)
endif()
if(BUILD_TESTING)
  add_test(NAME appc_quick COMMAND appc_test --quick)
  find_package(Python3 COMPONENTS Interpreter REQUIRED)
  foreach(test appa_tx m110a_check payload archive_check)
    add_test(NAME ${test} COMMAND "${Python3_EXECUTABLE}" -IB
      "${CMAKE_CURRENT_SOURCE_DIR}/tests/test_${test}.py")
  endforeach()
endif()

option(MODEM_AIR "Test both sibling projects built by build.sh" OFF)
if(BUILD_TESTING AND MODEM_AIR)
  add_test(NAME air_preflight COMMAND "${Python3_EXECUTABLE}" -IB
    "${CMAKE_CURRENT_SOURCE_DIR}/tests/test_air.py" "${CMAKE_BINARY_DIR}/..")
  set_tests_properties(air_preflight PROPERTIES TIMEOUT 180 LABELS "modem")
endif()
