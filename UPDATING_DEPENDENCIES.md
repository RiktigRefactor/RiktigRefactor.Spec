# Updating dependencies

Dependabot updates the GitHub Actions and the .NET tools in `.config/dotnet-tools.json`.
These are updated by hand:

- .NET SDK, Node and markdownlint-cli2: their versions in `.mise.toml`, then run `mise lock`.
