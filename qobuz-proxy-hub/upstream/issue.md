**Local backend: tracks start after the whole file is downloaded (6 s median, up to 42 s on a Pi). Proposal: streaming decode**

### What was wrong (user's point of view)
With the `local` backend on a Raspberry Pi 5 (Wi-Fi, FLAC 16/44.1, v1.7.2 then 1.7.8), picking a track in the Qobuz app took a **median of 6.1 s before sound** (59 starts over a week, max 42 s). Pressing "next" usually downloaded the track again even when it had been prefetched.

### Why it happens
- `LocalAudioBackend._download()` reads the whole FLAC (`response.read()`, new `ClientSession` each time), then `soundfile` decodes all of it; playback starts only after both. Getting the URL takes 0.1–0.8 s and decoding 0.5 s; the download is the rest.
- The next track gets armed 2–3 times per track (`on_next_track_info_changed` / re-arms); each `set_next_track()` → `clear_next_track()` cancels the running download and restarts it.
- Minor: after "No next track available", the PortAudio stream keeps running and counts idle silence as underruns (~49,000 warnings/week in our journal).

### Approach we tested
In `backends/local/` only, opt-out with `QOBUZPROXY_LOCAL_STREAMING=0`, and only when `ffmpeg` is on the PATH (otherwise the current path is used unchanged):
- `progressive.py`: the HTTP body is piped into `ffmpeg -f flac -i pipe:0 -f f32le pipe:1`; PCM is appended to an array pre-sized from the FLAC STREAMINFO. The object duck-types the decoded numpy array (`len`, `shape`, slicing), so the feeding loop barely changes; it waits when it catches up with the decoder. Playback starts after 1 s is decoded.
- Shared keep-alive `ClientSession`, 15 s stall timeout, resume with an HTTP `Range` request after a network error.
- Small cache of decoded tracks (400 MB cap) keyed by `(track_id, sample_rate, bit_depth)`: re-arming the same next track or skipping to it reuses the running/finished download.
- Non-FLAC prefetch (Qobuz sometimes serves an MP3 fallback) falls back to the whole-file download.
- Stream paused at natural track end, so idle time is not counted as underruns.

### Results (same Pi, 3 days of normal listening)
- 31 starts: **median 0.20 s, max 0.7 s** (was 6.1 s / 42 s); "next" on a prefetched track: instant.
- 76 gapless transitions, no interruption, no failed download; decoded frame counts identical to the soundfile path.
- Memory 428 MB RSS (cache), CPU ~0–4 %.
- Existing 851 tests pass (the legacy tests run with streaming off via a conftest fixture), plus 7 new tests (slow server, connection cut + Range resume, gapless into a still-downloading track, re-arm without re-download, non-FLAC fallback).

### Code
Patch against 1.7.8 (`12f76a2`), applies cleanly: https://github.com/rulio12-xxx/qobuz-camilladsp-pi/blob/main/qobuz-proxy-hub/upstream/0001-local-streaming-playback.patch

Following CONTRIBUTING, I'm opening this issue first since it touches a backend. If the approach suits you, I'm happy to split it into small PRs (e.g. 1. idle underruns, 2. no restart on re-arm, 3. streaming decode) or change anything (ffmpeg dependency in the Docker image, opt-in instead of opt-out, cache size…).
