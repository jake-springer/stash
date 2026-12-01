# stash 

## overview
Automated backup utility for Linux. Keeps a list of target directories and creates tar.gz archives for each. 

## usage 

`stash --list`
- Displays all current target directories

`stash --add {path}`
- Adds the given path (or cwd if no path is given) to target directories list

`stash --oneshot / -o {path}`
- Creates a one-time archive of the given directory (or cwd if no path is given)
- Doesn't add the path to the target directories list
- Stores the archive with the same file naming format and into the same default stash destination.

## files/config 

**All config files are found in /etc/stash**
- config.json
    - `"stash_dir": {path}`
        - Define where all backups will be placed.
        - If this directory is invalid, stash will default to dumping archives in your cwd.
- targets.txt
    - List of target directories to archive by default, one per line. 

## todo 
- [ ] General TUI cleanup 
- [ ] Remove target directories with CLI options 
- [ ] Change config["stash_dir"] with CLI options 
- [ ] systemd service/timer setup 
- [ ] Customize archive naming scheme 
- [ ] Logging 
- [ ] More complex targets.txt with archive options 
- [ ] Check for redundant backups (eg. "Desktop/Code" and "Desktop/")
- [ ] Make sure stash_dir isn't in targets.txt

## problems  