# Light to bloom

A stepper motor turns an LDR to match the local wind direction. The amount of
light it receives controls how far a flower opens in a web page.

- **[Pico Wi-Fi version](en/code/light-to-bloom-wifi/README.md):** the Pico 2 W
  gets weather, controls the motor and serves the page. The browser downloads
  the flower images directly from the GitHub repository.
- **[Original USB version](en/code/light-to-bloom/README.md):** kept for rollback.
  A Windows, macOS or Raspberry Pi host runs the weather and web app; the Pico
  handles the motor and sensor over USB.
- **[Flower images](en/images/flowers/):** five illustrations embedded using raw
  GitHub file URLs. GitHub Pages is not used; the Pico serves the web page.
- **[Wiring files](en/resources/light-to-bloom-wiring/README.md):** earlier diagrams
  show an LED. The current build omits it and mounts the LDR on the motor instead.

The hardware is a Pico 2 W, 5 V 28BYJ-48 motor with a ULN2003 driver, LDR and
10 kΩ resistor. Use an external light source; no LED is driven by the Pico.

The teacher prepares a private `connection.py` containing Wi-Fi credentials and
the webpage-serving code. That filename is ignored by Git; only the placeholder
`connection.example.py` is included here. Students work in `main.py`.

## Contributing and licence

See [CONTRIBUTING.md](CONTRIBUTING.md) and [LICENCE.md](LICENCE.md).
Third-party Fritzing parts have their own credits and licence files in
`en/resources/light-to-bloom-wiring/parts/`.
