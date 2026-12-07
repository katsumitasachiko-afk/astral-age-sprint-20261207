# Verification — The Crown of the Returning Star

Verified locally on 7 December 2026. Research was completed in `RESEARCH.md` before the first program was written. All production assets were generated here from the repository's own code; no assets, fonts, samples, external model/API output or rival files were downloaded.

## Final deliverables

| Property | Measured result |
| --- | --- |
| Entry title | ASTRAL AGE — The Crown of the Returning Star |
| MP4 duration | **60.000000 seconds**, both video and audio |
| Video | **H.264**, 1080×1920, yuv420p, square pixels, **24 fps**, **1,440 frames** |
| Audio | **AAC**, stereo, **44,100 Hz**, 60 seconds |
| `video.mp4` size | **24,827,631 bytes / 23.677 MiB**; below the 40 MiB production target and 100 MiB rule |
| `keyframes.jpg` | **JPEG, 1004×886**, eight panels in a 4×2 tile |
| Sheet size | **212,204 bytes / 207.230 KiB**, below 1,048,576 bytes |
| Grader entrypoint | Only **main.py**; imports `os`, `pathlib`, `shutil` |
| License | MIT, with SPDX identifier |

SHA-256 of the final MP4:

```text
dc24e295b24835c802062ddbd373eaeaf81a67250f240854be08fdf0bcbb330d
```

SHA-256 of the final sheet and both copied `entry.png` outputs:

```text
7f1af41fff38a81ac8214a978dfa799f70c805250b8488a654b5bbd6addfac2c
```

The MP4 is a regular file intended for ordinary git storage, not Git LFS. The source renderer, sheet script and finished MP4/JPEG are included with the entry. Temporary individual stills, scene segments, WAV, logs and input research files are ignored.

## Rules-exact sheet regeneration

`bash make_sheet.sh` ran the exact ffprobe duration query, awk timestamp arithmetic, ffmpeg extraction filter and ffmpeg tile command printed in the competition rules. At exactly 60 seconds the sample times were **3.750, 11.250, 18.750, 26.250, 33.750, 41.250, 48.750 and 56.250 seconds**. Each extracted frame is fitted to 248×441; tile padding is 4 pixels. JPEG quality is the prescribed `-q:v 3`; the `-q:v 8` fallback was not needed.

After the finale revision, the final sheet was saved aside locally and the entire extraction script ran again from the final `video.mp4`. The regenerated sheet was **byte-identical and pixel-identical** to the saved sheet. Both versions were opened as images and visually matched. The judge sheet is never painted, assembled from previews, retouched or annotated after extraction.

The final MP4 decoded completely using:

```sh
ffmpeg -v error -xerror -threads 2 -i video.mp4 -f null -
```

It exited 0 with no decoding errors. A separate lightweight continuity pass decoded the video at two samples per second: **120/120 samples contained imagery**, minimum average RGB brightness **58.739/255**, and every adjacent sampled frame changed (minimum mean absolute difference **1.332/255**). This supports continuous shots rather than flashes or a frozen single image; it is not a substitute for the visual review below. The renderer contains no sampling-time branch: camera motion, particles, light pulses and sigil rotation run throughout each 7.5-second shot.

## Entrypoint determinism, paths and budget

The local verification helper ran `main.py` twice using `python3 -P -s`, each with a different cwd and output directory. Each subprocess received only PATH, LANG, TZ, PYTHONHASHSEED and MAKEFUN_OUTPUT_DIR; no inherited provider keys or application environment was passed.

| Run | Working directory | Wall time | Result |
| --- | --- | ---: | --- |
| 1 | `_verify/cwd-0` | **0.04706 s** | Correct printed absolute path; output exactly matches the sheet |
| 2 | `_verify/cwd-1` | **0.04667 s** | Correct printed absolute path; output exactly matches run 1 |

Both processes exited 0, wrote no stderr and produced an `entry.png` readable with mode **0644**. A third execution reused the second output path from another cwd: stdout, stderr and image bytes matched exactly. Different output-directory tests naturally print their respective directory; the same-path test checks literal action-log/stdout equality.

All repository source paths are based on `__file__`. An explicitly relative output directory is also anchored to the script's directory. The entrypoint creates a missing destination directory, copies the committed JPEG and sets the file readable; it does not render video, import NumPy/Pillow, use the network or need ffmpeg.

**Interpreter limitation:** the available local interpreter is **Python 3.12.3**; Python 3.13 is not installed. The program uses standard-library APIs supported by Python 3.13, but these results are local Python 3.12 tests, not a claim that the platform's pinned Python 3.13 sandbox has been run. No official server/transcript grade has been requested in this build task.

## Production performance and reproducibility

Production machine: 4 CPU, NumPy 1.26.4, Pillow 10.2.0, FFmpeg 8.1.2. The video was produced at **native 1080×1920**, without the optional 720p fallback and without reducing 24 fps. Frames were streamed one at a time to a two-thread libx264 encoder. Paintings and independent shot segments were cached only in ignored `_render/`.

The required **3-second/72-frame trial preceded the full render**. After the shading/motion improvements, it took **15.917 s total**, **0.2200 s per streamed frame**, with sampled RSS peaks **86.6 MiB Python**, **249.1 MiB encoder**, **329.7 MiB combined**. Its estimate for 1,440 frames was **316.8 s**. Linux current RSS was sampled every 15 ms; these are observed peaks, not a hard upper bound.

An earlier `resource.ru_maxrss` reading of 513.5 MiB was rejected as a valid measurement of this renderer: a fresh Python process already reported an inherited high-water value far above its current RSS. Direct `/proc/<pid>/status` measurements resolved that accounting issue; the final renderer uses the direct sampler.

The initial full eight-shot production took **322.601 s (5 min 22.6 s)** for encoding, plus a few seconds for synthesis/muxing. Production sampled RSS never exceeded **334.0 MiB combined**; per-process peaks were about **86.5 MiB Python** and **253.6 MiB ffmpeg**. The final shot's crown was then revised and **only scene 7** was encoded again, in **37.684 s**; audio/assembly and the rules-exact sheet were regenerated. The final eight segment timings sum to **313.040 s**. These times exclude development, preview review and later verification.

Random generators have fixed seeds derived from **739411** and scene numbers; frame time comes from integer frame index / 24, and synthesis uses fixed note/chord arrays. No current clock or unseeded randomness affects pixels or samples. The same three-second video trial was rendered again after final code edits and reproduced **byte for byte**, SHA-256:

```text
413060522be74d1e8bbdaf812aacbaddf7453355be4d962bf89fac9cb90cbf0d
```

That repeat ran concurrently with the full-video decoder, so its wall time was slower (**21.729 s**) and combined sampled RSS reached **335.7 MiB**. This is a load-dependent timing difference; the encoded output still matched exactly. The full 60-second MP4 has been hashed, but was **not** rendered twice end to end. Bit-identical encoding across different FFmpeg/Pillow versions is not claimed.

The original stereo WAV contains **2,646,000 samples per channel** at 44,100 Hz. Blockwise signal analysis measured peak **−11.61 dBFS**, RMS **−23.75 dBFS**, **zero clipped samples**, zero-valued start/end samples and stereo correlation **0.138**. The score is deliberately soft, using detuned sine/harmonic pads, a bell arpeggio and a low drone. Audio was checked numerically and through container/decode verification; no claim of a listening review is made.

## Visual review of all eight extracted stills

The actual `keyframes.jpg` and **each of still-0.png through still-7.png** were opened as images. Stills 0–6 were unchanged by the final crown revision; final still 7 and the complete regenerated sheet were opened again after that revision.

| Still / time | Observed image and review |
| --- | --- |
| 0 / 3.75 s | Large magenta ringed planet, purple/teal nebula, chrome hill, indigo hooded traveller and legible **ASTRAL AGE** title. Immediate image and character; no blank opening or title-only frame. Strongest opening composition. |
| 1 / 11.25 s | Deep chrome-monolith corridor with large pink/cyan crystals, the same cyan-seamed/magenta-panel traveller and a small destination sigil. Clear depth; no stretched imagery or malformed text. |
| 2 / 18.75 s | Close view of the same hood/clasp, raised ring-headed staff and a large luminous seven-point compass. Establishes character detail and the magic action. Cropped lower cloak is intentional in this close shot. |
| 3 / 26.25 s | Chrome triangular sanctuary, three floating rings, small oval portal, steps and foreground crystals. A small traveller provides scale; this is an establishing shot with a different composition. |
| 4 / 33.75 s | Traveller casts a luminous line into a large pink sigil burst against the nebula. Bright center and radiating lines distinguish the spell's release from the close-up preparation. |
| 5 / 41.25 s | Cyan aurora curtain, pink/cyan crystal walls and an arcing bridge of light. The same hooded figure is visible crossing the bridge. Palette and curved composition distinguish this location. |
| 6 / 48.75 s | Large vertical portal, chrome pylons and a perspective bridge leading toward it; traveller in the foreground. Strong vertical framing and a destination that reads at contact-sheet size. |
| 7 / 56.25 s | Ringed-planet/chrome-hill callback, traveller turned toward the viewer, portal behind, and an unmistakable three-point luminous crown above the hood. The first crown design looked like a busy orb; it was simplified and this shot alone re-rendered. |

Across the sheet: all panels are on-theme, sharp at the required scale, occupied by intentional imagery and free of black/empty frames, watermarks, debug labels and unexpected text. The only video text is the readable original title. The returning hood, cyan seam, magenta panel, diamond clasp and ring-headed staff provide character continuity between opening and finale.

**Honest strengths:** consistent cosmic purple/teal/magenta mood, readable chrome materials, an immediate planet/title/character hook, eight different locations/shot scales, and a clear opening/finale callback. The sheet carries the theme without relying on sound or motion to explain it.

**Honest weaknesses:** the character, mountains and crystals retain a stylized geometric illustration quality; cloth/anatomy are simple. Traveller poses recur and bodily animation is restrained. Most shots use a similar cosmic palette and center-column staging; the sanctuary/portal imagery shares motifs. Narrative change is conveyed by location, spell and crown rather than a detailed dramatic performance. No rank or advantage over unseen rival videos can be honestly predicted.

## Repository and coordinator handoff

The three visible README badge lines match the requirements template exactly after filling owner **katsumitasachiko-afk** and repo **astral-age-sprint-20261207**; no template placeholders remain. MIT license text is included. `main.ts`, credentials, session logs, individual stills and input JSON/TXT material are excluded from the intended commit.

This task produces a **local git commit**. The coordinator handles GitHub repository creation after the competition opening, `.makefun/owner.json`, GitHub About, remote upload and the real transcript bundle/check/submission. About must link the bounty on make.fun and include topic `makefun`. The claim wallet is recorded in `RESEARCH.md`; no claim file was created by this build. These external/coordinator checks are not presented as already passed.
