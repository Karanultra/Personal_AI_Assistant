# License Status

> **Important:** No final open-source license has been formally adopted yet.

Per [docs/planning/OPEN_SOURCE_RELEASE.md](docs/planning/OPEN_SOURCE_RELEASE.md), **Apache License 2.0** is the **proposed** license for newly authored code owned by project contributors, subject to confirmation of ownership and existing repository obligations by the repository owner (`karanbainade9356-png`) and contributors.

Until a formal `LICENSE` file is approved and added by the repository owner:
- All rights remain reserved by the respective authors and contributors.
- Do not redistribute this working tree or assume an active Apache-2.0 grant has already been issued.

## Proposed License

- **Apache License 2.0** — https://www.apache.org/licenses/LICENSE-2.0
  - Allows reuse, modification, and redistribution under its terms (license/notice preservation and marking modified files).
  - Does not grant trademark rights.

## Third-Party Dependencies & Notices

Third-party packages, native SDKs, models, fonts, icons, and voices carry their own licenses and are **not** covered by the proposed project license. Before any public release, a `THIRD_PARTY_NOTICES` file must audit:
- **PySide6 / Qt for Python** — review chosen Qt modules and LGPL obligations (https://doc.qt.io/qtforpython-6/licenses.html)
- **Windows SDK / C++/WinRT** and native build dependencies
- Any legacy packages listed in `requirements-legacy.txt`

See [docs/planning/OPEN_SOURCE_RELEASE.md](docs/planning/OPEN_SOURCE_RELEASE.md) for full release and licensing requirements.
