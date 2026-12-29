#!/usr/bin/env python3
"""Recipe patches 0007 and 0008 in the recipe's own start.sh and prepare.sh, with the stand-ins of its own tests for ssh, docker and the second
Spark. Needs scripts/fetch.sh first; no Spark, no network."""
import os
import sys
import unittest
from pathlib import Path

RECIPE = Path(__file__).resolve().parent.parent / "recipe"
os.environ["SCRIPTS_DIR"] = str(RECIPE)
sys.path.insert(0, str(RECIPE / "scripts"))
import test_scripts as recipe  # noqa: E402

TABLES = {"model-00047-of-00048.safetensors": 101535150936, "model-00048-of-00048.safetensors": 101537926640}


class Alias(recipe.StartRestart):
    def starts(self, **settings):
        code, out = self.run_script(["start.sh", "restart"], {"PREPARE": "0", **settings})
        self.assertEqual(code, 0, out)
        log = (self.sim / "docker.log").read_text().splitlines()
        return {line.split()[0]: line.split() for line in log if " docker run -d " in line}

    def test_unset_no_alias(self):
        for command in self.starts().values():
            self.assertNotIn("--alias", command)

    def test_set_goes_to_the_first_spark(self):
        commands = self.starts(SERVED_ALIAS="second-name")
        self.assertEqual(commands["head"][commands["head"].index("--alias") + 1], "second-name")
        self.assertNotIn("--alias", commands["w1"])


class Engram(recipe.ScriptTest):
    def setUp(self):
        super().setUp()
        stand_ins = {
            "flock": "exit 0", "nvidia-smi": "exit 0", "rsync": "exit 0",
            "hf": 'echo ran >> "$SIM/hf.log"',
            "docker": 'case "$*" in *tf.hash*) cat "$SIM/hash" ;; esac',
        }
        for name, body in stand_ins.items():
            (self.tmp / "bin" / name).write_text(f"#!/bin/sh\n{body}\n")
            (self.tmp / "bin" / name).chmod(0o755)
        with (self.repo / "scripts" / "nodes.sh").open("a") as nodes:
            nodes.write("\ndetect_links() { HEAD_ADDR=a HEAD_DEV=a HEAD_HCAS=a WORKER_ADDR=b WORKER_DEV=b WORKER_HCAS=b; }\n"
                        "image_ident() { echo same; }\nworker_image_ident() { echo same; }\n")
        (self.repo / "scripts" / "generate_assets.sh").write_text("#!/bin/sh\n")
        (self.model / "config.json").write_text('{"quantization_config": {"quant_method": "exl3", "codebook": "mul1"}}')
        (self.model / "tokenizer.json").write_text("{}")
        (self.sim / "hash").write_text(self.bash("image_hash")[1])
        self.folder = self.home / ".cache/huggingface/hub/models--deepseek-ai--DeepSeek-V4.1-Flash-1214/snapshots/1589ebaad349c28fa53ee02584ff0b48c1728522"
        self.folder.mkdir(parents=True)
        for name in ("config.json", "model.safetensors.index.json"):
            (self.folder / name).write_text("{}")
        for name, size in TABLES.items():
            with (self.folder / name).open("wb") as table:
                table.truncate(size)  # the published size, no blocks on the drive

    def prepare(self):
        code, out = self.run_script(["scripts/prepare.sh"])
        return code, out, (self.sim / "hf.log").exists()

    def test_all_here_says_so_and_asks_nobody(self):
        code, out, asked = self.prepare()
        self.assertEqual(code, 0, out)
        self.assertIn("Engram shards already here", out)
        self.assertNotIn("Downloading Engram shards", out)
        self.assertFalse(asked)

    def test_one_missing_is_a_download(self):
        (self.folder / list(TABLES)[1]).unlink()
        code, out, asked = self.prepare()
        self.assertNotEqual(code, 0, out)  # the stand-in for hf brings nothing
        self.assertIn("Downloading Engram shards", out)
        self.assertTrue(asked)

    def test_a_file_of_another_size_is_refused(self):
        os.truncate(self.folder / list(TABLES)[0], 1000)
        code, out, _ = self.prepare()
        self.assertNotEqual(code, 0, out)
        self.assertIn("is 1000 bytes, not 101535150936", out)


def load_tests(loader, _tests, _pattern):
    """These tests only, not those of the recipe's classes they are built on."""
    return unittest.TestSuite(case(name) for case in (Alias, Engram) for name in vars(case) if name.startswith("test_"))


if __name__ == "__main__":
    unittest.main()
