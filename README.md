# Steall

**Steal it. Or let Steall do it.** – design brand + small e-shop (Cyprus). Greek (primary) + English, mobile-first.

Static site, zero dependencies (Node ≥ 18). Deploys on Netlify/Vercel free tier.

```
npm run build     # generates dist/
npm run dev       # build + preview on http://localhost:8080 (rerun to rebuild)
```
Netlify: build command `node build.mjs`, publish dir `dist` (see `netlify.toml`).

## Where to edit things
| What | File |
|---|---|
| Brand colours, fonts, logo, contact, Christmas deadline, service-fee tiers, delivery methods | `steall.config.json` (placeholders until decided) |
| Categories | `data/categories.json` |
| Products (both options per product, prices, specs, copy center) | `data/products.json` |
| All EL / EN copy, Terms, Privacy | `content/el.json`, `content/en.json` |
| Product images / CSS / JS | `src/assets/` (images in `src/assets/products/`) |
| Downloadable DIY files | `files/` (create it; reference name in product `steal.file`) |

`null` prices/fees show as "TBD" on the site. The build fails if EL/EN keys differ or a product is malformed.

## Order flow (no cart/payments yet)
Order form → Netlify Forms (email notification, set up in Netlify UI) or the WhatsApp button → manual payment link.

## Open decisions
DIY file price, service-fee tiers, partner copy centers, payment method, VAT/invoicing, brand visuals, "no returns" legal wording, Terms/Privacy texts (marked DRAFT), real contact email/WhatsApp/domain.
