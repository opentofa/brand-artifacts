<picture>
  <source srcset="full/transparent/SVG/on-dark.svg" media="(prefers-color-scheme: dark)">
  <img src="full/transparent/SVG/on-light.svg" width="300" alt="OpenTofa">
</picture>

# OpenTofa brand artifacts

The logos, the icons and the backgrounds of OpenTofa.

| Directory | Content |
| --- | --- |
| `full/` | the symbol with the name |
| `symbol-only/` | the symbol |
| `favicon/` | the icons of a website |
| `misc/backgrounds/` | the grid, in landscape, in portrait, and as a tile to repeat |
| `misc/social/` | the image that a shared link shows |

`full/` and `symbol-only/` have a `transparent/` and a `with-bg/` directory, each
one in SVG, PDF and PNG. A PNG whose name ends with `@2x` is twice as large.

| Name | Use |
| --- | --- |
| `on-dark` | on a dark background |
| `on-light` | on a light background |
| `on-dark-mono`, `on-light-mono` | the same, in one color |
| `on-teal` | the symbol on the color of the brand |

## Colors

| Color | Use |
| --- | --- |
| `#2dd4bf` | color of the brand |
| `#99f6e4`, `#0f766e` | the other rows of the symbol |
| `#0c192b` | dark background, and text on a light one |
| `#f9f9f9` | light background, and text on a dark one |

## Changing the files

Do not edit the images: `build.py` writes all of them. Change the shapes or the
colors there, then run it:

```bash
./build.py              # write the files here
./build.py /tmp/brand   # write them in another directory
```

It requires Python, `rsvg-convert` and ImageMagick 7. The texts are outlines, in
`src/`: no font is needed.

## License

[MIT](LICENSE). The outlines of the texts come from
[DM Sans](https://github.com/googlefonts/dm-fonts), a font under the SIL Open Font
License 1.1.
