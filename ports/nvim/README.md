# Nagi for Neovim

Copy `colors/nagi.lua` to `~/.config/nvim/colors/`, then `:colorscheme nagi` (or `vim.cmd.colorscheme("nagi")` in `init.lua`).

With lazy.nvim, point it at this folder of a local clone:

```lua
{ dir = "~/nagi-theme/ports/nvim", lazy = false, priority = 1000,
  config = function() vim.cmd.colorscheme("nagi") end }
```

**Nagi Asa** (朝, the light variant): `colors/nagi-asa.lua`, then `:colorscheme nagi-asa`.
