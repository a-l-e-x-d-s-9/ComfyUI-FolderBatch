"""Copy a ComfyUI workflow to the alexds9 fork, preserving the input file."""
import argparse
import json
from pathlib import Path

TYPES = [
    "FolderBatch Video Queue",
    "FolderBatch Load Video Frames",
    "FolderBatch Text Queue",
    "FolderBatch Load Text",
    "FolderBatch Audio Queue",
    "FolderBatch Load Audio",
    "FolderBatch Image Queue",
    "FolderBatch Load Image",
    "FolderBatch Sync Queue"
]
PACKAGE = "alexds9-folderbatch"


def convert(graph):
    if isinstance(graph.get("nodes"), list):
        for node in graph["nodes"]:
            if node.get("type") in TYPES:
                node["type"] = "AlexDS9 " + node["type"]
                props = node.setdefault("properties", {})
                for key in ("aux_id", "ver"):
                    props.pop(key, None)
                props.update({"cnr_id": PACKAGE, "Node name for S&R": node["type"]})
        for subgraph in graph.get("definitions", {}).get("subgraphs", []):
            convert(subgraph)
    else:
        prompt = graph.get("prompt", graph)
        for node in prompt.values():
            if isinstance(node, dict) and node.get("class_type") in TYPES:
                node["class_type"] = "AlexDS9 " + node["class_type"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    workflow = json.loads(args.source.read_text(encoding="utf-8"))
    convert(workflow)
    with args.destination.open("x", encoding="utf-8") as output:
        json.dump(workflow, output, ensure_ascii=False, indent=2)
        output.write("\n")
