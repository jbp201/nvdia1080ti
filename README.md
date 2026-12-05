# nvdia1080ti
为nvdia1080ti电脑做游戏优化的一个项目

## Pascal frame-pacing lab

A dependency-free offline diagnostic for an opt-in Direct3D 12 compatibility renderer, tested with a GTX 1080 Ti host. It distinguishes real and interpolated **successful DXGI Present submissions** and measures how evenly they are spaced. This is **not a game download, a graphics driver, or a claimed FPS boost**. It contains no game code, content, binaries, saves, captures, or recorded traces.

* [Research milestone: measuring 2× submission cadence](docs/cadence-baseline.md)
* Run `python -B -m unittest discover -s tests -v` (Python 3.10+). Fixtures are generated from scratch.
* For an **already collected, local** CSV with columns `event,elapsed_us,kind` (`real` or `generated`), `python src/cadence.py <path-to-your-trace> --window 60 100`. This script neither collects telemetry nor contacts the network. Use a full, contiguous, scene-matched trace, not a loading screen or a menu. Output timestamps do not describe monitor scanout or input lag.

The reference integrations are [VIctory-GTX1080Ti](https://github.com/Mikulovefirefly/VIctory-GTX1080Ti) and [HelixSR](https://github.com/lonewolf0622/HelixSR). No upstream affiliation implied. The tool here uses independently written Python and synthetic tests; no redistribution of either integration is needed.

Experimental topic: [screen-space HUD must be validated after frame interpolation](docs/hud-after-framegen.md). This is a synthetic GPU pixel result, not a game FPS improvement.
