"""Import a pinned, published pose catalogue without reclassifying observations."""
from __future__ import annotations

import argparse
from copy import deepcopy
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess

from .generate import write_json


def normalize_catalogue(catalogue: dict, revision: str, source_path: str, digest: str,
                        *, condition=None, mesh_path=None) -> dict:
    """Keep source pose identities, representatives, groups and trial denominator."""
    data = deepcopy(catalogue)
    phase = data.get("condition", condition)
    if data.get("schema_version") != 1 or phase not in {"moving", "stationary"}:
        raise ValueError("Expected a current moving or stationary version 1 catalogue.")
    total = data.get("total_trials", data.get("completed_trials"))
    if isinstance(total, bool) or not isinstance(total, int) or total <= 0:
        raise ValueError("Invalid source trial total.")
    counts = [pose["count"] for pose in data["poses"]]
    if any(isinstance(count, bool) or not isinstance(count, int) or count < 0 for count in counts):
        raise ValueError("Invalid source observation count.")
    ambiguous = data.get("ambiguous_settled_trials", 0)
    settled = data["settled_trials"]
    if (isinstance(ambiguous, bool) or not isinstance(ambiguous, int) or
            not 0 <= ambiguous <= settled <= total or sum(counts) != settled - ambiguous):
        raise ValueError("Pose counts disagree with settled trials.")
    for pose in data["poses"]:
        frequency = 100 * pose["count"] / total
        recorded = pose.get("incidence_percent", pose.get("frequency_percent"))
        if recorded is None or abs(recorded - frequency) > 1e-9:
            raise ValueError("Source incidence disagrees with the all-trial denominator.")
        pose["frequency_percent"] = recorded
    source = data.get("source", {})
    geometry = data.get("geometry", {})
    mesh_path = mesh_path or source.get("mesh_path") or str(PurePosixPath(source_path).parent / (data["workpiece"] + ".stl"))
    classification = data.get("classification", {})
    model = data.get("model") or (classification.get("model") if isinstance(classification, dict) else classification)
    data.update(completed_trials=total, condition=phase,
                geometry={**geometry, "stl": PurePosixPath(mesh_path).name,
                          "stl_sha256": source.get("mesh_sha256", geometry.get("stl_sha256"))},
                recognition=data.get("recognition", data.get("settings", {}).get("recognition", {})),
                evaluation_phase="transport" if phase == "moving" else "stationary",
                frequency_denominator="all completed drop trials, including unsettled outcomes",
                source_provenance={"pose_repository": "https://github.com/match-BiBaZu/BiBaZu_Stable_ComponentPoses",
                                   "pose_revision": revision, "catalogue_path": source_path,
                                   "catalogue_sha256": digest, "condition": phase,
                                   "classification_method": model,
                                   "representative_policy": "unchanged published catalogue quaternion",
                                   **source})
    return data


def prepare_grouped_inputs(catalogue, revision, source_path, digest, original_catalogue=None,
                           *, condition="moving", mesh_path=None):
    """Adapt published groups to the existing individual-pose/group planner.

    Group rows are presentation anchors only. The neighbouring original records
    retain every individual orientation and count for filtering and witnesses.
    No clustering, simulation, or new recognition symmetry is introduced here.
    """
    normalized = normalize_catalogue(catalogue, revision, source_path, digest,
                                     condition=condition, mesh_path=mesh_path)
    published = normalized["poses"]
    collapsed = any("member_pose_ids" in pose or "group_members" in pose for pose in published)
    originals = deepcopy(normalized)
    if collapsed:
        if original_catalogue is not None:
            if original_catalogue.get("workpiece", normalized.get("workpiece")) != normalized.get("workpiece"):
                raise ValueError("Original observations belong to another workpiece.")
            expected = original_catalogue.get("geometry", {}).get("stl_sha256")
            if expected and expected != normalized["geometry"]["stl_sha256"]:
                raise ValueError("Original observations use different geometry.")
            rows = deepcopy(original_catalogue["poses"])
        else:
            rows = [deepcopy(member) for pose in published for member in pose.get("member_poses", [])]
            if not rows:
                raise ValueError("Collapsed support families require original member observations.")
        for row in rows:
            row["frequency_percent"] = 100 * row["count"] / normalized["completed_trials"]
        originals["poses"] = rows
        originals = normalize_catalogue(originals, revision, source_path, digest,
                                         condition=condition, mesh_path=mesh_path)
    by_id = {str(row["id"]): row for row in originals["poses"]}
    if len(by_id) != len(originals["poses"]):
        raise ValueError("Duplicate original pose IDs.")
    if collapsed:
        groups = [dict(id=row.get("group_id", row["id"]), count=row["count"],
                       incidence_percent=row["frequency_percent"],
                       members=row.get("member_pose_ids", row.get("group_members")),
                       representative=row) for row in published]
    else:
        groups = deepcopy(catalogue.get("groups"))
        if groups is None:
            groups = [dict(id=row.get("group_id", row["id"]), count=row["count"],
                           incidence_percent=row["frequency_percent"], members=[str(row["id"])])
                      for row in published]
    used, group_ids, anchors = set(), set(), []
    for group in groups:
        key = str(group["id"])
        members = [str(value) for value in group["members"]]
        if (key in group_ids or not members or len(members) != len(set(members)) or
                set(members) & used or set(members) - set(by_id)):
            raise ValueError("Published groups must partition the original pose IDs.")
        group_ids.add(key)
        used.update(members)
        count = sum(by_id[member]["count"] for member in members)
        frequency = 100 * count / normalized["completed_trials"]
        if group.get("count", count) != count or abs(group.get("incidence_percent", frequency) - frequency) > 1e-9:
            raise ValueError("Published group count or incidence disagrees with its members.")
        representative = group.get("representative") or min((by_id[member] for member in members), key=lambda row: (-row["count"], str(row["id"])))
        anchor = deepcopy(representative)
        anchor.update(id=f'{normalized["workpiece"]}_group_{key}',
                      published_group_id=group["id"], group_members=sorted(members),
                      count=count, frequency_percent=frequency)
        if "incidence_percent" in anchor:
            anchor["incidence_percent"] = frequency
        anchors.append(anchor)
    if used != set(by_id):
        raise ValueError("Published groups must partition the original pose IDs.")
    grouped = deepcopy(normalized)
    grouped["poses"] = anchors
    grouped["source_provenance"]["group_adapter"] = "published_groups_with_original_observations-v1"
    originals.pop("groups", None)
    return grouped, originals


def catalogue_entries(index, condition):
    """Prefer active moving runs, retaining the historical index fallback."""
    entries = []
    for entry in index["workpieces"]:
        active = entry.get("active_moving_catalogue") if condition == "moving" else None
        path = active["path"] if active else entry["grouped_10000_catalogues"][condition]["path"]
        entries.append(dict(workpiece=entry["workpiece"], path=path, industrial=False))
    if condition == "moving":
        for entry in index.get("industrial_components", []):
            entries.append(dict(workpiece=entry["workpiece"], path=entry["catalogue"], industrial=True))
    names = [entry["workpiece"] for entry in entries]
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError("Duplicate workpieces in the published source index.")
    return entries


def import_catalogues(repo: Path, output: Path, revision: str, condition: str) -> list[Path]:
    repo, output = repo.resolve(), output.resolve()
    if output.is_relative_to(repo) or repo.is_relative_to(output):
        raise ValueError("Import destination must be separate from the source repository.")
    command = ["git", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo)]
    commit = subprocess.check_output(command + ["rev-parse", "--verify", f"{revision}^{{commit}}"], text=True).strip()

    def blob(path):
        if PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts or "\\" in path:
            raise ValueError("Unsafe source path.")
        return subprocess.check_output(command + ["show", f"{commit}:{path}"])

    def verified(path, digest):
        content = blob(path)
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f"Source checksum mismatch: {path}")
        return content

    index = json.loads(blob("index.json"))
    sources = []
    for entry in catalogue_entries(index, condition):
        part = entry["workpiece"]
        if PurePosixPath(part).name != part or part in {".", ".."} or "\\" in part:
            raise ValueError("Unsafe workpiece name.")
        path = entry["path"]
        folder = str(PurePosixPath(path).parent)
        inventory = json.loads(blob(f"{folder}/files.sha256.json"))
        raw = verified(path, inventory[PurePosixPath(path).name])
        catalogue = json.loads(raw)
        if catalogue["workpiece"] != part or catalogue.get("condition", condition) != condition:
            raise ValueError("Catalogue identity disagrees with the source index.")
        source = catalogue.get("source", {})
        mesh_path = source.get("mesh_path", f"{folder}/{part}.stl")
        mesh_hash = source.get("mesh_sha256", catalogue.get("geometry", {}).get("stl_sha256"))
        mesh = verified(mesh_path, mesh_hash)
        if entry["industrial"]:
            config_name = "native_config.json" if "native_config.json" in inventory else "config.json"
            config = verified(f"{folder}/{config_name}", inventory[config_name])
        else:
            run = source.get("run_dir", source.get("result_path"))
            config = verified(f'{run}/config.json', source["config_sha256"])
        evidence_name = catalogue.get("grouping_evidence") or next(
            name for name in ("grouping-evidence.json", "grouping_evidence.json") if name in inventory)
        evidence = verified(f"{folder}/{evidence_name}",
                            catalogue.get("grouping_evidence_sha256", inventory[evidence_name]))
        audit_files = {}
        for name in ("group_memberships.csv", "source_poses.json"):
            if name in inventory:
                audit_files[name] = verified(f"{folder}/{name}", inventory[name])
        original = None
        original_name = catalogue.get("source_orientation_catalogue")
        if original_name:
            original = json.loads(audit_files.get(original_name) or verified(
                f"{folder}/{original_name}", inventory[original_name]))
        normalized, observations = prepare_grouped_inputs(
            catalogue, commit, path, hashlib.sha256(raw).hexdigest(), original,
            condition=condition, mesh_path=mesh_path)
        destination = output / part
        if destination.exists():
            raise ValueError(f"Choose a fresh import folder: {destination}")
        destination.mkdir(parents=True)
        (destination / "catalogue.json").write_bytes(raw)
        (destination / normalized["geometry"]["stl"]).write_bytes(mesh)
        (destination / "config.json").write_bytes(config)
        (destination / "grouping-evidence.json").write_bytes(evidence)
        (destination / "grouping_geometry.json").write_bytes(evidence)
        for name, content in audit_files.items():
            (destination / name).write_bytes(content)
        write_json(destination / "poses.json", normalized)
        write_json(destination / "original_observations.json", observations)
        write_json(destination / "groups.json", dict(
            source_provenance=normalized["source_provenance"],
            groups=[dict(id=row["published_group_id"], members=row["group_members"],
                         count=row["count"], frequency_percent=row["frequency_percent"])
                    for row in normalized["poses"]]))
        with (destination / "membership.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("source_pose_id", "published_group_id"))
            for row in normalized["poses"]:
                writer.writerows((member, row["published_group_id"]) for member in row["group_members"])
        (destination / "README.md").write_text(
            f"# {part}: {condition}\n\nImported from pose revision `{commit}`.\n\n"
            f"Source: `{path}`. Original IDs, counts, groups and orientations are preserved.\n"
            "`catalogue.json` is the original published file. `poses.json` contains observed presentation anchors "
            "for the published groups; `original_observations.json` retains their individual members. "
            "The generator filters and displays individual members while preserving these group memberships.\n",
            encoding="utf-8")
        write_json(destination / "files.sha256.json", {
            item.name: hashlib.sha256(item.read_bytes()).hexdigest()
            for item in sorted(destination.iterdir()) if item.is_file()})
        sources.append(destination / "poses.json")
        print(json.dumps({"workpiece": part, "condition": condition, "poses": len(catalogue["poses"])}), flush=True)
    return sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poses-repo", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--revision", default="origin/main")
    parser.add_argument("--condition", choices=("moving", "stationary"), required=True)
    args = parser.parse_args()
    import_catalogues(args.poses_repo, args.output_root, args.revision, args.condition)


if __name__ == "__main__":
    main()
