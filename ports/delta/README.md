# Nagi for delta

Install the [bat theme](../bat/README.md) first; delta reads its syntax colors from it. Then add to `~/.gitconfig`:

```ini
[include]
    path = /path/to/nagi-theme/ports/delta/nagi.gitconfig
[delta]
    features = nagi
```

**Nagi Asa** (朝, the light variant): `nagi-asa.gitconfig` with `features = nagi-asa`; it needs the `Nagi-Asa` bat theme.
