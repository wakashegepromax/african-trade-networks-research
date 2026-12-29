# Data Directory

## `starter_hubs.csv`

A starter matrix of **6 major pre-colonial African trade hubs** across three interconnected networks:
- **Trans-Saharan / Sahelian** (Timbuktu, Gao, Kano)
- **Swahili Coast / Indian Ocean** (Kilwa Kisiwani, Mombasa)
- **Southern African Plateau** (Great Zimbabwe)

Coordinates, peak centuries, and UNESCO statuses have been verified (`verification_status = coords_dates_verified`). Modern corridor links and specific primary excavation citations for rows marked `TBD` should be verified against peer-reviewed archaeological reports before any Tier 3–5 submission.

## Column Definitions

| Column | Description |
|---|---|
| `hub_name` | Common historical/archaeological name of the hub |
| `modern_country` | Contemporary country where the site is located |
| `network_region` | Broad trade network (`Trans-Saharan`, `Swahili Coast`, `Southern Africa`) |
| `latitude` | Approximate decimal latitude (WGS84) |
| `longitude` | Approximate decimal longitude (WGS84) |
| `peak_centuries` | Main period of commercial/architectural prominence |
| `unesco_status` | UNESCO World Heritage / Tentative status and inscription year |
| `key_commodities` | Major traded goods |
| `preliminary_outcome` | Working hypothesis (`persistence`, `partial_shift`, `reversal`) |
| `archaeological_evidence` | Material culture, architecture, or site features |
| `modern_corridor_note` | Modern port, rail, highway, or regional trade link to analyze |
| `primary_source_key` | BibTeX key from `references/references.bib` (or `TBD`) |
| `verification_status` | `unverified_starter` → `coords_dates_verified` → `fully_cited` |
