'''
Program:        stash2 - tui
Programmer:     Jake Springer
Date Started:   11/25/26
'''

from stash.main import Stash
from rich import print 
from rich.panel import Panel 
from rich.align import Align 
from rich.console import Console 
from rich.progress import track
import os
import sys
from pathlib import Path

console = Console()

class StashTUI(Stash):
    def __init__(self):
        super().__init__()
        self.run()

    def banner(self):
        print(
            Align.center(
                Panel(
                   "stash v1\n11/25/26\nFile archive utility",
                )
            )
        )
        if os.path.exists(self.config["stash_dir"]):
            print()
            print("- Storage location: " + self.config["stash_dir"])
            print()


    def run(self):
        self.banner()
        # Check if any targets before proceeded
        if not self.targets:
            print("[red]No targets found, exiting")
            return 
        target_count = len(self.targets)
        print(f"Found {str(target_count)} targets.")
        input("Press enter to continue. ")
        for t in track(self.targets, description="Running backups"):
            # Combine path with "stash_dir" if it exists
            dst = self.gen_archive_name(t)
            if os.path.exists(self.config["stash_dir"]):
                dst = os.path.join(
                    self.config["stash_dir"],
                    dst
                )            
            print(f"- {t.name} -> {dst}")
            self.archive(t, dst)

def main():
    try:
        StashTUI()
    except KeyboardInterrupt:
        sys.exit()

if __name__ == "__main__":
    main()