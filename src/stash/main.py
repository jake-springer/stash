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
    def __init__(self, verbose=False):
        self.targets_file = Path(TARGETS_FILE)
        self.config_file = Path(CONFIG_FILE)
        self.verbose = verbose 
        self.config = self.load_config()
        self.targets = self.load_targets()
        if self.verbose:
            self.report("Running in verbose mode.")
        self.save_targets() # save targets file in case it was updated

    def report(self, msg):
        if self.verbose:
            print(msg)

    def load_config(self):
        self.report("Loading config file...")
        with open(self.config_file, "r") as f:
            data = json.load(f)
            self.report(data)
            return data
        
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
        if not lines:
            return None 
        t = []
        for l in lines:
            l = Path(l.strip())
            if l:
                if l in t: # target already exists, skip
                    self.report(f"Duplicate path '{l}', skipping.")
                    continue
                elif os.path.exists(l):
                    t.append(Path(l))
                    self.report("-> Adding target dir" + str(l))
        return t

    def save_targets(self):
        with open(self.targets_file, "w") as f:
            for t in self.targets:
                f.write(f"{t}\n")
        self.report("Saved targets file at " + str(self.targets_file))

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