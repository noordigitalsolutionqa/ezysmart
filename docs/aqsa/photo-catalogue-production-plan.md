# AQSA premium modest-fashion photography programme

Status: PLANNED — **no product photographs generated or deployed**. The connected fal account returned a 403 `balance_exhausted` on the first photo-generation attempt (2026-11-28). Do not imply any photos exist until verified.

## Brief
Reference https://www.nabia.in/ for modest-fashion category merchandising, framing and consistent studio presentation, **not** for copying its copyrighted images, outfits, names, logos or brand identity.

Produce **15 × 10 = 150 independently designed conceptual SKUs**, with **four separately generated image files each**, for **600 files total**.

Categories (10 each): classic abayas; luxury embroidered abayas; open-front abayas; everyday abayas; occasion & partywear abayas; kaftans; modest dresses; co-ord sets; premium hijabs; chiffon hijabs; jersey hijabs; khimars; prayer dresses; niqabs; modest-fashion accessories.

Palette: Black, Mocha, Chocolate Brown, Ivory, Taupe, Olive, Sage Green, Dusty Rose, Burgundy, Navy, Sand, Cream.

### First sample gate (5 SKUs, 20 files)
- `AQSA-CAB-001` — Noor Sculpted A-Line Classic Abaya — black Korean nida / matte crepe.
- `AQSA-LEA-001` — Sahar Pearl-Trace Luxury Embroidered Abaya — burgundy premium nida / silk-touch crepe.
- `AQSA-OFA-001` — Mocha Layered Wrap Open-Front Abaya — mocha fluid crepe / linen blend.
- `AQSA-COD-001` — Sage Easy Shirt Set Co-ord Set — sage linen / rayon.
- `AQSA-CHJ-001` — Cloud Chiffon Hijab — dusty rose georgette chiffon.

For each SKU create ONE separate front full-length image with an adult model and then use its approved output as the visual conditioning image for a three-quarter image, full-length back, and fabric/detail macro. Use a reference-edit model rather than independent text-only prompts for follow-up views, so model/garment continuity has an anchor.

### Image specification
- True photorealism, authentic skin/fabric/seams, no logos/watermarks, exactly one image per output (no collage).
- 3:4 portrait, WebP, **at least 1536 × 2048 pixels** verified from the actual file, not only an input setting.
- Warm ivory/beige seamless studio, fixed controlled lighting and coherent lens.
- Maintain SKU-specific color, neckline, hem, sleeves, closures, embroidery placement and model appearance across all 4 views.
- Niqab identity continuity should preserve visible eyes and coverage. For hijabs/accessories, show context on adult models, then macro detail on the featured item.
- Filenames: `catalogue/{category-slug}/{SKU}/{SKU}_{front|three_quarter|back|detail}.webp`.

### fal model route
The fal model recommender selected `google/nano-banana-2.1` for initial 2K 3:4 WebP text-to-image anchors. Re-check live schema for `google/nano-banana-2.1/edit` **after** a source image exists; do not assume a reference-URL field without checking. Inspect one anchor before spending on dependent views. Batch independent anchors in at most eight jobs per MCP submit call; preserve request IDs and poll the originals without duplicate submissions.

### Quality controls and publishing
1. Generate first 5 anchors, inspect and pick a high-quality identity/garment reference for each.
2. Generate three separate conditioned shots per SKU, inspect all 20 images for construction, identity, material and realism.
3. User visually approves the five 4-shot sets BEFORE submitting the 145 remaining SKUs.
4. Generate remaining 580 images in category waves; audit each for image dimensions, WebP format, duplicates, visual identity, color, garment geometry and embroidery details.
5. Prepare original-image/master mappings and optimized derivatives. Store commercial media on persistent object storage with CDN, not Render's ephemeral disk.
6. Deploy only **approved** product photo files to the isolated AQSA branch/service. Do not alter existing EZY Smart Shop main branch.
7. The 150 designs are imaginative **concepts**, not manufactured products or verified stock. Do not publish them as purchasable real items until real product availability, accurate sizes/materials, pricing, tax and fulfillment are confirmed. Keep demo checkout disabled.

The downloadable master CSV contains **150 rows / 4 path columns**, and the image-jobs CSV contains **600 SKU-view/prompt rows**. Current generation status for all images: `blocked_fal_credits`; no images are generated.

### Blocking issue
Connected fal account reports `403 balance_exhausted`. Account owner must add credits in the fal billing dashboard and confirm. Do not retry paid generation or switch accounts automatically. Once resolved, resume with the same approved brief and this five-product pilot.
