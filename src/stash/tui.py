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
parser.add_argument("--list", "-l", action="store_true", help="List target directories")
parser.add_argument(
    "-o", "--oneshot",
    nargs="?",
    const=Path.cwd(), 
    default=None 
)

parser.add_argument("--verbose", "-v", action="store_true", help="Verbose mode")

args = parser.parse_args()

class StashTUI(Stash):
    def __init__(self):
        super().__init__(args.verbose)

    def oneshot(self, src_path):
        if src_path == ".":
            src_path = Path.cwd()
        src_path = Path(src_path)
        if not os.path.exists(src_path):
            print("[red]Target path doesn't exist")
            return 
        dst = self.gen_archive_name(src_path)
        #todo: this check should be done in main.py
        if os.path.exists(self.config["stash_dir"]):
            dst = os.path.join(
                self.config["stash_dir"],
                dst
            )
        #todo:  use a rich loading wheel or something to make
        #       this prettier that'd be cool
        print("\nCreating new archive") 
        print(f"- {src_path.name} -> {dst}")
        print("This may take awhile, please wait.\n")
        self.archive(src_path, dst)
        print("\n[green]Done!\n")
        return 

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
        if t == ".":
            t = Path.cwd()
        else:
            t = Path(t)
        if t in self.targets:
            print("\n[red]Can't do, path already exists in list.")
            return 
        if not os.path.exists(t):
            print("\n[red]Path doesn't exist, skipping.")
            return 
        if t == Path(self.config["stash_dir"]):
            print("\n[red]Can't add stash_dir as a target, skipping.")
            return
        self.add_target_dir(t)
        print("Successfully added path: " + str(t))
        return 

    def run(self):
        self.banner()
        # Bail if no targets configured 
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
    # Eval CLI args 
    if args.list: 
        StashTUI().list_paths()
        return
    elif args.oneshot:
        StashTUI().oneshot(args.oneshot)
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