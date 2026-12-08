<p align="center">
  <a href="./README.md"><strong>🇺🇸 English</strong></a> &nbsp;|&nbsp;
  <a href="./README.pt-BR.md"><strong>🇧🇷 Português (Brasil)</strong></a>
</p>

![Ecos da Amazônia — Vila Igarapé Banner](./promo/banner-principal.jpg)

# 🌿 Ecos da Amazônia (Echoes of the Amazon)

> **A Brazilian Amazon-inspired expansion mod for Stardew Valley 1.6+, engineered with a 100% *Zero-Conflict* architecture and native bilingual support (English & Brazilian Portuguese).**

[![Stardew Valley](https://img.shields.io/badge/Stardew%20Valley-1.6%2B-4caf50?style=flat-square)](https://www.stardewvalley.net/)
[![SMAPI](https://img.shields.io/badge/SMAPI-4.0.0%2B-2196f3?style=flat-square)](https://smapi.io/)
[![Languages](https://img.shields.io/badge/Languages-EN%20%7C%20PT--BR-ff9800?style=flat-square)](#)
[![Compatibility](https://img.shields.io/badge/Compatibility-Zero%20Conflict%20(SVE%20%2F%20RSV)-8bc34a?style=flat-square)](#compatibility)

---

## ✨ Highlights

- **Bilingual Out of the Box (`EN` + `PT-BR`)**: Automatically displays in **Brazilian Portuguese** when Stardew Valley is set to Portuguese, and in **English** for all other languages.
- **5 Original Amazonian / Yanomami Villagers (3 Marriageable + 2 Non-Marriageable)** with authentic Stardew-style portraits (6 expressions), portrait-accurate overworld sprites, schedules, gift tastes, friendship & marriage dialogues, and crossover events.
- **11 Vanilla NPC Reactions**: `Willy`, `Demetrius`, `Gus`, `Leah`, `Emily`, `Linus`, `Evelyn`, `Caroline`, `Wizard`, `Robin`, and `Abigail` react to the new villagers, Amazonian dishes, and museum milestones via non-destructive additive `ConversationTopics`.
- **8 Custom Maps** with a 100% self-contained tileset: **Vila Igarapé**, **Casa da Memória** (Mini Museum), **Samaúma Forest**, and **5 riverside stilt homes**.
- **Samaúma Forest — 5 Amazonian Monsters & Loot Drops**: Daily SMAPI-managed monster spawning dropping items for **quests**, **selling**, and **museum donations**, plus rare ancient relics.
- **Casa da Memória (Mini Museum) & Golden Guaraná Achievement**: Interactive 12-item donation menu, live visual display pedestals, persistent **"Guardian of the Amazon"** achievement, and the **Golden Guaraná** (**+34 permanent Max Energy** + *Samaúma's Blessing* buff).
- **Fishing, Tropical Crops, Cooking & Local Shop**: 4 Amazonian fish, 4 crops with seeds at **Tainá's Stall**, 4 recipes, 5 delivery quests, and 1 repeatable Special Order.

---

## 👥 Meet the Villagers

![Meet the 5 Villagers of Vila Igarapé](./promo/banner-npcs.jpg)

| Villager | Role | Romanceable | Vanilla Connections |
| :--- | :--- | :---: | :--- |
| **Iara** | Botanist & Curator of Casa da Memória | ❤️ Yes | Demetrius, Maru, Gunther, Penny |
| **Cauã** | Samaúma Forest Trail Guide | ❤️ Yes | Marlon, Linus, Abigail, Sebastian |
| **Tainá** | Marajoara Ceramicist & Village Chef | ❤️ Yes | Leah, Emily, Robin, Gus |
| **Mestre Benedito** | Veteran River Boatman | No | Willy, George, Lewis |
| **Dona Jurema** | Wise Community Herbalist | No | Evelyn, Caroline, Wizard |

---

## 🌳 Samaúma Forest, Monsters & Loot

![Samaúma Forest and 5 Amazonian Monsters](./promo/banner-floresta-monstros.jpg)

![Amazonian Drops, Relics, Fruits, Cuisine & Fish](./promo/banner-itens-culinaria.jpg)

- **5 Monsters & Primary Drops**: *Forest Hercules Beetle* (Emerald Chitin), *Mist Tarantula* (Forest Silk), *Boitatá Fire Spirit* (Spirit Ember), *Shadow Igapó Piranha* (Iridescent Scale), *Enchanted Dart Frog* (Golden Dewdrop).
- **3 Rare Relics**: *Marajoara Urn*, *Jade Muiraquitã*, *Tapajonic Mask*.
- **4 River Fish**: *Tambaqui*, *Tucunaré*, *Pirarucu*, *Mystic Manatee*.
- **4 Crops & 4 Recipes**: *Açaí*, *Cupuaçu*, *Wild Guaraná*, *Cassava* → *Açaí Bowl*, *Steaming Tacacá*, *Cupuaçu Juice*, *Fish in Tucupi*.

---

## 🏛️ Casa da Memória (Mini Museum) & Golden Guaraná

![Casa da Memória — Amazonian Mini Museum & Golden Guaraná](./promo/banner-mini-museu.jpg)

Donate all **12 Amazonian treasures** (5 monster drops, 3 relics, Pirarucu, Mystic Manatee, Açaí, Cupuaçu) to unlock the **"Guardian of the Amazon"** achievement and receive the **Golden Guaraná** (**+34 permanent Max Energy** + *Samaúma's Blessing* buff).

---

## 📦 Installation

### Requirements
- **Stardew Valley** `1.6+`
- **SMAPI** `4.0.0+`
- **Content Patcher** `2.0.0+`
- *(Optional)* **Generic Mod Config Menu (GMCM)**

### Steps
1. Download `EcosDaAmazonia-v1.0.0.zip` from the [**Releases**](../../releases) page.
2. Extract **both folders** into your Stardew Valley `Mods/` directory:
   - `Mods/EcosDaAmazonia/`
   - `Mods/[CP] EcosDaAmazonia/`
3. Launch Stardew Valley via **SMAPI**. Check your mailbox for Mestre Benedito's letter containing the **Boatman's Whistle** — or press **`F7`** anytime (customizable in GMCM) to travel to **Vila Igarapé**!

---

## ✅ Compatibility

Engineered for **100% Zero Conflict** — verified automatically by [`tools/audit_zero_conflict.py`](./tools/audit_zero_conflict.py):
- **0 vanilla `EditMap`** patches — safe alongside **Stardew Valley Expanded**, **Ridgeside Village**, **East Scarp**, and custom farms.
- **0 vanilla `EditImage`** patches — safe alongside any **recolor, furniture, or decoration mod**.
- **100% prefixed IDs** (`Glenda.EcosDaAmazonia_`) and strictly additive `EditData` entries.
- Safe to install on **existing saves**.

---

## 🛠️ Building & Testing from Source

```bash
dotnet build EcosDaAmazonia.sln -c Release
dotnet test EcosDaAmazonia.sln -c Release
python tools/audit_zero_conflict.py
```

### SMAPI Console Commands
- `ecos_status` — Shows Mini Museum progress and active forest monsters
- `ecos_warp vila|museu|floresta` — Instant warp to any new region
- `ecos_give_whistle` — Grants the Boatman's Whistle
- `ecos_give_collection` — Grants all 12 Mini Museum items for testing
- `ecos_respawn_monsters` — Respawns Samaúma Forest monsters immediately

---

## 📄 Additional Docs
- [README em Português (PT-BR)](./README.pt-BR.md)
- [Nexus Mods Page (EN — Markdown)](./NEXUS-MODS-PAGE-EN.md) | [BBCode (EN)](./NEXUS-MODS-BBCODE-EN.txt)
- [Página Nexus Mods (PT-BR — Markdown)](./NEXUS-MODS-PAGE.md) | [BBCode (PT-BR)](./NEXUS-MODS-BBCODE.txt)
