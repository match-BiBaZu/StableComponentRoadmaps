from copy import deepcopy
import hashlib
import json

import pytest

from bibazu_stable_roadmaps.import_catalogues import (
    catalogue_entries, import_catalogues, normalize_catalogue, prepare_grouped_inputs,
)


@pytest.mark.parametrize("condition,phase", [("moving", "transport"), ("stationary", "stationary")])
def test_published_pose_identity_and_all_trial_frequency_are_preserved(condition, phase):
    catalogue = {
        "schema_version": 1, "condition": condition, "total_trials": 10000,
        "settled_trials": 9800, "model": "observed-seated-geodesic-basins-v1",
        "settings": {"recognition": {"quaternion_order": "xyzw"}},
        "source": {"mesh_path": "Test/Test.stl", "mesh_sha256": "mesh"},
        "poses": [{"id": "Test_0017", "count": 9800, "incidence_percent": 98.0,
                   "quaternion_xyzw": [0, 0, 0, 1], "group_id": "G2"}],
    }
    before = deepcopy(catalogue)
    result = normalize_catalogue(catalogue, "commit", "path/catalogue.json", "digest")
    assert catalogue == before
    assert result["completed_trials"] == 10000
    assert result["evaluation_phase"] == phase
    assert result["poses"][0] == {**before["poses"][0], "frequency_percent": 98.0}
    assert result["source_provenance"]["pose_revision"] == "commit"
    assert result["source_provenance"]["catalogue_sha256"] == "digest"
    catalogue["poses"][0]["incidence_percent"] = 100
    with pytest.raises(ValueError, match="denominator"):
        normalize_catalogue(catalogue, "commit", "path", "digest")


def catalogue():
    return {
        "schema_version": 1, "workpiece": "Test", "condition": "moving", "total_trials": 10000,
        "settled_trials": 9800, "model": "geometry-rounded-support-families-v2",
        "settings": {"recognition": {"quaternion_order": "xyzw"}},
        "source": {"mesh_path": "Test/Test.stl", "mesh_sha256": "mesh"},
        "poses": [
            {"id": "Test_0017", "count": 6000, "incidence_percent": 60., "quaternion_xyzw": [0, 0, 0, 1], "group_id": "G0"},
            {"id": "Test_0018", "count": 3000, "incidence_percent": 30., "quaternion_xyzw": [0, 0, 1, 0], "group_id": "G0"},
            {"id": "Test_0019", "count": 800, "incidence_percent": 8., "quaternion_xyzw": [1, 0, 0, 0], "group_id": "G1"},
        ],
        "groups": [
            {"id": "G0", "count": 9000, "incidence_percent": 90., "members": ["Test_0017", "Test_0018"]},
            {"id": "G1", "count": 800, "incidence_percent": 8., "members": ["Test_0019"]},
        ],
    }


def test_active_moving_catalogues_and_all_three_industrial_workpieces_are_selected():
    index = {"workpieces": [dict(workpiece=f"Part{i}",
        active_moving_catalogue={"path": f"Part{i}/new/catalogue.json"},
        grouped_10000_catalogues={"moving": {"path": f"Part{i}/old/catalogue.json"},
                                  "stationary": {"path": f"Part{i}/stationary/catalogue.json"}})
        for i in range(39)],
        "industrial_components": [dict(workpiece=name, catalogue=f"{name}/poses.json")
                                   for name in ("Connector", "MetalBracket", "WagoConnector")]}
    moving = catalogue_entries(index, "moving")
    assert len(moving) == 42 and moving[0]["path"] == "Part0/new/catalogue.json"
    assert [entry["workpiece"] for entry in moving[-3:]] == ["Connector", "MetalBracket", "WagoConnector"]
    stationary = catalogue_entries(index, "stationary")
    assert len(stationary) == 39 and stationary[0]["path"] == "Part0/stationary/catalogue.json"
    del index["workpieces"][0]["active_moving_catalogue"]
    assert catalogue_entries(index, "moving")[0]["path"] == "Part0/old/catalogue.json"


def test_group_adapter_preserves_original_individual_observations_and_latest_membership():
    raw = catalogue()
    before = deepcopy(raw)
    grouped, original = prepare_grouped_inputs(raw, "revision", "Test/new/catalogue.json", "digest")
    assert raw == before
    assert [row["group_members"] for row in grouped["poses"]] == [["Test_0017", "Test_0018"], ["Test_0019"]]
    assert [row["frequency_percent"] for row in grouped["poses"]] == [90., 8.]
    assert grouped["poses"][0]["quaternion_xyzw"] == raw["poses"][0]["quaternion_xyzw"]
    assert original["poses"] == [{**row, "frequency_percent": row["incidence_percent"]} for row in raw["poses"]]
    assert original["completed_trials"] == 10000
    assert grouped["source_provenance"]["classification_method"] == "geometry-rounded-support-families-v2"


def test_collapsed_industrial_families_expand_originals_without_counting_ambiguous_trials():
    original = {"workpiece": "Connector", "poses": [
        dict(id="Connector_0001", count=4000, quaternion_xyzw=[0, 0, 0, 1]),
        dict(id="Connector_0002", count=4000, quaternion_xyzw=[0, 0, 1, 0]),
        dict(id="Connector_0003", count=323, quaternion_xyzw=[1, 0, 0, 0]),
    ]}
    raw = {"schema_version": 1, "workpiece": "Connector", "completed_trials": 10000,
        "settled_trials": 8900, "ambiguous_settled_trials": 577,
        "geometry": {"stl_sha256": "mesh"}, "recognition": {"quaternion_order": "xyzw"},
        "classification": {"model": "geometry-rounded-support-families-v2"},
        "poses": [dict(id="Connector_family_0001", count=8323, frequency_percent=83.23,
                       quaternion_xyzw=[0, 0, 0, 1], group_id=0,
                       member_pose_ids=[row["id"] for row in original["poses"]])]}
    grouped, observations = prepare_grouped_inputs(raw, "revision", "Connector/poses.json", "digest", original)
    assert grouped["geometry"]["stl"] == "Connector.stl"
    assert grouped["poses"][0]["group_members"] == [row["id"] for row in original["poses"]]
    assert len(observations["poses"]) == 3
    assert [row["frequency_percent"] for row in observations["poses"]] == [40., 40., 3.23]
    assert observations["settled_trials"] == 8900 and observations["ambiguous_settled_trials"] == 577
    assert sum(row["count"] for row in observations["poses"]) == 8323


@pytest.mark.parametrize("fault", ["duplicate", "missing", "count"])
def test_inconsistent_published_group_memberships_are_rejected(fault):
    raw = catalogue()
    if fault == "duplicate":
        raw["groups"][1]["members"].append("Test_0017")
    elif fault == "missing":
        raw["groups"].pop()
    else:
        raw["groups"][0]["count"] += 1
    with pytest.raises(ValueError, match="partition|count"):
        prepare_grouped_inputs(raw, "revision", "Test/catalogue.json", "digest")


@pytest.mark.parametrize("active", [False, True])
def test_git_import_verifies_legacy_and_active_catalogues_and_copies_audit_inputs(tmp_path, monkeypatch, active):
    from bibazu_stable_roadmaps import import_catalogues as module
    raw = catalogue()
    mesh, config, evidence = b"mesh", b'{"alpha_deg":45}', b'{"model":"test"}'
    sha = lambda content: hashlib.sha256(content).hexdigest()
    raw["source"].update(mesh_sha256=sha(mesh), config_sha256=sha(config))
    raw["source"]["result_path" if active else "run_dir"] = "Test/run"
    raw["grouping_evidence"] = "grouping-evidence.json"
    raw["grouping_evidence_sha256"] = sha(evidence)
    path = "Test/new/catalogue.json" if active else "Test/old/catalogue.json"
    entry = dict(workpiece="Test", grouped_10000_catalogues={"moving": {"path": "Test/old/catalogue.json"}})
    if active:
        entry["active_moving_catalogue"] = {"path": path}
    raw_bytes = json.dumps(raw).encode()
    folder = path.rsplit("/", 1)[0]
    audit = {"group_memberships.csv": b"source_pose_id,group_id\nTest_0017,G0\n",
             "source_poses.json": b'{"poses":[]}'}
    inventory = {"catalogue.json": sha(raw_bytes), "grouping-evidence.json": sha(evidence),
                 **{name: sha(content) for name, content in audit.items()}}
    blobs = {"index.json": json.dumps({"workpieces": [entry]}).encode(), path: raw_bytes,
             f"{folder}/files.sha256.json": json.dumps(inventory).encode(),
             "Test/Test.stl": mesh, "Test/run/config.json": config,
             f"{folder}/grouping-evidence.json": evidence,
             **{f"{folder}/{name}": content for name, content in audit.items()}}
    def check_output(command, **kwargs):
        return "revision\n" if "rev-parse" in command else blobs[command[-1].split(":", 1)[1]]
    monkeypatch.setattr(module.subprocess, "check_output", check_output)
    output = tmp_path / "imported"
    sources = import_catalogues(tmp_path / "bare.git", output, "revision", "moving")
    assert sources == [output / "Test/poses.json"]
    destination = sources[0].parent
    assert (destination / "catalogue.json").read_bytes() == raw_bytes
    for name, content in audit.items():
        assert (destination / name).read_bytes() == content
    normalized = json.loads(sources[0].read_text())
    assert normalized["poses"][0]["group_members"] == ["Test_0017", "Test_0018"]
    assert len(json.loads((destination / "original_observations.json").read_text())["poses"]) == 3


def test_imported_group_contract_drives_individual_pose_to_group_generation(source_folder, tmp_path):
    from bibazu_stable_roadmaps.generate import generate_one, GenerationConfig
    raw = json.loads((source_folder / "poses.json").read_text())
    raw.update(condition="moving", total_trials=100, settled_trials=56,
               model="geometry-rounded-support-families-v2",
               source={"mesh_path": "Test1/Test1.stl", "mesh_sha256": raw["geometry"]["stl_sha256"]})
    raw["groups"] = [dict(id="G0", members=["Test1_0007", "Test1_0009"], count=47),
                     dict(id="G1", members=["Test1_0003", "Test1_0010"], count=9)]
    grouped, original = prepare_grouped_inputs(raw, "revision", "Test1/catalogue.json", "digest")
    (source_folder / "poses.json").write_text(json.dumps(grouped))
    (source_folder / "original_observations.json").write_text(json.dumps(original))
    status, _ = generate_one(source_folder / "poses.json", GenerationConfig(
        str(tmp_path / "output"), minimum_frequency_percent=1,
        outputs=("json",), estimate_capture_intervals=False))
    assert status == "completed"
    document = json.loads((tmp_path / "output/Test1/Test1_roadmap.json").read_text())
    assert document["planning_semantics"] == "pose_to_group"
    assert {frozenset(group["planning_member_ids"]) for group in document["pose_groups"]} == {
        frozenset(("Test1_0007", "Test1_0009")), frozenset(("Test1_0003", "Test1_0010"))}
    assert [node["source_pose_ids"][0] for node in document["nodes"]] == [
        "Test1_0007", "Test1_0009", "Test1_0003", "Test1_0010"]
