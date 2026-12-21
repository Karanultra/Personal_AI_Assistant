cmake_minimum_required(VERSION 3.24)
project(capture_host LANGUAGES CXX)
if(NOT WIN32 OR NOT MSVC OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
    message(FATAL_ERROR "Select the MSVC Windows x64 toolchain.")
endif()
if(CMAKE_VS_WINDOWS_TARGET_PLATFORM_VERSION AND
   CMAKE_VS_WINDOWS_TARGET_PLATFORM_VERSION VERSION_LESS "10.0.19041.0")
    message(FATAL_ERROR "Windows SDK 10.0.19041.0 or later is required.")
endif()
add_executable(capture_host WIN32 main.cpp frames.cpp frames.hpp ../common/channel.hpp)
set_target_properties(capture_host PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "$<1:${CMAKE_BINARY_DIR}>")
target_compile_features(capture_host PRIVATE cxx_std_20)
target_compile_definitions(capture_host PRIVATE
    WIN32_LEAN_AND_MEAN NOMINMAX UNICODE _UNICODE _WIN32_WINNT=0x0A00)
target_compile_options(capture_host PRIVATE /permissive- /W4 /EHsc /utf-8 /bigobj /guard:cf)
target_link_options(capture_host PRIVATE /guard:cf /DYNAMICBASE /NXCOMPAT)
target_link_libraries(capture_host PRIVATE windowsapp CoreMessaging d3d11 dxgi user32 shell32 ole32)
