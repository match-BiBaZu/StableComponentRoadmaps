# Moving-belt component roadmaps

[Application and setup](../README.md) · [Pinned pose source](https://github.com/match-BiBaZu/BiBaZu_Stable_ComponentPoses/tree/99e73c9fd31684beeb1143de1dc4cc8e0bd3f606)

The 42 current studies cover 39 benchmark and 3 industrial workpieces, each with
10,000 completed moving-belt drops (420,000 total). Frequencies keep all completed
trials as the denominator, including unsettled outcomes. The 1% cutoff retains
individual observations and their published group membership.

There are **42 roadmaps, 466 individual pose nodes,
358 accepted groups, 1,875 direct pose links,
5,294 pose-to-group transfers and 4,359 pose-to-group routes**.
All 42 studies retain a manifest, including 0 with no eligible poses.

Planning uses `pose_to_group`: an exact observed source pose accepts a qualifying
member of a published destination group. Actions are not inherited from other
source members. Uncertain intermediate groups require another exact observation;
same-group targets are already satisfied. Assigned pressure profiles and explicit
source-group calibration remain required.

The request uses frequency numbering, all seven output formats,
`include_composites: false` and `estimate_capture_intervals: false`. Known-member
endpoint candidates are preserved without capture sampling. Source orientations
are xyzw part-to-chute in the original STL frame, normalized only in length.
Geometry candidates and settling reliability remain experimentally untested.

Original catalogues and observations are in `../pose_catalogues/moving/`, with
portable copies under each component's `source/`. The current files replace the
previous published results; earlier versions remain in Git history.

<!-- GENERATED ROADMAP INDEX START -->
| Component | Individual poses | Accepted groups | Direct pose links | Pose → group transfers |
| --- | ---: | ---: | ---: | ---: |
| [Connector](Connector/README.md) | 37 | 2 | 26 | 174 |
| [Df1a](Df1a/README.md) | 4 | 4 | 6 | 30 |
| [Df2i](Df2i/README.md) | 6 | 6 | 22 | 61 |
| [Df4a](Df4a/README.md) | 12 | 12 | 42 | 151 |
| [Dk1i](Dk1i/README.md) | 8 | 6 | 28 | 92 |
| [Dk2a](Dk2a/README.md) | 14 | 12 | 74 | 234 |
| [Dk4i](Dk4i/README.md) | 24 | 18 | 132 | 387 |
| [Dl1a](Dl1a/README.md) | 6 | 4 | 12 | 28 |
| [Dl2i](Dl2i/README.md) | 6 | 3 | 16 | 44 |
| [Dl4a](Dl4a/README.md) | 8 | 6 | 20 | 61 |
| [Kf1i](Kf1i/README.md) | 2 | 2 | 4 | 12 |
| [Kf2a](Kf2a/README.md) | 22 | 5 | 76 | 97 |
| [Kf4i](Kf4i/README.md) | 16 | 4 | 16 | 40 |
| [Kk1a](Kk1a/README.md) | 4 | 4 | 6 | 20 |
| [Kk2i](Kk2i/README.md) | 13 | 7 | 12 | 52 |
| [Kk4a](Kk4a/README.md) | 2 | 2 | 0 | 0 |
| [Kl1i](Kl1i/README.md) | 3 | 3 | 8 | 20 |
| [Kl2a](Kl2a/README.md) | 15 | 5 | 24 | 88 |
| [Kl4i](Kl4i/README.md) | 8 | 2 | 0 | 0 |
| [MetalBracket](MetalBracket/README.md) | 8 | 8 | 40 | 104 |
| [Qf1i](Qf1i/README.md) | 4 | 4 | 16 | 40 |
| [Qf2a](Qf2a/README.md) | 10 | 10 | 62 | 136 |
| [Qf4i](Qf4i/README.md) | 16 | 16 | 112 | 272 |
| [Qk1a](Qk1a/README.md) | 9 | 6 | 11 | 54 |
| [Qk2i](Qk2i/README.md) | 12 | 12 | 64 | 184 |
| [Qk4a](Qk4a/README.md) | 24 | 24 | 160 | 448 |
| [Ql1i](Ql1i/README.md) | 5 | 5 | 21 | 53 |
| [Ql2a](Ql2a/README.md) | 5 | 5 | 18 | 46 |
| [Ql4i](Ql4i/README.md) | 8 | 8 | 40 | 104 |
| [Rf1a](Rf1a/README.md) | 15 | 14 | 66 | 205 |
| [Rf2i](Rf2i/README.md) | 8 | 8 | 48 | 112 |
| [Rf3a](Rf3a/README.md) | 8 | 8 | 44 | 108 |
| [Rf4i](Rf4i/README.md) | 16 | 16 | 112 | 272 |
| [Rk1a](Rk1a/README.md) | 24 | 24 | 123 | 408 |
| [Rk2i](Rk2i/README.md) | 12 | 12 | 68 | 188 |
| [Rk3a](Rk3a/README.md) | 11 | 10 | 56 | 144 |
| [Rk4i](Rk4i/README.md) | 20 | 20 | 124 | 328 |
| [Rl1a](Rl1a/README.md) | 4 | 4 | 8 | 32 |
| [Rl2i](Rl2i/README.md) | 5 | 5 | 12 | 40 |
| [Rl3a](Rl3a/README.md) | 8 | 8 | 30 | 85 |
| [Rl4i](Rl4i/README.md) | 8 | 8 | 28 | 92 |
| [WagoConnector](WagoConnector/README.md) | 16 | 16 | 88 | 248 |
<!-- GENERATED ROADMAP INDEX END -->
