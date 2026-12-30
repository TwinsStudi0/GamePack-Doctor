# GamePack Doctor

Check a game project before sending a ZIP to a teammate. This small offline Python CLI reads folders and ZIP entries without extracting or changing them. No dependencies beyond Python 3.10+.

## Quick start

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

## Scope of v0.1.0

Engine markers identify Godot and Unity. Generic checks apply to both. Unity metadata checks use the Assets directory name as a heuristic. Review false positives manually. Only the first 512 bytes per file are inspected. A clean report cannot guarantee working references, absence of secrets, archive integrity or a successful build. Use trusted, reasonably sized inputs. Reports contain filenames, so review before posting.

## Contributing

Please include a small synthetic example, expected finding and Python version. Run the tests before submitting changes. Keep private game assets out of reports and fixtures.

MIT licensed.
