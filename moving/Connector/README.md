# Connector

Observed simulation poses; geometry supplies untested direct connection candidates.

Observation phase: **transport**.

Minimum frequency: **5%**. Percentages retain the source denominator.

| Roadmap pose | Source pose | Frequency | Count |
| ---: | --- | ---: | ---: |
| 0 | Connector_axis_0000 | 44.09% | 4409 |
| 1 | Connector_axis_0001 | 43.51% | 4351 |

The legacy `robust` tag is used for stable-target compatibility. It does not assert analytical robustness; rocking and reliability scores are unknown.

Original inputs are in `source/`; generation settings and exclusions are in `manifest.json`.

Exact source pose → accepted destination group: 2 direct connections; 2/2 reachable pairs. Actions are not inherited from other source-group members. Uncertain intermediate groups require another exact observation. No composite bridges. Assigned pressure profiles and explicit source-group calibration are required.

Files: [Connector_roadmap.graphml](Connector_roadmap.graphml), [Connector_roadmap.json](Connector_roadmap.json), [Connector_roadmap.png](Connector_roadmap.png), [Connector_roadmap.svg](Connector_roadmap.svg), [Connector_roadmap.yaml](Connector_roadmap.yaml)
