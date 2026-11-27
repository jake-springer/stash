'''
Program:        stash2 - main
Programmer:     Jake Springer
Date Started:   11/25/26
'''

import subprocess
from pathlib import Path
import os 
import json 
from datetime import datetime 

TARGETS_FILE = "/etc/stash/targets.txt"
CONFIG_FILE = "/etc/stash/config.json"

class Stash:
    def __init__(self):
        self.targets_file = TARGETS_FILE
        self.config_file = CONFIG_FILE
        self.config = self.load_config()
        self.targets = self.load_targets()

    def load_config(self):
        with open(self.config_file, "r") as f:
            return json.load(f)
        
    def archive(self, source_dir: Path, archive_path: Path) -> None:
        cmd = [
            "tar",
            "--exclude=.git",
            "--exclude=__pycache__",
            "-I", "pigz -6",
            "-cf", str(archive_path),
            "-C", str(source_dir.parent),
            source_dir.name,
        ]
        subprocess.run(cmd, check=True)

    def load_targets(self):
        with open(self.targets_file, "r") as f:
            lines = f.readlines()
        t = []
        for l in lines:
            l = l.strip()
            if l:
                if os.path.exists(l):
                    t.append(Path(l))
        return t

    def add_target_dir(self, target: Path):
        if target in self.targets:
            raise Exception("Target already exists")

        with open(self.targets_file, "a") as f:
            f.write(str(target) + "\n")
            return 

    def gen_archive_name(self, src: Path):
        now = datetime.now()
        date = now.strftime("%m-%d-%y")
        return f"{src.name.lower()}_backup_{date}.tar.gz"


if __name__ == "__main__":
    x = stash()
    x.load_targets()
    print([t.name.lower() for t in x.targets])
    console.rule()
    print([x.gen_archive_name(t) for t in x.targets])
