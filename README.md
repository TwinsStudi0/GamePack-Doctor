# GamePack Doctor

**Offline game project inspector · 0.3.0**
Find missing resources, review risky filenames and make a filtered ZIP before handing a project to someone else.

## Try it in 30 seconds

Open **GamePack.html** and select **Try demo**. Six synthetic files produce five findings. The demo uses placeholder bytes and is not a playable game.

| What appears | What to try |
| --- | --- |
| A path case mismatch and a missing Godot resource | Search for “missing” to isolate the broken reference |
| An identical asset | Open **Review export**, filter for “backup” and uncheck that file |
| An excluded .env file | Check the excluded count. It should now be two |
| A Git LFS pointer | Select Error to isolate it. Download the report to see every finding |

## Start in a browser

1. [Download the project ZIP](https://github.com/TwinsStudi0/GamePack-Doctor/archive/refs/heads/main.zip) and extract it.
2. Open **GamePack.html** locally in a recent desktop Chrome or Edge. No server, installation, API key or login is needed.
3. Choose a folder or drop a ZIP. Search by path, filter by severity and review the suggested actions.
4. Search for “Excluded” and expand **Review export** to select files. Save an HTML or JSON report if needed. Keep the source as your backup.

| Input | Browser checks |
| --- | --- |
| Unity | Editor version, package manifest, missing file metadata, repeated GUIDs and unresolved GUID references in selected text assets |
| Godot | Project markers and quoted res:// references in scenes, scripts, resources and project settings, including case mismatches |
| Unreal | JSON and FileVersion checks on descriptors up to 1 MiB, first module at the conventional Build.cs path |
| Blender | Recognizes BLENDER, gzip and Zstandard signatures. No decompression or scene validation |
| Duplicate assets | Size, CRC and byte comparison on selected image, audio and model extensions. Both copies stay selected until you choose otherwise |
| All projects | Conflicting or unsafe paths, Git LFS pointers, selected private filenames, private key headers and AWS access key patterns |

### Export and limitations

The browser creates a new stored ZIP. It skips .git, .godot, __MACOSX, .DS_Store, selected private filenames and Unity Library, Temp, Logs and obj folders next to a project marker. Path conflicts and detected credential patterns block export. Other findings remain for manual review. Empty directories, timestamps and executable modes are not preserved. Reports include filenames, resource paths and manual exclusions. JSON excluded counts automatic exclusions only. Manual exclusions appear in manualExclusions. Excluding a file does not rescan references or clear safety blocks.

Use trusted UTF-8 ZIPs with stored or deflated files. Limits are 20,000 entries, 256 MiB input and expanded content, 100 Godot roots and fewer than 50,000 findings. Large scans can use several times the input size in memory. Text inspection covers selected extensions up to 1 MiB per file and 32 MiB total. ZIP64, encrypted archives and archived symlinks are unsupported. Dynamic references, installed packages and binary assets need manual verification. This is a preflight check, not a build or security guarantee.

### Development

- Run python -m unittest for CLI tests.
- Run node test_core.mjs with Node 24 for archive round trips, corruption checks and project rules.
- Optional browser suite: install Playwright with pip, run python -m playwright install chromium and python -m unittest browser_tests.

## Python CLI

Check a game project before sending a ZIP to a teammate. This small offline Python CLI reads folders and ZIP entries without extracting or changing them. No dependencies beyond Python 3.10+.

### Quick start

    python doctor.py path/to/project.zip
    python doctor.py path/to/project
    python -m unittest -v

On Windows you can use py instead of python. Output is JSON. Exit codes are 0 for no findings, 1 for findings and 2 for input errors.

## Reading the report

- missing_meta or duplicate_guid — check version control for the original Unity metadata before regenerating it.
- missing_manifest — include Packages/manifest.json alongside ProjectSettings.
- case_collision or duplicate — rename conflicting entries and update references.
- lfs_pointer — fetch the original asset with Git LFS before packaging.
- private_file_name — review .env and private key filenames before sharing.
- unsafe_path — rebuild the archive using relative paths.

### CLI scope

Engine markers identify Godot and Unity. Generic checks apply to both. Unity metadata checks use the Assets directory name as a heuristic. Review false positives manually. Only the first 512 bytes per file are inspected. A clean report cannot guarantee working references, absence of secrets, archive integrity or a successful build. Use trusted, reasonably sized inputs. Reports contain filenames, so review before posting.

## Contributing

Please include a small synthetic example, expected finding and Python version. Run the tests before submitting changes. Keep private game assets out of reports and fixtures.

MIT licensed.
