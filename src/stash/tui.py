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
import argparse 

console = Console()
parser = argparse.ArgumentParser(description="Backup utility.")
#parser.add_argument("--add", help="Add directory to backup targets")
parser.add_argument(
    "--add",
    help="Add directory to backup targets. Defaults to current directory.",
    nargs="?",
    const=Path.cwd(),
    default=None
)
parser.add_argument("--list", action="store_true", help="List target directories")
parser.add_argument(
    "-o", "--oneshot",
    nargs="?",
    const=Path.cwd(), 
    default=None 
)

args = parser.parse_args()

class StashTUI(Stash):
    def __init__(self):
        super().__init__()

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

    def list_paths(self):
        self.banner()
        print()
        print("[bold]Target directories:")
        for t in self.targets: 
            print("- " + str(t))
        print()
        return

    def add_user_path(self, t: Path):
        '''
        Add path to self.target_dirs, typically triggered by "--add"
        '''
        if t in self.targets:
            print("Can't do, path already exists in list.")
            return 
        if not os.path.exists(t):
            print("Path doesn't exist, skipping.")
            return 
        self.add_target_dir(t)
        print("Successfully added path: " + str(t))
        return 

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
    if args.list:
        StashTUI().list_paths()
        return
    
    elif args.add:
        try: 
            StashTUI().add_user_path(args.add)
        except PermissionError:
            print("Permission denied. Try running as root.")
            return 
        return 
    try:
        StashTUI().run()
    except KeyboardInterrupt:
        sys.exit()

if __name__ == "__main__":
    main() 