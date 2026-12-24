# Unreal Stage FX Automation — Stage Effects Automation Work Log

[한국어 ReadMe](README.ko.md)

> A work log of Unreal Engine stage-FX automation (stage fire, LED ball show, floating cubes, HUD) carried out step by step by Claude Code through MCP and Unreal Editor Python. It keeps the process of building and fixing these effects as it happened.

## What and why

A special-effects video of a circular stage, 30 seconds long (60fps) and timed to a BPM 140 song, was made in Unreal Engine 5.8. The parts that involve a lot of repetition when done by hand, such as dozens of placements, hundreds of Sequencer keys, and material node wiring, were left to Claude Code. This repository collects the plan documents and scripts that were used at that time.

The roles were divided as written in the plan documents.

- Me: I set the goals, the layout, the timing, and the criteria for judgment, and verified the results on screen and in renders.
- Claude Code: it organized the plan documents, inspected the scope of the tools, wrote and ran the scripts, and checked the logs and screenshots. I did not write the code myself. The way of working was that I gave instructions in natural language and reviewed the results.

The scope of work that can be confirmed from the scripts is as follows.

| Element | Details |
|---|---|
| Stage-edge fire (StageFlame) | A Houdini Pyro simulation was exported as VDB and imported as an Unreal volume texture (270 frames), Blueprint actors were placed in a circle (36 zones, later 72 zones), and ignition and extinguishing keys for each zone were put into Sequencer. |
| Ring torch (RingFire) | For 24 Blueprint actors that use a Niagara system, the times of the extinguishing keys were recalculated according to the angular distance from the front of the camera. The scripts do not build a Niagara graph. They only read and modify actor state and Sequencer keys. |
| Jet flame (JetFire, FlameBurst) | Fixing the cell interpolation method of the flipbook material, placing and re-placing the jet emitters, and fixing the texture streaming settings. |
| LED ball show | A ball formation made with 4 Motion Design Cloners is moved by a material Custom (HLSL) node. Holding the formation, the blackout drop (ballistic fall, bounce, rolling), zero-gravity floating, and bursting are all computed as functions of time, and the Material Parameter Collection values are controlled with keys in Sequencer. |
| Floating cubes background | 190 cubes and 4 auxiliary lights are placed, and the rising, the dissolve, and the left-right alternation are handled in the material. |
| HUD | The countdown digits and the credit text are drawn with a post-process material. The textures were generated with Pillow. |
| Other | Duplicating spark actor keys, adding light bars, tidying up sub-sequence offsets, starting Movie Render Queue renders, and analyzing the resulting frames. |

Tools used: Claude Code, the MCP server of Unreal Editor (toolset-based), the Unreal Editor Python API (the `unreal` module), Sequencer, Material Editing Library, Niagara (querying the state of existing systems and adjusting bounds), Movie Render Queue, Houdini 22 and fxhoudinimcp, PowerShell (screen capture, clicks, console input), and Python Pillow, NumPy, and SciPy (image comparison).

## Structure (by folder)

```
docs/
  STAGE_FX_PLAN.md                  Overall staging plan and Claude Code working rules (Phase 0-9, render, list of unverified items) (Korean)
  STAGE_FLAME_AUTOMATION_PLAN.md    Stage-edge fire automation plan (36-zone placement, baking and importing 12 types, quality tests) (Korean)
  stageflame_quality/README.md      Results of the render setting and high-resolution comparison tests (Korean)
  plans/                            2 Claude Code plans (Houdini MCP connection, 6-Way cloud and jet flame flipbooks) (Korean)
layout/
  ring_torch_layout.json            Ring torch placement data (slot, angle, ignition and extinguishing frames, seed, size)
scripts/          105 Python, 11 PowerShell. Kept in one folder exactly as they were in the work folder
  Run/capture     run_py.ps1, ue_console.ps1, ue_restart.ps1, cvar.ps1, scr.ps1, click.ps1, focus_console.ps1, shot*.py, sheet.py, rsheet.py, crop_sheet.py
  Render          mrq_render*.py, mrq_state.py, mrq_test.*
  Edge fire       ring_chk*.py, flame_reset.py, sf_keys.py, pair_sweep.py, ext_order.py, mirror_bar.py, sub_offset.py
  Jet flame       jet_*.py, fb_dump.py, place_emit.py, dump_emit*.py
  LED ball show   led_*.py, cloner_*.py, round*_apply.py, patch_*.py, count_*.py, popfind.py, cleanup_bounds.py
  Floating cubes  cube_scout.py, cube_build.py, cube_clean.py
  HUD             hud_scout.py, hud_tex.py, hud_build.py
  Sparks/lights   spark_dump.py, spark_dup_keys.py, lightbar_*.py, truss_noshadow.py
images/           2 images for explaining the process (render frame sheet, quality comparison crop)
```

There are 105 Python scripts and 11 PowerShell scripts. Most of them are **one-off step scripts** that were run once and finished, not tools made with reuse as a goal. In the names, `dump`, `scout`, and `chk` are for inspecting, `build`, `fix`, `apply`, and `patch` are for changing, and `count`, `popfind`, and `sheet` are for verifying results. The ones that were used several times are roughly the run and capture scripts, `led_show_code.py` (material HLSL and parameter definitions), `led_keys.py` (beat-based key data), `led_show_build.py`, and `led_seq_build.py`.

![LED ball show render frame sheet](images/render_sheet_v15.jpg)

This is one of the images used to verify render results by combining frames into a sheet. The sheets were made with compositing scripts such as `sheet.py` and `rsheet.py`.

## How the work was done

1. **Write the plan document first.** `STAGE_FX_PLAN.md` (Korean) puts the rules Claude Code must follow at the very top. They say: do not touch the keys and placements I set, get confirmation before using or creating an asset, do not modify the originals of commercial assets and work on duplicates instead, and mark any API or node whose existence could not be confirmed as "unverified". `STAGE_FLAME_AUTOMATION_PLAN.md` (Korean) puts the current state, the settled rules, the step-by-step procedure, and the known pitfalls into one document so that the work could continue while I was away.
2. **Inspect what the tools can do first.** A summary document of the Unreal MCP tools was made first, from schema queries only and without running the tools (11 toolsets, including 140 tools for Sequencer and 22 for keyframing). That summary document is not included in this public copy.
3. **Run one step at a time through MCP or editor Python.** The initial placement and key entry for StageFlame were done with MCP tool calls (the procedure in the plan document), and the later bulk key edits and material graph construction were done with editor Python scripts. To run a script, `run_py.ps1` enters `py "<script>"` into the editor console, waits for the log file the script leaves, and reads it.
4. **Work around operations that MCP cannot do with OS input.** When a modal window appears, such as the VDB import window, MCP calls hang, so PowerShell was used to capture the screen and click coordinates. Console variables were entered the same way.
5. **Back up before changing, and verify the result by eye.** Many of the change scripts duplicate the target asset into a backup folder before working and write the result to a log. The later scripts also check first whether a play session is running. After that, viewport screenshots or render frames were combined into a sheet and verified.

## Experiments and decisions

### Render setting comparison (StageFlame, 36 zones, sequence frame 200)

The settings were changed one at a time, a capture was taken with the same camera, and the mean pixel difference from the baseline image (per channel, 0-255) was measured.

| Changed value | Difference from baseline |
|---|---|
| `r.HeterogeneousVolumes.DownsampleFactor` 2 → 1 | 1.16 |
| `r.HeterogeneousVolumes.Filter` 2 → 0 | 0.91 |
| `r.SparseVolumeTexture.Streaming.RequestMipBias` 1 → 0 | 1.28 |
| Volume component `stepFactor` 1 → 0.5 | 1.26 |
| Baseline captured again with the same settings | 1.28 |

The difference between two captures taken with the same settings is 1.28, so the differences for all four settings were at the level of capture noise. At this point in time and in this view, they could not be told apart either by the numbers or by eye.

### High-resolution bake comparison (type 1, voxel 0.75cm → 0.4cm)

| | File size (270 frames) | Grid | Frame | GPU | VRAM (used/budget) |
|---|---|---|---|---|---|
| Standard | about 210MB | about 109×189×177 | 34.38ms | 33.16ms | 9.00 / 8.65GB |
| High resolution | about 834MB | 193×336×330 | 37.35ms | 36.12ms | 9.00 / 8.71GB |

(Frame, GPU, and VRAM are the `stat unit` values of a single viewport frame with all 36 zones switched to the asset in question.)

- Switching to high resolution did not make a large visible difference on screen, and GPU time increased by about 3ms.
- The video memory over-budget warning was already showing with the standard assets alone. It is not a problem caused by the high resolution.
- Re-baking all 12 types at high resolution was not done. All settings used in the test were restored to their original values.
- This is based on a single viewport frame, so it may differ during playback or in the final render (not verified).

### Scale test

After one zone was scaled down to 0.5x, captures were taken in turn with and without position correction, from several viewpoints (near, far, inside, outside, above), and with the scale applied to all 36 zones. The last capture is a 72-zone placement. The later scripts work on the basis of 72 zones at 5-degree intervals. Only the comparison images remain from this test, and there is no document that records a conclusion.

## Development process — how the work proceeded with Claude Code

- **Plan → execute → verify was kept in documents and logs.** The plan documents contain rules such as "do not write that something was verified when it was not" and "if blocked, skip that step and note it in the final report", and a report format that separates done, failed, and not verified.
- **Inspect, then change.** A change script is almost always preceded by an inspect script. For example, `cube_scout.py` read the actors and bounds of the space behind the stage, and then `cube_build.py` placed the cubes. `ring_chk.py` through `ring_chk4.py` read the bindings and current values of the ring torches and the stage-edge fire, and then `flame_reset.py` restored the values left in the level to their defaults.
- **Verified with numbers.** Besides the pixel differences and `stat unit` of the quality tests, the number of red and blue pieces in the render frames was counted to compare before and after a change (`count_pieces.py`), and the pieces that appeared or disappeared between adjacent frames were marked to find where the flicker was (`popfind.py`). After keys were duplicated, the keys of the original and the copy were compared and whether they matched was written to the log (`spark_dup_keys.py`).
- **Wrong attempts were reverted.** For the problem of LED ball pieces disappearing between frames, expanding the mesh bounds, the material maximum displacement, and changing the fixed bounds were tested in turn. The changes that had no effect were put back with `cleanup_bounds.py`, and then the instance culling console variable was turned off. For the shadows as well, the dedicated spotlight approach was removed and replaced with a blob shadow approach that projects onto the floor.
- **My feedback was applied round by round.** `led_keys.py` keeps the reasons for changes as comments, such as "blackout moved up to bar 6 at the user's request" and "formation height back to the original", and `round6_apply.py`, `round8_apply.py`, and `round9_apply.py` are the per-round fixes. The render of each round was combined into a frame sheet and verified.
- **The limits of the tools were turned into procedures.** Problems such as MCP calls hanging on a modal window, the streaming pool value being reset at every import, and the loop that runs all 12 types at once in Houdini being cut off were written under "Known pitfalls" in the plan document, and the workaround procedures were settled.

## Not in this repository

- The Unreal project itself (levels, sequences, Blueprints, materials, textures), the Houdini files, the VDB caches, and the render outputs
- The audio track and the reference videos and images (other people's copyrighted works). The song title and the address of the reference video were also removed from the plan document and the script in this public copy (a BPM 140 song).
- Paid marketplace assets and content provided by the engine and plugins (DMX fixtures, trusses, mannequins, and so on)
- The source and build outputs of third-party MCP servers and plugins, and the summary document that lists that server's tools as taken from its schemas
- Most of the screenshots that piled up during the work, and the run logs

Therefore the scene cannot be reproduced from this repository alone. The scripts should be read as a record that shows "what was inspected and changed, and in what order".

## Limitations and known issues

- The scripts are tied to the asset paths, actor labels, and frame numbers of a specific project. They do not run as is in another project.
- Most of the original scripts (100 of the 105 Python scripts) read and write logs and settings at absolute paths in the work folder. In the published version the personal paths were replaced with placeholders, so the paths must be filled in before the scripts will run.
- The screen-control scripts assume a single 3840×2160 monitor, a Korean editor UI, and fixed coordinates. They fail if the window loses focus or the screen is locked.
- There are no automated tests. Verification was done by checking the logs, screenshots, and render frames.
- Some inspect scripts are left in the state where they ended with an exception (for example `ring_chk2.py`, which stopped while trying to read a property that does not exist on the Blueprint). The next script changed the approach and inspected again.
- The quality tests are based on a single viewport frame and were not compared using Movie Render Queue output. The video memory over-budget warning remains unresolved.
- `beat_grid.py`, which is mentioned in the plan document, is not in this collection. The beat → frame calculation is included as a function inside `led_keys.py`.
- Not all of the Phases in the plan document were implemented. Whether something was implemented is stated only as far as the scripts can confirm (the table above).
- The Unreal Python API and the MCP toolsets change with the engine version. The scripts are based on the version at the time of the work (5.8).

## Work period

2026-11-25 to 2026-12-01 (by file modification times, about 7 days).

- 11-25: Houdini MCP connection plan, 6-Way cloud and jet flame flipbook plan
- 11-26 to 11-27: Overall staging plan, StageFlame automation plan, quality tests, scale test, MCP tool reference
- 11-28 to 11-29: Ring torch placement, tidying up of the extinguishing order and keys, jet emitter placement, LED ball show passes 1 to 3
- 11-30 to 12-01: LED ball show pass 4 and later (including the shadow and popping inspection), jet flame re-placement, spark duplication, floating cubes, HUD, final check
