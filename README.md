# Marea · Shopify theme

A skincare storefront where one switch takes the whole page from morning to night, with product imagery modelled and rendered in Blender.

> Concept project: the brand, products and prices are fictional.

![Preview](docs/preview.jpg)

## What is in it

- **Day / night hero:** two renders of the same set, cross-faded while the page changes colour
- **Routine finder:** three questions that build a routine and add it to the bag in one click
- **Bag drawer** on the Shopify Ajax cart API, with quantities and a free-shipping bar
- Sections with editable settings and blocks (Online Store 2.0)
- Bundled renders are used until a product has its own photo (`snippets/pack.liquid`)

## Stack

Liquid · CSS · JavaScript · Blender (`tools/render.py`, labels from `tools/labels.js`)

## Run it

```bash
shopify theme dev
```

Screens and video were recorded from a local render with mock store data and a mocked cart. The theme has been checked with Shopify Theme Check, not yet run on a live store.
