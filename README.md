# Adobe Stock Contributor - local app

![Adobe Stock Contributor app window showing the provider and model selector, 
compliance limits, and a generation log of completed images](docs/app-screenshot.png)

*The app after a 20-image batch: provider and model selection, Adobe compliance limits, and the live generation log.*

A local Windows app for generating generic, trademark-free images with Venice,
Mordiem or Agent Zero and exporting an Adobe Stock upload CSV. Nothing is generated until you press the
Generate button and confirm twice.

## Start the app

Double-click **Start Adobe Stock Contributor.bat** in this folder.

The app uses the Python 3.11 installation that already has Pillow, PyYAML and
Tkinter. No extra packages are required.

## Workflow

1. **Dry run (no credits)** - shows every image that would be created, with
title, category, keyword count and prompt. Writes a plan file and calls no
image endpoint.
2. **Generate images** - asks for confirmation twice, then calls the selected provider (Venice, Mordiem or Agent Zero). If the provider runs out of credit mid-batch, generation **stops immediately**: the images already finished are kept, the remaining images are not attempted, and a message reports how many of each were affected. Add funds, select the same batch and press Generate again - files that already exist are skipped, so nothing is paid for twice. Rate limits still retry normally; only a funding failure stops the batch.
3. **Build CSV from generated images** - writes the Adobe upload CSV and
   refreshes any stored title that no longer describes the actual image.
4. **Verify all JPEGs against Adobe limits** - re-checks resolution, format
   and file size.
5. **Check CSV before upload** - validates the header, column count, keyword
   counts, category range, UTF-8 (no byte order mark) and confirms every
   filename matches a file in `upload_assets`. Adobe matches each row to a
   file by exact filename, so this catches the usual cause of a silent
   failure.
6. Upload the JPEGs from `upload_assets` and the CSV **in the same batch** at
contributor.stock.adobe.com.

## Where files are saved

Base folder: `%USERPROFILE%\Downloads\Adobe Stock Contributor` (change it on the **Results and CSV** tab).

**Each generation run gets its own batch folder**, so one batch's images and CSV always travel together:

```
Adobe Stock Contributor\
  batches\
    2026-09-18_122241_nano-banana-pro\
      upload_assets\   JPEG files ready to upload (sRGB, 4-100 MP, <=45 MB)
      raw\             original model output, kept for reference
      manifest.json    record of every generated asset
      adobe_stock_upload.csv
      dry_run_plan.json
```

The dry-run plan is written into the batch that is currently selected.

Pick the batch in the **Batch folder** dropdown on the **Results and CSV** tab, or click **New batch** so the next Generate run starts a fresh folder. Choosing an existing batch and generating again **resumes** it: files that already exist are skipped, so finishing a partly finished batch costs nothing extra. Images that sit directly in the base folder (from before batch folders existed) are listed as `(main folder)`.

## Choosing a provider

Use the **Provider** dropdown at the top of the window to switch between Venice,
Mordiem and Agent Zero at any time. The choice is remembered in `settings.json` next to the
app.

| Provider | Base URL | Notes |
|---|---|---|
| **Venice** | `api.venice.ai/api/v1` | Publishes full per-model constraints, so eligibility reads live data. |
| **Mordiem** | `api.mordiem.com/api/v1` | A Venice pass-through with identical request and response schemas. Its `/models` lists no constraints, so a bundled catalog (`engine/model_catalog.json`, 41 image models) supplies them. |
| **Agent Zero** | `llm.agent-zero.ai/v1` | The Agent Zero image gateway. Publishes per-model constraints live at `/models?type=image`, so eligibility is read from the gateway, not a bundled catalog. |

All three providers are judged by the same Adobe policy: only models that reach
4 MP natively are offered, so switching provider changes where an image is
generated and how it is billed - never the compliance rules. Venice and Mordiem
both yield the same **9 eligible models**; Agent Zero is evaluated against its
live gateway catalog, so its list can differ as the gateway adds or retires models.

Each provider needs its own key:

| Provider | Environment variable | Key looks like |
|---|---|---|
| Venice | `API_KEY_VENICE` | `VENICE...` |
| Mordiem | `API_KEY_MORDIEM` | `mr_sk_...` |
| Agent Zero | `A0_API_KEY`, `API_KEY_A0_VENICE`, `API_KEY_A0` | `sk-a0-...` |

On Mordiem, requests always send `Accept-Encoding: identity`, because Mordiem can
otherwise return a raw zstd body that cannot be JSON-decoded.

### Using Agent Zero as the provider

Agent Zero is the simplest of the three to set up: there is no separate image
account to open and no per-provider signup. Generate a key in Agent Zero and
select **Agent Zero** in the Provider dropdown.

1. Put the key in one of `A0_API_KEY`, `API_KEY_A0_VENICE` or `API_KEY_A0`, or
   paste it into the key field in the app. The field is optional when one of
   those variables is already set, same as the other providers.
2. Pick a model. The app loads the eligible list on start; press **Refresh models**
   after entering the key to re-read the gateway's `/models?type=image` catalog,
   so the list reflects what the gateway currently serves rather than a snapshot.
3. Generate normally. Billing goes to the Agent Zero key instead of a Venice or
   Mordiem balance.

**Why Agent Zero requests JPEG, not PNG.** The gateway refuses to stream a 4K
PNG body and answers `502 Upstream response body too large`; 4K JPEG and WEBP
are served normally. Because `config.yaml` sets `image_format: jpeg` for this
provider, the raw file written to `out/png/` is a `.jpeg` for Agent Zero and a
`.png` for Venice and Mordiem. That raw file is only a reference - the pipeline
re-encodes everything to Adobe-compliant JPEG either way, so the upload output
is unchanged.

The Adobe resolution policy is not affected: Agent Zero is held to the same
4 MP native floor, and a model that cannot reach it is reported as ineligible
rather than silently upscaled.

## Models

The model list only contains models that can reach Adobe Stock's 4 MP minimum
natively, so the app never relies on heavy AI upscaling. Refresh the list to
read it live from the provider; if the provider is unreachable the known
shortlist is used.

A model that declares no image sizing at all (language, speech or video models,
which Mordiem also lists) is reported as ineligible rather than offered as a
generator, so a wrong pick fails immediately instead of mid-batch.

## Concepts

19 demand-picked concepts ship with the app. Select one to edit its title,
keywords, category, aspect ratio or prompts. Changes are saved to
`concept_overrides.json` and can be reset to the research default at any time.

### Unique images and titles across batches

Every concept carries **nine variations**, built from one scene, three subjects
and three treatments. A run picks the variations your portfolio has not used
yet, so re-running a concept in a later batch produces a genuinely different
image with a new filename and a new title instead of a near-duplicate of the
previous batch.

Uniqueness is judged across **all batches** in the base folder, because Adobe
compares an image with the rest of your own portfolio. The **Dry run** shows the
variation number of each image and reports how many titles are unique.

Once a concept's nine variations are used up the app reuses the earliest ones
and says so in the plan and in the metadata warnings. That is the point where
more of the same concept starts to look like spam to Adobe, so switch concept.

## Growing variations with AI

The built-in nine variations per concept are a starting point, not a limit. On
the **Concepts** tab press **Grow variations with AI** and the app asks your
provider's text model for new subjects and new treatments for every selected
concept.

Each subject can be paired with each treatment, so the counts multiply: ten new
subjects and ten new treatments add up to a hundred more variations for that
concept. Growth is additive and saved to `variation_pool.json`, so the pool gets
bigger every time you press the button and nothing is ever regenerated.

**Variation numbers are permanent.** Every combination gets its number once and
keeps it forever, because a generated image records that number in its filename
and manifest. New combinations always continue after the highest existing
number, so images you already made are never re-described.

What it costs: text tokens on the same provider key, which are far cheaper than
images. **No image is generated and no image credit is used** by growing.

Every suggestion is checked against Adobe's rules before it is kept - no brands,
real people, artists, characters or "in the style of" phrasing - and suggestions
that are too long, repeated or blocked are reported in the log instead of being
silently stored.

The `max_variations_per_concept` setting in `config.yaml` (default 400) is a
safety ceiling per concept.

**Do not delete `variation_pool.json` once you have generated images from grown
variations.** The file is what maps a variation number back to its exact subject
and treatment. Deleting it would leave those images unable to resolve their own
specific titles. The built-in variations 1 to 9 are safe either way, because
they are defined in the code.

Suggested flow for a large catalogue: grow the pool first, check the **Dry run**
to see the new variation numbers and titles, then generate.

Edits are validated before saving: Adobe category 1-21, at least 5 keywords,
and no blocked brand, person, artist or 'in the style of' phrasing.

## The two mandatory uploader checkboxes

A CSV cannot carry these. In the Adobe uploader you must tick:

- **Created using generative AI tools**
- **People and Property are fictional** (when the image shows people or property)

## Your API key

The key stays in memory for the current session and is never written to disk.
If the selected provider's key is already set in your environment, the field can
stay empty.

## Checking a change

After editing the app, run the offline self-test. It generates no images and
spends no credits:

```
python verify_app.py
```

Set `OFFLINE=1` to skip the read-only live provider check.
