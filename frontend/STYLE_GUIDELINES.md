# Style Guidelines

This file has been replaced by [`DESIGN.md`](../DESIGN.md) at the repo root, which is now the one place for Word Wiz AI's visual rules. That covers colors, type, layout, depth, shapes, components, the teacher's pen, and the do's and don'ts.

The old guidance here (gradient buttons and headline text, pastel card tints chosen by id, hover scaling, and token values that had drifted from `src/index.css`) is retired. If you find it in older pages, move them onto `DESIGN.md` rather than copying it.

- **Tokens** are CSS variables in `src/index.css`. `DESIGN.md` says what each one means and where it goes.
- **Product context** (who the app serves and what it promises) is in [`PRODUCT.md`](../PRODUCT.md).
- **The machine-readable sidecar** at `.impeccable/design.json` is generated from `DESIGN.md`. Edit `DESIGN.md`, not the JSON.
