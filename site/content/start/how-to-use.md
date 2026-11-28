# How this site works

A local, offline, zero-dependency site. Pages are Markdown; code on the pages is **real files** that are run and checked.

## Run it

```powershell
python serve.py
```

Opens <http://127.0.0.1:8000/>. Edit any `.md` file and refresh; there is no build step.

## Run the examples

```powershell
python examples/run_all.py
```

Every example ends with `assert` statements. If a page shows code, that code passed.

## Add a topic (3 steps)

1. Create `site/content/<section>/<topic>.md`.
2. Add one line to the `topics` list in `site/content/manifest.json`.
3. (Optional) Put runnable code in `examples/<topic>/main.py` and embed it with a line `@include examples/<topic>/main.py`.

## Add a section

Add an object to `sections` in the manifest. That is the whole change. This is why Python internals live **inside** this site instead of a second one.

## Reading the code examples

The architecture examples use the same story, **placing an order**, so you can compare structures instead of learning a new domain each time. Python 3.11+ and the standard library only.
