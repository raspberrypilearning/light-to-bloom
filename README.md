# Light to bloom

Start with the [nine-page learner project](en/step_1.md). The [starter download](en/resources/light-to-bloom-starter.zip) contains the three files to prepare for learners. The [completed learner program](en/code/project-name-complete/main.py) includes the optional smoothing exercise and the wind-controlled camera from step 8.

In the Pico Wi-Fi project, a stationary LDR controls how far a Three.js flower
opens. The local wind direction sets the camera bearing.

- **[Pico Wi-Fi version](en/code/light-to-bloom-wifi/README.md):** the Pico 2 W
  reads the LDR on GP26, fetches weather and serves the page. The browser
  renders the flower. The build uses an LDR and a 10 kΩ resistor.
- **[Original USB version](en/code/light-to-bloom/README.md):** kept for rollback.
  A Windows, macOS or Raspberry Pi host runs the weather and web app; the Pico
  handles the motor and sensor over USB.
- **[Flower images](en/images/flowers/):** illustrations for the original project.
- **[Wiring files](en/resources/light-to-bloom-wiring/README.md):** diagrams for
  the earlier motor build. The Wi-Fi version's README gives its LDR wiring.

The teacher prepares a private `connection.py` containing Wi-Fi credentials and
the webpage-serving code. That filename is ignored by Git; only the placeholder
`connection.example.py` is included here. Students work in `main.py`.

## Contributing and licence

See [CONTRIBUTING.md](CONTRIBUTING.md) and [LICENCE.md](LICENCE.md).
Third-party Fritzing parts have their own credits and licence files in
`en/resources/light-to-bloom-wiring/parts/`.
