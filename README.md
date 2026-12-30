# VLL (Very Low Latency): A Bounded-Error Video Codec with Lower Frame Latency than x264 on Gigabit Links
Andres Sebastian Pirolo, 2026. Version 1.1. Concept DOI: https://doi.org/10.5281/zenodo.25777495. Replaces the design of VLL-Codec v1.0 (https://doi.org/10.5281/zenodo.18773118).

An integer-only video codec in one C++17 file. It spends bandwidth to save time and guarantees a maximum error per sample (0 = lossless).

| 720p, 1 Gbit/s link (model) | VLL | x264 ultrafast |
|---|---|---|
| Camera, lossless | **13.7 ms**, 370 Mbit/s | 21.8 ms, 368 Mbit/s |
| Camera, 50 dB | **11.2 ms**, 273 Mbit/s | 18.4 ms, 251 Mbit/s |
| Camera, 41 dB | **8.3 ms**, 163 Mbit/s | 9.9 ms, 91 Mbit/s |

Mean of encoding, link and decoding, two Xeon cores. Capture, display and network round trip are not included. On slow links x264 is the better choice.

Changing QR codes drawn on screen, all lossless:

| 720p, new code in every frame | VLL | x264 ultrafast |
|---|---|---|
| One version 40 code | **2.8 ms**, 34 kB per frame | 6.4 ms, 179 kB |
| Wall of 21 version 40 codes | **7.3 ms**, 151 kB | 19.5 ms, 934 kB |

For face and object recognition VLL is not more efficient than x264; see section 5 of the paper.

## Build and run
Linux x86-64, with the development packages of zstd, x264 and FFmpeg:

    g++ -O3 -march=native -std=c++17 code/vll.cpp -o vll -lzstd -pthread
    g++ -O2 code/x264_latency.cpp -o xl -lx264 -lavcodec -lavutil
    ./vll input.yuv 1280 720 5 60 4 6 decoded.yuv

Arguments: raw YUV 4:2:0 file, width, height, maximum error, key interval, strips, mode. The program encodes, decodes, checks both reconstructions and prints one line per frame.

## Reproduce
Run from this folder: `python3 code/benchmark.py`, `python3 code/frames.py`, `python3 code/make_tables_figures.py`.

Clips, from https://media.xiph.org/video/derf/ (not included):
- `stockholm.yuv`: first 120 frames of 720p5994_stockholm_ter.y4m. SHA-256 877a685b8dcfa7412e2ec57a7cbc439c7523b04976386694dae506b9920c9223
- `csgo.yuv`: first 120 frames of CSGO.y4m (Twitch), centred 1280x720 crop. SHA-256 e20d9ba86651a46c2ff4d8f06827946faec4cfaf0f4a20361568aa96b17053b6
- `pan6.yuv`: frames 0, 6, 12, ... of `stockholm.yuv`.

`results/preliminary_run.txt` holds the run of x264 with CRF 4 quoted in the text, among other settings.

QR codes and recognition (section 5). Run inside `code/vision`:

    g++ -O3 -march=native -std=c++17 ../vll.cpp -o vll -lzstd -pthread
    g++ -O2 x264_output.cpp -o xo -lx264 -lavcodec -lavutil
    g++ -O2 av1_latency.cpp -o aoml -laom
    python3 gen.py && python3 gen2.py && python3 qrfin.py

Needs libaom, numpy, opencv-python, qrcode and zxing-cpp. `rec.py` also needs the ORL faces in `orl/` and the SFace and YuNet networks of OpenCV Zoo; `det.py` needs YOLO11n and the camera clips. None of them is included. Console output is in Spanish.

## Contributing
See `CONTRIBUTING.md`. Wanted: comparison with hardware encoders, recovery after packet loss, ARM builds, finer motion.

## License
Manuscript, its LaTeX source, tables and figures: CC BY-NC-ND 4.0. Code and data: PolyForm Noncommercial 1.0.0. This is source-available software, not open source. Commercial licenses: andrespirolo@gmail.com
