# AcSecurity · Python Legacy 1.2.5

AcSecurity checks source files for possible hardcoded credentials, runs Pylint on Python projects and uses pip-audit to check installed Python packages. Use the Legacy branch for Python. [2.0-Development](https://github.com/austincabler13/AcSecurity/tree/2.0-Development) is active. The 2.0 branch is reserved for the full C# release.

## Install

Use Python 3.12 or later in a virtual environment. From the repository root, run the following to install this checkout.

~~~sh
python -m pip install .
acsecurity --version
acsecurity --help
~~~

For a published release, use `python -m pip install AcSecurity`.

## Scan

~~~sh
acsecurity /path/to/project --backup --report --output-dir ./results
~~~

- The directory argument is required. Run from a trusted environment. The dependency check queries online vulnerability services about packages installed in the scanner environment. It does not install or inspect the target's requirements file.
- Source checks look for quoted assignments in Python, JavaScript, Java, HTML, C, C#, C++ and Lua. Matches need manual review. These checks can miss credentials or flag examples.
- The optional --backup creates a timestamped copy in a sibling backups directory before scanning. It skips links, junctions and directories named backups. Protect these copies like the source.
- issues.txt is always written after a scan. --report adds report.json with version, issues and errors. Output defaults to the current directory. Earlier outputs are archived in history/ when replaced.
- Exit 0 means the checks completed, possibly with findings. Exit 2 means invalid arguments or an incomplete scan. Review errors before relying on the result.

## Safe use

Use a dedicated virtual environment and a trusted working directory. Keep reports and backups outside public or shared folders. They can contain filenames, package details and private source. Do not run the scanner with elevated privileges. Use an isolated sandbox for unfamiliar code. Dependency checks contact external services with installed package names and versions. An unpublished or private dependency may produce an incomplete scan.

The standalone backup helper takes an explicit directory argument. Run python legacy/scripts/backup_script.py /path/to/project. It never removes old backups.

## Development

The Python entry point is legacy/src/scanner.py. Run tests and build the wheel from the root.

~~~sh
python -m unittest discover -s legacy/tests
python -m pip install build
python -m build
~~~

## Publishing

Push a matching v1.x.y tag at the tested Legacy branch tip to publish to PyPI using the PYPI_API_TOKEN repository secret. Ordinary branch pushes only build and test.

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a new feature branch.
3. Make your changes.
4. Commit your changes with a clear message.
5. Push your branch to your fork.
6. Submit a pull request.

## ⚖️License

This project is licensed under the GNU General Public License v3. See the [LICENSE](docs/LICENSE) file for details.

## 🔨Founder

**Austin Cabler**  
[GitHub Profile](https://github.com/austincabler13)  
Contact: [austin_cabler@icloud.com](mailto:austin_cabler@icloud.com)

### 🧑‍💻About the Founder

I am the founder of AcSecurity. As the sole developer on this project, I created AcSecurity to simplify security for users, and make security checks easier to use. I will always strive to make AcSecurity user-friendly.

### 🗒️Acknowledgments

If you would like to contribute to this project, please contact me or go to [Contribute](CONTRIBUTING.md) . As a solo developer, I would love to receive help from individuals interested in my project.

## 📛Badges

- [![Python Package](https://github.com/austincabler13/AcSecurity/actions/workflows/python-publish.yml/badge.svg?branch=Legacy)](https://github.com/austincabler13/AcSecurity/actions/workflows/python-publish.yml)

Copyright (C) 2024  Austin Cabler
