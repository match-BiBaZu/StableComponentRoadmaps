# RoundConnector · moving belt

The physical model is the original Connector.stl. Recognition uses the directed shaft axis.
The recognition proxy suppresses radial deviations by up to 0.39 mm at each sampled
outer section. It is only used to establish continuous axial symmetry. Transitions
and images use the original mesh.

The classifier rotates the part's +Z axis into the chute frame using the recorded
xyzw quaternion. Each signed direction forms one class. All pairwise distances
within each class are below 5 degrees. Its representative is the recorded trial
closest to the mean axis. This resolves 577 previously ambiguous observations.
The trial IDs and representative rotations are included in original_observations.json.
The physical drop simulation is unchanged.

| Shaft | Drops | Incidence | 5% roadmap |
| --- | ---: | ---: | --- |
| −X | 4,409 | 44.09% | P0 |
| +X | 4,351 | 43.51% | P1 |
| +Y | 80 | 0.80% | Excluded |
| +Z | 57 | 0.57% | Excluded |
| −Z | 3 | 0.03% | Excluded |
| Unsettled | 1,100 | 11.00% | Excluded |

The upstream catalogue, source_poses.json, group_memberships.csv and grouping evidence
are retained from pose revision 99e73c9. They describe the previous classification.
The active generation inputs are poses.json, original_observations.json, groups.json
and membership.csv. Source hashes and classification settings are in source_provenance.
