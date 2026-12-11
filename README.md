# Stable Component Roadmaps

A focused GUI that turns observed simulator pose catalogues into frequency-filtered
reorientation roadmaps. Observations determine individual pose nodes; published
groups define accepted destinations, and geometry supplies connection candidates.

The current inputs come from [BiBaZu Stable Component Poses revision
`99e73c9`](https://github.com/match-BiBaZu/BiBaZu_Stable_ComponentPoses/tree/99e73c9fd31684beeb1143de1dc4cc8e0bd3f606),
covering **42 moving-belt workpieces: 39 benchmark and 3 industrial components**.
Each has **10,000 completed trials**, for **420,000 moving-belt drops**.
The current exports are in [moving/](moving/README.md). The bundled request uses
the existing **1%** cutoff and frequency numbering; the GUI default for new
requests remains 5%.

The current set contains **42 roadmaps, 466 individual pose nodes,
358 accepted groups, 1,875 direct pose links and
5,294 exact-pose-to-group transfers**.
All 42 studies have component manifests.

## Pose derivation and provenance

Current frequency-counted inputs are included in
`pose_catalogues/moving/<workpiece>/`. The importer verifies the pinned published
catalogue, mesh, configuration and grouping-evidence checksums. `catalogue.json`
preserves the published file; `poses.json` adapts its published groups as
presentation anchors. `original_observations.json` preserves every individual
source orientation and count; `groups.json` and `membership.csv` retain the
published membership partition. Available original source poses and grouping
evidence are also included in the portable snapshots. Import does not recluster
observations or change their recognition model. The imported classification
models are `geometry-rounded-support-families-v2`, `observed-seated-geodesic-basins-v1`.

Moving outcomes use the virtual exit with the belt running. Frequencies use all
10,000 completed drops per workpiece, including unsettled outcomes. Each retained
individual observation remains a separate node, with its source ID and physical
orientation preserved. Quaternions are **xyzw, part-to-chute**, using the original
STL part frame; normalization changes only quaternion length. The chute axes are
X downhill, Y away from the wall and Z away from the floor.

The default planning semantics are `pose_to_group`: an action applies to one exact
observed source pose and accepts a qualifying destination member of the published
target group. Actions are not inherited from other source-group members. A route
continues automatically only through an arrival group with one qualifying pose;
otherwise the exact pose must be observed again. Same-group targets require no
motion. Individual frequencies and group memberships remain explicit.

The bundled request explicitly sets `include_composites: false` and
`estimate_capture_intervals: false`. It retains known-member endpoint geometry
without capture-interval sampling or generated composite bridges. Connections are
untested candidates; assigned pressure profiles and explicit source-group
calibration are required. Capture widths and settling reliability are unknown.

Numeric pose IDs are contiguous in descending individual frequency, with original
source IDs breaking ties. Each export records its source revision, catalogue
checksum, original run provenance, denominator, mappings and filtering. PNG/SVG
pose images, portable snapshots, JSON/YAML/GraphML and roadmap diagrams are
included. Current `moving/` and `pose_catalogues/moving/` replace their previous
published files; Git history preserves earlier versions.

## Setup and Windows launching

Install Python 3.11 or newer and `uv`, then run:

```powershell
cd StableComponentRoadmaps
uv sync
.\StableComponentRoadmapsGUI.cmd
```

For Desktop and Start Menu shortcuts with the supplied icon, double-click
`WindowsLaunchers/Verknuepfungen-installieren.cmd`. See
[Windows launcher instructions](WindowsLaunchers/README.md).

## Rebuild from the current published pose catalogues

The bundled inputs and root-relative request reproduce the current moving-belt
generation settings from this repository's root:

```powershell
uv run python -m bibazu_stable_roadmaps.generate --config generation_request.json
```

To import a newer published release, fetch the poses repository and import the
moving-belt catalogues into a fresh directory:

```powershell
git -C ..\BiBaZu_Stable_ComponentPoses fetch origin
uv run python -m bibazu_stable_roadmaps.import_catalogues --poses-repo ..\BiBaZu_Stable_ComponentPoses --revision origin/IndustrialComponents --condition moving --output-root .\new_catalogues\moving
```

Select the new inputs in the GUI or update the request's source paths. The legacy
`derive` command remains available for the earlier complete-link classifier; the
current import uses the published groups and individual observations.
[Legacy classifier provenance](DERIVATION_PROVENANCE.json) · [License](DERIVATION_LICENSE)

## Using the GUI

1. Choose a `poses.json`, a `pose_registry.json`, or a pose catalogue folder.
   The default input is `pose_catalogues/moving` and default output is `moving`.
   Folder mode lists each component once, preferring `poses.json`. Registry input
   requires neighboring `poses.json` frequencies; absent observations have 0%.
2. Select components. The preview shows individual source IDs, frequencies,
   retained or removed status, and proposed roadmap IDs for grouped inputs.
3. Set **Minimum frequency**, default **5%**. Below the threshold is removed;
   exactly the threshold is retained. **0% disables filtering.** Percentages are
   never rescaled. Grouped inputs retain qualifying individual members of
   qualifying published groups, using all completed trials as the denominator.
4. **Renumber by frequency** is on by default. Grouped inputs always number their
   individual nodes contiguously from zero by frequency, then original source ID.
   For ungrouped inputs, disabling it preserves numeric source suffixes:
   `Dl1a_0007` becomes roadmap ID 7. Full original IDs are always retained.
5. Choose formats and Generate. A grouped input with no eligible poses records a
   no-eligible manifest without roadmap files. Empty ungrouped inputs are skipped.
   Cancel stops at a safe boundary and retains completed results.

The STL is resolved beside the JSON and checked against its stored hash. Angles
come from neighboring `config.json`, defaulting to X=45°, Y=0° when absent.
Observed orientations supply the nodes; generation does not enumerate, snap,
reclassify or analytically rank them. Part symmetry supplies equivalent connection
representations while preserving individual node identities.

Connections use the bundled engine's directed action domains, contact/main-face
requirements, 25 mm opposite-X support rule and 1° axis tolerance. Uncertain
contacts can prevent constrained actions while retaining the observation. The
bundled reproducible request disables capture sampling explicitly; GUI requests
use the application's generation defaults.

## Repository and export format

Each generated component folder, such as `moving/Dl1a/`, contains the selected
`<component>_roadmap.yaml`, `.json`, `.graphml`, `.svg`, `.png`, `pose_sheets/`
PNG/SVG images, portable `source/` snapshots, `manifest.json`,
`files.sha256.json` and a component `README.md`.

Each component has one current result set. Regeneration stages and validates the
replacement, removing obsolete generated formats. Manual changes or extra files
in a managed folder block replacement; save those changes elsewhere first. The
poses repository remains input-only. Paths inside component exports are relative,
so the roadmap and its `source/` can move together.

JSON/YAML retain schema version 1. `nodes` and legacy direct `edges` describe
individual observed poses. `pose_groups` records accepted target membership;
`pose_group_transfers` and `pose_group_routes` encode exact-source applicability.
`consumer_export` contains the associated calibration choices and execution
routes. GraphML exports individual nodes plus accepted target-group nodes, with
pose-to-group transfers as graph edges and legacy direct edges in graph metadata.
Consumers must respect `planning_semantics: pose_to_group`, explicit applicability
and hash-checked reimport when identifiers change.

Original IDs are in `source_pose_ids`; counts and percentages are in
`observed_count` and `observed_frequency_percent`. `generation` and `filtering`
record the denominator and exclusions. Current grouped exports use
`catalogue_id_namespace: individual_observation_frequency`; numeric IDs describe
retained observations, not theoretical poses or source group IDs.

The legacy `robust` tag designates an observed stable target for compatibility.
It does not assert analytical robustness. `classification_basis` is
`observed_simulation`, `analytical_stability_evaluated` is false, and uncomputed
physical metrics are null (omitted in GraphML). The YAML experimental fields
remain `trials`, `successes`, `empirical_success_rate`, `difficulty_rating` and
`notes`. Use a consumer that supports the current grouped export and null metrics.

<!-- GENERATED ROADMAP INDEX START -->
| Component | Individual poses | Accepted groups | Direct pose links | Pose → group transfers |
| --- | ---: | ---: | ---: | ---: |
| [Connector](moving/Connector/README.md) | 37 | 2 | 26 | 174 |
| [Df1a](moving/Df1a/README.md) | 4 | 4 | 6 | 30 |
| [Df2i](moving/Df2i/README.md) | 6 | 6 | 22 | 61 |
| [Df4a](moving/Df4a/README.md) | 12 | 12 | 42 | 151 |
| [Dk1i](moving/Dk1i/README.md) | 8 | 6 | 28 | 92 |
| [Dk2a](moving/Dk2a/README.md) | 14 | 12 | 74 | 234 |
| [Dk4i](moving/Dk4i/README.md) | 24 | 18 | 132 | 387 |
| [Dl1a](moving/Dl1a/README.md) | 6 | 4 | 12 | 28 |
| [Dl2i](moving/Dl2i/README.md) | 6 | 3 | 16 | 44 |
| [Dl4a](moving/Dl4a/README.md) | 8 | 6 | 20 | 61 |
| [Kf1i](moving/Kf1i/README.md) | 2 | 2 | 4 | 12 |
| [Kf2a](moving/Kf2a/README.md) | 22 | 5 | 76 | 97 |
| [Kf4i](moving/Kf4i/README.md) | 16 | 4 | 16 | 40 |
| [Kk1a](moving/Kk1a/README.md) | 4 | 4 | 6 | 20 |
| [Kk2i](moving/Kk2i/README.md) | 13 | 7 | 12 | 52 |
| [Kk4a](moving/Kk4a/README.md) | 2 | 2 | 0 | 0 |
| [Kl1i](moving/Kl1i/README.md) | 3 | 3 | 8 | 20 |
| [Kl2a](moving/Kl2a/README.md) | 15 | 5 | 24 | 88 |
| [Kl4i](moving/Kl4i/README.md) | 8 | 2 | 0 | 0 |
| [MetalBracket](moving/MetalBracket/README.md) | 8 | 8 | 40 | 104 |
| [Qf1i](moving/Qf1i/README.md) | 4 | 4 | 16 | 40 |
| [Qf2a](moving/Qf2a/README.md) | 10 | 10 | 62 | 136 |
| [Qf4i](moving/Qf4i/README.md) | 16 | 16 | 112 | 272 |
| [Qk1a](moving/Qk1a/README.md) | 9 | 6 | 11 | 54 |
| [Qk2i](moving/Qk2i/README.md) | 12 | 12 | 64 | 184 |
| [Qk4a](moving/Qk4a/README.md) | 24 | 24 | 160 | 448 |
| [Ql1i](moving/Ql1i/README.md) | 5 | 5 | 21 | 53 |
| [Ql2a](moving/Ql2a/README.md) | 5 | 5 | 18 | 46 |
| [Ql4i](moving/Ql4i/README.md) | 8 | 8 | 40 | 104 |
| [Rf1a](moving/Rf1a/README.md) | 15 | 14 | 66 | 205 |
| [Rf2i](moving/Rf2i/README.md) | 8 | 8 | 48 | 112 |
| [Rf3a](moving/Rf3a/README.md) | 8 | 8 | 44 | 108 |
| [Rf4i](moving/Rf4i/README.md) | 16 | 16 | 112 | 272 |
| [Rk1a](moving/Rk1a/README.md) | 24 | 24 | 123 | 408 |
| [Rk2i](moving/Rk2i/README.md) | 12 | 12 | 68 | 188 |
| [Rk3a](moving/Rk3a/README.md) | 11 | 10 | 56 | 144 |
| [Rk4i](moving/Rk4i/README.md) | 20 | 20 | 124 | 328 |
| [Rl1a](moving/Rl1a/README.md) | 4 | 4 | 8 | 32 |
| [Rl2i](moving/Rl2i/README.md) | 5 | 5 | 12 | 40 |
| [Rl3a](moving/Rl3a/README.md) | 8 | 8 | 30 | 85 |
| [Rl4i](moving/Rl4i/README.md) | 8 | 8 | 28 | 92 |
| [WagoConnector](moving/WagoConnector/README.md) | 16 | 16 | 88 | 248 |
<!-- GENERATED ROADMAP INDEX END -->

## Batch worker and development

```powershell
uv sync --extra dev
uv run pytest
uv run python -m bibazu_stable_roadmaps.generate --config request.json
```

The worker accepts a JSON object containing `sources` (pose JSON paths) and
`settings`: `output_root`, `minimum_frequency_percent`, `renumber_by_frequency`,
`outputs` (`yaml`, `json`, `graphml`, `roadmap_svg`, `roadmap_png`, `poses_svg`,
`poses_png`), `planning_semantics`, `include_composites`, `include_members`, and
`estimate_capture_intervals`. It emits progress as JSON lines. The GUI uses the same worker in
a separate process. Settings are stored under BiBaZu/StableComponentRoadmaps;
they do not affect the original geometry GUI.

The MIT geometry/rendering primitives are bundled under the application's
`_engine` package. [ENGINE_PROVENANCE.json](ENGINE_PROVENANCE.json) records their
upstream revision and source hashes. Geometric action rules are extracted from
the upstream roadmap implementation; its stability and ranking code is not
bundled. Preserve [ENGINE_LICENSE](ENGINE_LICENSE) when redistributing them.
