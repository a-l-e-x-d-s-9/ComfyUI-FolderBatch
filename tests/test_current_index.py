"""Exercise queue nodes without requiring ComfyUI or media decoding packages."""

import ast
from collections import OrderedDict
import copy
import fnmatch
import glob
import json
import math
import os
from pathlib import Path
import random
import tempfile
import unittest


SOURCE_PATH = Path(__file__).resolve().parents[1] / "nodes" / "folder_batch_nodes.py"
source = ast.parse(SOURCE_PATH.read_text(encoding="utf-8"))
# Load the actual queue classes and their helpers; omit media loaders and server routes.
definitions = []
for definition in source.body:
    if isinstance(definition, ast.FunctionDef) and definition.name != "load_audio_file":
        definitions.append(definition)
    elif isinstance(definition, ast.ClassDef) and (
        definition.name.startswith("FB_Folder") or definition.name == "_QueuedImage"
    ):
        definitions.append(definition)
namespace = {
    "os": os, "fnmatch": fnmatch, "glob": glob, "random": random, "Path": Path, "OrderedDict": OrderedDict,
}
exec(compile(ast.Module(body=definitions, type_ignores=[]), str(SOURCE_PATH), "exec"), namespace)

CASES = [
    ("Image", {}, "image_limit", ("image_path", "file_name", "image_count", "progress")),
    ("Video", {}, "video_limit", ("video_path", "file_name", "video_count", "progress")),
    ("Audio", {}, "audio_limit", ("audio_path", "file_name", "audio_count", "progress")),
    ("Text", {}, "text_limit", ("text_path", "file_name", "text_count", "line_index", "progress")),
    ("Sync", {"use_image": True}, "item_limit",
     ("base_name", "image_path", "video_path", "text_path", "line_index", "audio_path", "item_count", "progress")),
]


class CurrentIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        for name in ("a", "b", "c", "d"):
            for extension in ("png", "mp4", "wav", "txt"):
                (self.folder / f"{name}.{extension}").write_text("first\n\nthird\n", encoding="utf-8")

    def run_queue(self, node, kind, options, **kwargs):
        folder_key = "common_folder" if kind == "Sync" else "folder"
        return node.run(**{folder_key: str(self.folder), **options, **kwargs})

    def outputs(self, node, response):
        self.assertEqual(len(response["result"]), len(node.RETURN_TYPES))
        self.assertEqual(len(node.RETURN_NAMES), len(node.RETURN_TYPES))
        return dict(zip(node.RETURN_NAMES, response["result"]))

    def test_queues_disable_output_cache_for_identical_inputs(self):
        for kind, _, _, _ in CASES:
            with self.subTest(kind=kind):
                queue_type = namespace[f"FB_Folder{kind}Queue"]
                # ComfyUI invokes the hook on the class with the node's inputs.
                inputs = {
                    name: definition[1]["default"]
                    for name, definition in queue_type.INPUT_TYPES()["required"].items()
                }
                first = queue_type.IS_CHANGED(**inputs)
                second = queue_type.IS_CHANGED(**inputs)
                self.assertTrue(math.isnan(first))
                self.assertTrue(math.isnan(second))
                self.assertNotEqual(first, second)

    def test_completed_batch_rescans_on_restart(self):
        for kind, options, _, _ in CASES:
            with self.subTest(kind=kind):
                node = namespace[f"FB_Folder{kind}Queue"]()
                for index in range(4):
                    self.run_queue(node, kind, options, start_at=index, queue_all=True)
                added_paths = [self.folder / f"0.{extension}" for extension in ("png", "mp4", "wav", "txt")]
                for path in added_paths:
                    path.write_text("new item\n", encoding="utf-8")
                try:
                    response = self.run_queue(node, kind, options, start_at=0, queue_all=True)
                    outputs = self.outputs(node, response)
                    self.assertEqual(outputs.get("file_name", outputs.get("base_name")), "0")
                    self.assertEqual(outputs["current_index"], 0)
                    self.assertEqual(response["ui"]["queue_count"], (5,))
                finally:
                    for path in added_paths:
                        path.unlink()

    def test_index_tracks_each_execution_in_all_queue_modes(self):
        for kind, options, limit_name, previous_outputs in CASES:
            for auto_queue, queue_all in ((False, False), (True, False), (False, True), (True, True)):
                with self.subTest(kind=kind, auto_queue=auto_queue, queue_all=queue_all):
                    node = namespace[f"FB_Folder{kind}Queue"]()
                    self.assertEqual(node.RETURN_NAMES, (*previous_outputs, "current_index"))
                    self.assertEqual(node.RETURN_TYPES[-1], "INT")
                    # Resume at 1, reach the limited last item, then start a fresh pass.
                    for index in (1, 2, 0):
                        response = self.run_queue(
                            node, kind, options, start_at=index, auto_queue=auto_queue,
                            queue_all=queue_all, order_by="Z-A", **{limit_name: 3},
                        )
                        outputs = self.outputs(node, response)
                        self.assertEqual(outputs["current_index"], index)
                        self.assertEqual(outputs.get("file_name", outputs.get("base_name")), ("d", "c", "b")[index])
                        self.assertAlmostEqual(outputs["progress"], (index + 1) / 3)
                        count_name = "item_count" if kind == "Sync" else f"{kind.lower()}_count"
                        self.assertEqual(outputs[count_name], 4)
                        self.assertEqual(response["ui"]["start_at"], (index,))
                        self.assertEqual(response["ui"]["queue_count"], (3,))

    def test_index_uses_clamped_selection(self):
        for kind, options, limit_name, _ in CASES:
            for requested, expected in ((-3, 0), (99, 1)):
                with self.subTest(kind=kind, start_at=requested):
                    node = namespace[f"FB_Folder{kind}Queue"]()
                    response = self.run_queue(node, kind, options, start_at=requested, **{limit_name: 2})
                    self.assertEqual(self.outputs(node, response)["current_index"], expected)
                    self.assertEqual(response["ui"]["start_at"], (expected,))

    def test_empty_queue_has_no_current_index(self):
        empty_folder = self.folder / "empty"
        empty_folder.mkdir()
        for kind, options, _, _ in CASES:
            with self.subTest(kind=kind):
                node = namespace[f"FB_Folder{kind}Queue"]()
                folder_key = "common_folder" if kind == "Sync" else "folder"
                response = node.run(**{folder_key: str(empty_folder), **options}, queue_all=True)
                outputs = self.outputs(node, response)
                self.assertEqual(outputs["current_index"], -1)
                self.assertEqual(outputs["progress"], 0.0)
                self.assertEqual(response["ui"]["queue_count"], (0,))

    def test_text_queue_index_is_distinct_from_original_line_index(self):
        node = namespace["FB_FolderTextQueue"]()
        response = node.run(source_mode="file", unit_mode="line", text_path=str(self.folder / "a.txt"), start_at=1, queue_all=True)
        outputs = self.outputs(node, response)
        self.assertEqual(outputs["current_index"], 1)
        self.assertEqual(outputs["line_index"], 2)

    def test_sync_index_tracks_expanded_lines_after_skipping_missing_sets(self):
        (self.folder / "a.png").unlink()
        node = namespace["FB_FolderSyncQueue"]()
        response = self.run_queue(node, "Sync", {"use_image": True, "use_text": True}, text_unit_mode="line", start_at=1, queue_all=True)
        outputs = self.outputs(node, response)
        self.assertEqual(outputs["base_name"], "b")
        self.assertEqual(outputs["current_index"], 1)
        self.assertEqual(outputs["line_index"], 2)
        self.assertEqual(outputs["item_count"], 6)


class FolderSortingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.images = self.folder / "images"
        self.texts = self.folder / "texts"
        for name, timestamp in (
            ("root.jpg", 40),
            ("a/2.jpg", 20),
            ("a/1.jpg", 30),
            ("a/nested/1.jpg", 15),
            ("a-first/1.jpg", 10),
            ("b/4.jpg", 5),
            ("b/3.jpg", 25),
        ):
            image = self.images / name
            image.parent.mkdir(parents=True, exist_ok=True)
            image.touch()
            os.utime(image, (timestamp, timestamp))
            text = self.texts / Path(name).with_suffix(".txt")
            text.parent.mkdir(parents=True, exist_ok=True)
            text.write_text("prompt", encoding="utf-8")

    def image_order(self, **options):
        node = namespace["FB_FolderImageQueue"]()
        paths = []
        for index in range(7):
            response = node.run(folder=str(self.images), start_at=index, **options)
            self.assertEqual(response["ui"]["queue_count"], (7,))
            paths.append(Path(response["result"][0]).relative_to(self.images).as_posix())
        return paths

    def test_name_and_date_sort_within_alphabetical_folders(self):
        names = ["root.jpg", "a/1.jpg", "a/2.jpg", "a/nested/1.jpg", "a-first/1.jpg", "b/3.jpg", "b/4.jpg"]
        dates = ["root.jpg", "a/2.jpg", "a/1.jpg", "a/nested/1.jpg", "a-first/1.jpg", "b/4.jpg", "b/3.jpg"]
        self.assertEqual(self.image_order(sort_by="Name"), names)
        self.assertEqual(self.image_order(sort_by="Date"), dates)
        self.assertEqual(self.image_order(sort_by="Name", order_by="Z-A"), dates)
        self.assertEqual(self.image_order(sort_by="Date", order_by="Z-A"), names)

    def test_random_seed_only_reorders_files_within_folders(self):
        orders = []
        for seed in range(5):
            paths = self.image_order(sort_by="Random", seed=seed)
            self.assertEqual(paths, self.image_order(sort_by="Random", seed=seed))
            self.assertEqual(
                [Path(path).parent.as_posix() for path in paths],
                [".", "a", "a", "a/nested", "a-first", "b", "b"],
            )
            descending = paths[:1] + paths[1:3][::-1] + paths[3:5] + paths[5:][::-1]
            self.assertEqual(self.image_order(sort_by="Random", order_by="Z-A", seed=seed), descending)
            orders.append(tuple(paths))
        self.assertGreater(len(set(orders)), 1)

    def test_explicit_globs_and_overlapping_patterns(self):
        get_files = namespace["get_files"]
        self.assertEqual(get_files(self.images, "b/*.jpg;b/3.jpg"), [
            str(self.images / "b/3.jpg"), str(self.images / "b/4.jpg"),
        ])
        self.assertEqual(len(get_files(self.images, "*.jpg;a/*.jpg;*.jpg")), 7)

    def test_image_queue_scans_dot_prefixed_folders(self):
        for directory, filename in ((".v03", "1.jpeg"), (".v02", "2.jpeg")):
            folder = self.images / directory
            folder.mkdir()
            (folder / filename).touch()
            (folder / ".ignored.jpeg").touch()

        node = namespace["FB_FolderImageQueue"]()
        for index, expected in enumerate((".v02/2.jpeg", ".v03/1.jpeg")):
            response = node.run(folder=str(self.images), extension="*.jpeg", start_at=index, sort_by="Random")
            self.assertEqual(response["ui"]["queue_count"], (2,))
            self.assertEqual(response["result"][0], str(self.images / expected))

    def test_submitted_images_keep_their_paths_and_batch_order_after_files_are_added(self):
        queue_type = namespace["FB_FolderImageQueue"]
        prepare = namespace["prepare_image_queues"]
        settings = {"folder": str(self.images), "start_at": 0, "image_limit": 2}
        graph = {
            "q": {"class_type": "FolderBatch Image Queue", "inputs": settings},
            "output": {"class_type": "Output", "inputs": {"path": ["q", 0]}},
        }
        submission = {"prompt": graph, "client_id": str(self.folder), "partial_execution_targets": ["output"]}
        prepare(submission)
        prepared = copy.deepcopy(graph)
        first = json.loads(json.dumps(prepared))["q"]["folderbatch_image"]
        self.assertEqual(first["image_path"], str(self.images / "root.jpg"))
        self.assertEqual(first["image_count"], 7)
        self.assertEqual(first["queue_count"], 2)

        (self.images / "000.jpg").touch()
        reopened = queue_type.PREPARE_QUEUED_OUTPUTS(prepared["q"], client_id=str(self.folder), node_id="q")
        actual = queue_type().run(**settings, prompt=prepared, unique_id="q")
        self.assertEqual(actual["result"], reopened)
        self.assertEqual(actual["result"], (first["image_path"], "root", 7, 0.5, 0))
        self.assertEqual(actual["ui"]["queue_count"], (2,))

        graph["q"] = {"class_type": "FolderBatch Image Queue", "inputs": dict(settings, start_at=1)}
        prepare(submission)
        self.assertEqual(graph["q"]["folderbatch_image"]["image_path"], str(self.images / "a/1.jpg"))

        # An archived prompt is freshly submitted, even when it includes an old selection.
        submission["prompt"] = json.loads(json.dumps(prepared))
        prepare(submission)
        refreshed = submission["prompt"]["q"]["folderbatch_image"]
        self.assertEqual(refreshed["image_path"], str(self.images / "000.jpg"))
        self.assertEqual(refreshed["image_count"], 8)

    def test_submitted_image_queue_defers_linked_folder_inputs(self):
        queue_type = namespace["FB_FolderImageQueue"]
        spec = {"inputs": {"folder": ["folder", 0]}, "folderbatch_image": {"image_path": "/stale.jpg"}}
        self.assertIsNone(queue_type.PREPARE_QUEUED_OUTPUTS(spec, client_id="client", node_id="q"))
        self.assertNotIn("folderbatch_image", spec)
        actual = queue_type().run(folder=str(self.images), prompt={"q": spec}, unique_id="q")
        self.assertEqual(actual["result"][0], str(self.images / "root.jpg"))

    def test_sync_by_name_keeps_duplicate_names_in_separate_folders(self):
        node = namespace["FB_FolderSyncQueue"]()
        actual = []
        for index in range(7):
            response = node.run(
                use_image=True, image_folder=str(self.images),
                use_text=True, text_folder=str(self.texts),
                start_at=index, sort_by="Random", seed=1,
            )
            self.assertEqual(response["ui"]["queue_count"], (7,))
            _, image_path, _, text_path, *_ = response["result"]
            image = Path(image_path).relative_to(self.images)
            self.assertEqual(Path(text_path).relative_to(self.texts), image.with_suffix(".txt"))
            actual.append(image.as_posix())
        self.assertEqual(actual, self.image_order(sort_by="Random", seed=1))


if __name__ == "__main__":
    unittest.main()
