idf_component_register(
    SRCS "crab_link.c" "main.cc"
    INCLUDE_DIRS "."
    REQUIRES esp_driver_uart esp_driver_gpio esp_timer
)
