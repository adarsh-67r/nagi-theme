# Nagi for Tailwind CSS

**v4:** copy `nagi.css` into your project and import it after Tailwind:

```css
@import "tailwindcss";
@import "./nagi.css";
```

**v3:** copy `nagi.preset.js` and add `presets: [require("./nagi.preset.js")]` to `tailwind.config.js`.

Then use the palette names as colors: `bg-umi text-yuki border-iwa`, `text-kori`, `bg-haori-kin`.
