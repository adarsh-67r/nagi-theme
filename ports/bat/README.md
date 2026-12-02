# Nagi for bat

```sh
mkdir -p "$(bat --config-dir)/themes"
cp Nagi.tmTheme "$(bat --config-dir)/themes/"
bat cache --build
```

Then add `--theme="Nagi"` to `$(bat --config-dir)/config`, or `set -gx BAT_THEME Nagi` in fish. [delta](../delta/README.md) uses it too.

**Nagi Asa** (朝, the light variant): `Nagi-Asa.tmTheme`, then `--theme="Nagi-Asa"`.
