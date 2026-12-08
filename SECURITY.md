# Security

## Supported status

`code-tools` 0.1.x is actively maintained. If you discover a security
vulnerability or concern, please report it privately via GitHub Security
Advisories:

- **GitHub Private Vulnerability Reporting:** [Security Advisories](https://github.com/13upto200/code-tools/security/advisories/new)

Do not file a public GitHub issue for security-sensitive reports. Please include
steps to reproduce and an assessment of the impact.

## Trust boundaries

- `python-cli-editor` and `import-organizer` can modify explicitly supplied
  Python files. Preview/test modes should be preferred; backups are enabled by
  default for direct saves.
- `pycutter` writes only below the explicit output directory and refuses to
  overwrite an existing extraction file.
- `import-diagnose` launches selected target-project imports in child Python
  processes. Imported modules can execute arbitrary top-level code with the
  current user's files, network access, environment variables and permissions.
  Process isolation protects the caller from ordinary exceptions/timeouts; it
  is not a sandbox. Run it only against trusted code.
- No tool requires network access or persistent credentials by itself.

## Safe operation

1. Pass narrow, explicit file or project paths.
2. Inspect previews before applying mutations.
3. Keep backups unless a separate recovery path is already verified.
4. Do not diagnose imports from untrusted repositories in a privileged or
   secret-bearing environment.
5. Review generated code before execution.
