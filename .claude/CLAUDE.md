# factory-factory

The Factory Factory catalog site (factoryfactory.dev): a static, buildless site served from this repo's root.
Repo rules live in `AGENTS.md`.

## Stack profile

- domain: factoryfactory.dev
- slug: factory-factory
- framework: static
- coolify_project: factory-factory
- coolify_app: factory-factory-site

## Services in use

- auth: none
- db: none
- monitoring: none
- analytics: iona  # iona-analytics collector at https://collect.factoryfactory.dev, site_id factoryfactory (wired 2026-12-14)
- email: none

## Deploy

Coolify app `factory-factory-site` on coolio-app-2, connected through the Coolify GitHub App: a push to `main`
deploys it. DNS for factoryfactory.dev is at DigitalOcean (apex and www A records to coolio-app-2).
