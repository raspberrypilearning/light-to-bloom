# Water lily

A pink water lily on a pond, modelled and textured entirely in code with
[three.js](https://threejs.org/). Its sepals, petals and stamens open and close
in sequence, as a real water lily does each morning and afternoon.

Open `index.html` in a browser. It loads three.js 0.170.0 from jsDelivr, so it
needs an internet connection, but no build step or local server.

## Controls

- **Open / Close**, or press Space.
- Drag the slider to set how open the flower is.
- **Day cycle** opens and closes the flower repeatedly.
- Drag, or use the arrow keys, to look around. Scroll, pinch or press + and −
  to zoom.
- The button in the top-right corner pauses the water, breeze and other
  ambient motion. If your system is set to reduce motion, the page starts
  paused with the flower open.

Another script on the page, or the browser console, can drive the flower:

```js
lily.open();     // open fully
lily.close();    // close into a bud
lily.set(0.4);   // move to 40% open
lily.openness;   // current value, from 0 to 1
```

## How it works

- **Petals and sepals** are parametric surfaces rebuilt every frame from a bend
  profile along the midrib and a cupped cross-section. In the bud, each layer
  wraps a scaled copy of the same teardrop shape, so the petals nest without
  intersecting. Opening blends each petal towards its open shape, outer petals
  first.
- **Textures** for the petal veins and colour, lily pads and water ripples are
  generated on the GPU at start-up. There are no image files.
- **Translucency**: the petal material adds light passing through from behind,
  so backlit petals glow.
- **Scene**: a procedural sky and low sun light the pond. The water uses a
  planar reflection with animated ripples. Depth of field, bloom and film grain
  finish the image. On slower machines it lowers the resolution automatically.

## Pico sensor mode

The Pico Wi-Fi project uses this same scene with sensor mode enabled. Build its
page with `python3 en/resources/three-flower/build_sensor_page.py` from the repository root.
The generated file is `en/resources/light-to-bloom-wifi/index.html`.

Sensor mode hides the controls and disables manual opening and the day cycle.
It reads `/data`: `light` (0–1) controls openness and `wind_direction` (degrees)
controls the camera bearing. Dragging still works; after a two-second pause,
the camera slowly returns to the wind bearing while preserving height and zoom.
A failed sensor request holds the last valid values and retries. The standalone
demo can also enable this mode with `?sensor=1` when served alongside `/data`.

Sensor readings are polled at up to 10 Hz while the tab is visible. Flower motion
uses the same 0.12-second smoothing time constant for opening and closing, so it
continues between readings instead of stopping at every network update. Sensor
mode keeps checking rendering performance after startup and after view changes.
