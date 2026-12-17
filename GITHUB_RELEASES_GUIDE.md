# Publishing Hexlify to GitHub

## Repository history

The Git history contains the source snapshots for:

- v0.1.0 — initial binary/hex conversion
- v0.2.0 — encoding support and ASCII preview
- v0.3.0 — byte filtering and terminal colorization
- v0.4.0 — binary file comparison
- v0.5.0 — Shannon entropy analysis
- v0.6.0 — hash calculation and verification
- v1.0.0 — stable release

Each annotated version tag points to the corresponding archived source snapshot. The history was reconstructed from the supplied release ZIPs; commit and tag creation timestamps therefore represent the reconstruction, not the original development dates.

## Import the prepared Git history

Download `hexlify-release-history.bundle`, then run:

```bash
git clone /path/to/hexlify-release-history.bundle Hexlify
cd Hexlify
```

Create an empty GitHub repository named `Hexlify` (do not initialize it with a README, license, or `.gitignore`). Then connect and push:

```bash
git remote set-url origin https://github.com/USERNAME/Hexlify.git
git push -u origin main
git push origin --tags
```

Replace `USERNAME` with the GitHub account or organization that owns the repository.

## Verify tags before publishing

```bash
git tag --list --sort=version:refname
git status
```

Expected tags:

```text
v0.1.0
v0.2.0
v0.3.0
v0.4.0
v0.5.0
v0.6.0
v1.0.0
```

## Create GitHub Releases

After pushing the tags, open the repository's **Releases** page and create a release for each tag, in version order. Use the matching source archive as its release asset where available:

- `hexlify-v0.1.0.zip` and `hexlify-v0.1.0.tar.gz`
- `hexlify-v0.2.0.zip` and `hexlify-v0.2.0.tar.gz`
- `hexlify-v0.3.0.zip`, `hexlify-v0.3.0.tar.gz`, and its wheel
- `hexlify-v0.4.0.zip`, `hexlify-v0.4.0.tar.gz`, and its wheel
- `hexlify-v0.5.0.zip`, `hexlify-v0.5.0.tar.gz`, and its wheel
- `hexlify-v0.6.0.zip`, `hexlify-v0.6.0.tar.gz`, its wheel, and source distribution
- `hexlify-v1.0.0.zip`, `hexlify-v1.0.0.tar.gz`, its wheel, and source distribution

Only attach assets that have been retained and verified. Do not upload an artifact under a version if its embedded `pyproject.toml` version does not match that tag.

## Maintainer identity

The reconstructed commits use a neutral maintainer identity. Configure your own Git identity for future commits:

```bash
git config user.name "YOUR NAME"
git config user.email "YOUR VERIFIED GITHUB EMAIL"
```
