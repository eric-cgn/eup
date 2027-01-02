# Changes

## 1.5

- `destination`, `remove`, and `keep` can start with `%system_folder%`, `%control_panels%`, `%extensions%`, or `%apple_menu%`, the folders on the startup disk, as they can with `%chosen%`. On System 7 the installer finds them with FindFolder. On System 6 all four are the System Folder.
- `restart = yes` on a component makes the last window say "PRODUCT is installed and requires a restart." with Restart and Quit. Restart asks the Finder to restart under System 7, and uses the Shutdown Manager under System 6.
- `system = 6` or `system = 7` on a component limits it to systems before System 7, or to System 7 and later. A component for the other system isn't installed, listed, or counted. A group with no components left has no heading.
- Install is dim if the startup disk or the chosen disk lacks the room for its part. When they are one disk, the needs add up. If the startup disk is the one that's short, the window says "Not enough room on the startup disk."
- The install folder isn't made when nothing goes into it.
- A file replaced in a startup disk folder keeps its place in the Finder window.
- The installer program answers the Finder's quit event, so Shut Down and Restart from the Finder can quit an installer that is open.
- Installers from INI files without these keys behave as in 1.4.
- The release disk's Read Me carries the part number, #1E6-DE01-V15.

## 1.4

- StuffIt Expander no longer leaves a `.ungz` file beside an installer it decodes from `.hqx` or `.bin`. The installer's data fork now starts with `EUP `, not a gzip stream.
- The release disk's Read Me carries the part number, #1E6-DE01-V14.

## 1.3

- Reworded messages in the installer, EUP, and `eup`. Check messages start with a capital letter.
- The installed folder goes in a free place in its window, not over another icon.
- Folders the installer makes open by Icon.
- The installer's windows and Choose… are centered on the main screen.
- The installer has a menu bar (About, desk accessories, Quit) and works alongside other applications under MultiFinder and System 7, also while installing.
- Folders the installer makes get a window, so System 6 no longer stacks their icons in one column.
- `version_string`: a version to show, such as `2.0.1-dev-46a0304`.
- An upgrade never removes what `keep` names. Naming an item in both is a warning, not an error.
- The CI checks that `prebuilt/` is what the source builds.
- Choose… takes an earlier install as the place: Save with its folder's name, or with the folder open. Standard File refused the name before. On System 7 it has New Folder.
- If a file the installer would replace or remove is open, such as the application, it stops before writing anything, naming the file and the application to quit. 1.0 went on without a word and left `~Name` beside the file.
- A file that can't be replaced is put back as it was, and the installer says which.
- `require` in `[upgrade]`: software that must be installed first, found as `detect` finds it. Without it, the installer refuses to install and writes nothing. A `require` without `detect` is an error.
- The release disk's Read Me carries the part number, #1E6-DE01-V13.
- The release disk is named EUP Program Disk.
- The stated minimum is System 6.0.3, where an EUP installer was tested.

## 1.0

First release.
