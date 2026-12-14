# Invar Comma

A pure-Pion implementation of the Comma Design System for Invar.

| Package | Contents |
| --- | --- |
| `packages/comma_tokens` | Colors, spacing, type, and theme values |
| `packages/comma_icons` | Icon and brand artwork |
| `packages/comma_ui` | Components, desktop chrome, and Markdown views |

Add the package to your application's `pion.toml`. For a sibling checkout:

```toml
[dependencies]
comma_ui = { path = "../invar-comma/packages/comma_ui" }
```

Render Markdown inside an existing Invar view:

```pion
import "comma_ui"
import "view"

pub fn article(parent : view::View) -> view::View {
  comma_ui::markdown_block_node(parent, "# Hello", loc=comma_ui::Locale::En)
}
```

Run `scripts/gates.sh` from the checkout with the pinned Pion toolchain on your path, or set `PIONC` to its compiler executable. The gates check formatting, types, tests, repository hygiene, and CI policy.

Distributed under the [MIT License](LICENSE).
