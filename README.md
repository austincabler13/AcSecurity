# AcSecurity

AcSecurity checks source code for possible hardcoded credentials, audits installed Python dependencies and reports code quality issues. **Python 1.2.5** is the final Legacy release. **AcSecurity 2.0** is in development in C#.

[Install from PyPI](https://pypi.org/project/AcSecurity/1.2.5/) · [Python guide](https://github.com/austincabler13/AcSecurity/tree/Legacy#readme) · [C# development](https://github.com/austincabler13/AcSecurity/tree/2.0-Development#readme)

## Run the Python scanner

Use Python 3.12 or later in a dedicated virtual environment. From a trusted directory, replace the example path with your project directory.

~~~sh
python -m pip install AcSecurity==1.2.5
acsecurity --version
acsecurity ./my-project --report --output-dir ./results
~~~

Read **results/issues.txt** for findings and **results/report.json** for structured output. Check for errors before relying on a clean result. The dependency audit checks the active Python environment and contacts external services. Keep reports and backups private.

## Repository guide

| Branch | What belongs here |
| --- | --- |
| [main](https://github.com/austincabler13/AcSecurity) | Project overview and documentation |
| [Legacy](https://github.com/austincabler13/AcSecurity/tree/Legacy) | Python source, tests and packaging |
| [2.0-Development](https://github.com/austincabler13/AcSecurity/tree/2.0-Development) | Active C# work using .NET 10 |
| [2.0](https://github.com/austincabler13/AcSecurity/tree/2.0) | Reserved for the full C# release |

## Contributing

Read the [contribution guide](CONTRIBUTING.md) and [code of conduct](CODE_OF_CONDUCT.md). See the [Python license](https://github.com/austincabler13/AcSecurity/blob/Legacy/docs/LICENSE) or the [C# license](https://github.com/austincabler13/AcSecurity/blob/2.0-Development/LICENSE) for the branch you use.

Created by [Austin Cabler](https://github.com/austincabler13).
