#!/usr/bin/env python3
"""
Upgrades [CP] EcosDaAmazonia to full native bilingual support (EN default + PT-BR automatic)
using Content Patcher i18n tokens and DynamicTokens (LangFolder = en | pt).
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CP = ROOT / "[CP] EcosDaAmazonia"
I18N_DIR = CP / "i18n"
DATA = CP / "data"
I18N_DIR.mkdir(parents=True, exist_ok=True)

# 1. Move existing PT-BR dialogue/event folders to dialogues_pt / events_pt
for old_name, new_name in [("dialogues", "dialogues_pt"), ("events", "events_pt")]:
    old_p = DATA / old_name
    new_p = DATA / new_name
    if old_p.is_dir():
        if new_p.exists():
            shutil.rmtree(new_p)
        old_p.rename(new_p)

# 2. Write English NPC Dialogues & Marriage Dialogues (data/dialogues_en/)
DLG_EN = DATA / "dialogues_en"
DLG_EN.mkdir(parents=True, exist_ok=True)

dialogues_en = {
    "Iara.json": {
        "Introduction": "Hi there! What a joy to welcome someone from Pelican Town! I'm Iara, botanist and curator of Casa da Memória.$h#$b#Demetrius and I exchange letters about the flora of Samaúma Forest. If you find rare treasures there, bring them to our Mini Museum — legend says completing all 12 exhibits awakens the Golden Guaraná!",
        "Mon": "I spent the morning comparing açaí samples with the notes Demetrius sent me. The biodiversity here is extraordinary!$h",
        "Tue": "Gunther gave me wonderful cataloging tips for Casa da Memória. It may be cozy, yet every piece holds centuries of history.",
        "Wed": "Have you explored Samaúma Forest to the north? Watch out for the monsters, though the drops they leave are priceless for research and trade.",
        "Thu": "Penny mentioned she'd love to bring Vincent and Jas to visit our displays someday. I'd love showing them the Jade Muiraquitã!",
        "Fri": "Today I'm inspecting the museum pedestals. Have you checked how many of the 12 Amazonian items are left in the collection?",
        "Sat": "Dona Jurema taught me that the forest-earth is alive — before cataloging any leaf, we paint our faces with urucum and listen to the wind.$h",
        "Sun": "A peaceful day in Vila Igarapé... nothing beats a chilled Açaí Bowl while watching the river flow.$h",
        "Mon4": "You know, @, ever since you started visiting Vila Igarapé, even Maru asked if she can come study the glow of Spirit Embers!$h",
        "Fri8": "Whenever I'm with you inside Casa da Memória, I feel like we're preserving something that will shine for generations, @.$l",
        "Glenda.EcosDaAmazonia_TopicMuseuCompleto": "You did it!! All 12 exhibits of Casa da Memória are complete and the Golden Guaraná finally awakened! I always knew you were special, @!$h"
    },
    "Caua.json": {
        "Introduction": "Hey there! Rode Uncle Benedito's canoe over? I'm Cauã, trail guide for Samaúma Forest.$h#$b#If you head north into the woods, bring a good sword. The monsters there drop valuable materials for quests, selling, and Iara's Mini Museum!",
        "Mon": "Marlon at the Adventurer's Guild was stunned when I showed him an Emerald Chitin. He said Samaúma Forest holds creatures unlike anywhere else.",
        "Tue": "I talk a lot with Linus whenever I visit the valley. He understands the forest's rhythm better than most townsfolk.",
        "Wed": "Trail tip: the Boitatá Fire Spirit and Enchanted Dart Frog are quick, but their Spirit Embers and Golden Dewdrops are worth a fortune!",
        "Thu": "Abigail told me she wants to test her sword in Samaúma Forest someday. I promised to guide her so nobody gets lost in the igapó.$h",
        "Fri": "Sebastian loved hearing about the glowing forest frogs... I think he prefers nocturnal creatures over blazing sun.",
        "Sat": "Perfect morning to refresh my urucum and jenipapo paint, sharpen my blade, and make sure the forest-earth trails are clear.",
        "Sun": "Even a trail guide needs a break. Tainá's Fish in Tucupi cures any exhaustion!$h",
        "Wed4": "You really hold your own in combat, @. I feel a lot calmer knowing you're out there in the woods with me.$h",
        "Sat8": "I've walked every trail in this rainforest, yet my favorite path now is any one with you by my side, @.$l",
        "Glenda.EcosDaAmazonia_TopicMuseuCompleto": "Guardian of the Amazon! You braved the forest, completed the Mini Museum, and earned the Golden Guaraná. Huge respect, @!$h"
    },
    "Taina.json": {
        "Introduction": "Welcome to Vila Igarapé! I'm Tainá — Marajoara ceramicist and chef of the village market stall right on the plaza.$h#$b#Bring me monster drops or forest fruits anytime and I'll pay a fair price. And stop by to try my steaming Tacacá!",
        "Mon": "Leah came to admire the geometric patterns on my Marajoara vessels! We talked for hours about clay and woodwork.",
        "Tue": "Emily was fascinated by Forest Silk! She's already imagining shimmering dresses woven from those silver threads.",
        "Wed": "Gus tried my Tacacá at the Saloon and nearly jumped at the jambu tingle — then asked for a second bowl!$h",
        "Thu": "Robin praised the joinery of our stilt houses! She wants to study how our timber handles the river humidity so well.",
        "Fri": "Fresh Açaí, Cupuaçu, Guaraná, and Cassava seeds are stocked at my stall! They'll thrive right on your farm.",
        "Sat": "Every clay vessel and every jenipapo pattern I paint carries the ancestral stories of the peoples of the Amazon.",
        "Sun": "The sweet aroma of cupuaçu filled the entire plaza today. Care for a chilled juice?$h",
        "Tue4": "I love when you stop by my stall, @. My smile always gets a little brighter on days you visit.$h",
        "Fri8": "I hand-painted a special cuia bowl just thinking of you, @... I think my heart has chosen its favorite place.$l",
        "Glenda.EcosDaAmazonia_TopicMuseuCompleto": "What an unforgettable day! Seeing the Marajoara Urn and Tapajonic Mask shining in Casa da Memória beside the Golden Guaraná moved me to tears!$h"
    },
    "Benedito.json": {
        "Introduction": "Ahoy, young friend! I'm Mestre Benedito, boatman of these waters for forty years!$h#$b#Old Willy and I have swapped plenty of fishing tales. Whenever you want to return to Pelican Town or your Farm, just click my canoe at the pier or blow the Boatman's Whistle!",
        "Mon": "Willy swears ocean fish fight harder, but I'd love to see him reel in a giant Pirarucu out of our igarapé!$h",
        "Tue": "Mayor Lewis was glad to hear our village and Pelican Town are sharing culture and trade.",
        "Wed": "Legend says the Mystic Manatee glides through the deep waters of Samaúma Forest. It only reveals itself to those who respect the river.",
        "Thu": "Had a fine chat with George the other day — two stubborn old-timers trading memories, haha!",
        "Fri": "If the river looks calm today, cast a line right off the pier: Tambaqui and Tucunaré are always biting.",
        "Sat": "My canoe stays caulked and ready for the crossing, rain or shine.",
        "Sun": "The gentle lap of river water beneath the stilt houses is the finest music in the world.$h",
        "Glenda.EcosDaAmazonia_TopicMuseuCompleto": "Hahaha! You earned the Golden Guaraná! I told Willy this farmer was pure gold!$h"
    },
    "Jurema.json": {
        "Introduction": "May the blessing of the rainforest walk with you, @. I'm Dona Jurema, herbalist of Vila Igarapé.$h#$b#Samaúma Forest is alive and generous to those who tread with respect. Whenever you seek ancient recipes or wisdom of the herbs, come sit and talk with me.",
        "Mon": "Evelyn sent me flower cuttings from Pelican Town and I sent her guaraná leaves in return. What a dear soul!$h",
        "Tue": "Caroline fell in love with our forest leaf infusion. She says it fits her sunroom perfectly.",
        "Wed": "Old Rasmodius up in his tower knows the forest spirits well. He understands that the Boitatá protects the balance of the woods.",
        "Thu": "Golden Dewdrops and Spirit Embers hold ancient energy. Never underestimate the wisdom hidden in small wonders.",
        "Fri": "Have you tried Fish in Tucupi yet? Once our friendship grows a bit deeper, I'll share my secret recipe with you.$h",
        "Sat": "In the ancient wisdom of our people, those who protect the forest-earth hold up the very sky. Always harvest leaving the woods to renew.",
        "Sun": "May your Sunday be as serene as the breeze across the igarapé, dear.$h",
        "Glenda.EcosDaAmazonia_TopicMuseuCompleto": "The Samaúma sang when you completed Casa da Memória! May the Golden Guaraná bless you with vigor for many happy years, @.$h"
    },
    "MarriageIara.json": {
        "Rainy_Day_0": "The sound of rain on the farm reminds me of afternoons in Vila Igarapé. I brewed coffee and organized my field notes while waiting for you to wake up.$h",
        "Rainy_Night_0": "What a peaceful day. I love sharing our discoveries with you before sleep, my love.$l",
        "Indoor_Day_0": "Good morning, @!$h I've been exchanging letters with Demetrius about the Amazonian crops we're growing here on the farm!",
        "Indoor_Night_0": "How was your day? If you stopped by Casa da Memória, I bet everything is spotless.$h",
        "Outdoor_0": "Look how fertile the farm soil is! Açaí and guaraná feel right at home here.$h",
        "Good_0": "Marrying you was the most beautiful discovery of my life, @.$l",
        "Neutral_0": "I'll organize some botanical notes today. Have a wonderful day on the farm!",
        "funLeave_Glenda.EcosDaAmazonia_Iara": "I'm heading to Casa da Memória to check on the exhibits, I'll be back soon!$h",
        "funReturn_Glenda.EcosDaAmazonia_Iara": "I'm home! Dona Jurema and Tainá sent you a big hug.$h"
    },
    "MarriageCaua.json": {
        "Rainy_Day_0": "Good rain! On days like this Samaúma Forest fills with mist... though I much prefer staying warm right here with you.$l",
        "Rainy_Night_0": "I cleaned our swords and made a snack for when you get back. Get some good rest tonight, @.$h",
        "Indoor_Day_0": "Morning! Woke up early to check the farm fences — no forest monster is getting near our home.$h",
        "Indoor_Night_0": "Another day won side by side. I wouldn't trade this life for anything, @.$l",
        "Outdoor_0": "The crisp morning air on the farm feels amazing. If you head into Samaúma Forest today, stay sharp out there!",
        "Good_0": "You're my best adventure partner and my safe harbor, @.$l",
        "Neutral_0": "I'll patrol around the farm and lend a hand wherever needed today.",
        "funLeave_Glenda.EcosDaAmazonia_Caua": "Going to help Uncle Benedito at the Vila Igarapé pier, I'll be back before dark!",
        "funReturn_Glenda.EcosDaAmazonia_Caua": "I'm back! Marlon told me you're still the pride of the forest.$h"
    },
    "MarriageTaina.json": {
        "Rainy_Day_0": "Rainy weather calls for steaming Tacacá! I filled the house with that cozy rainforest aroma.$h",
        "Rainy_Night_0": "I've been painting a new Marajoara ceramic piece to decorate our living room. What do you think, love?$l",
        "Indoor_Day_0": "Good morning, @!$h Leah and Gus sent their regards — our Amazonian cooking is famous all across the valley!",
        "Indoor_Night_0": "So glad to have you home. Sit down and tell me all about your day.$l",
        "Outdoor_0": "The morning sun on the farm inspires so many new colors for my pottery!$h",
        "Good_0": "Every day by your side feels like a riverside festival, @.$l",
        "Neutral_0": "I'm mixing some clay glazes and tidying up around the house today.",
        "funLeave_Glenda.EcosDaAmazonia_Taina": "I'm going to check on my market stall in Vila Igarapé and I'll be right back!",
        "funReturn_Glenda.EcosDaAmazonia_Taina": "Home again! Emily adored the new colors I brought today.$h"
    }
}

for fname, content in dialogues_en.items():
    (DLG_EN / fname).write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 3. Write English Events (data/events_en/)
EVT_EN = DATA / "events_en"
EVT_EN.mkdir(parents=True, exist_ok=True)

(EVT_EN / "VilaIgarape.json").write_text(json.dumps({
    "Glenda.EcosDaAmazonia_EventBoasVindas/t 600 2200": "tropical_island_day/17 19/farmer 17 22 0 Glenda.EcosDaAmazonia_Benedito 17 20 2 Glenda.EcosDaAmazonia_Iara 16 18 2 Glenda.EcosDaAmazonia_Caua 18 18 2 Glenda.EcosDaAmazonia_Taina 15 19 1 Glenda.EcosDaAmazonia_Jurema 19 19 3 Willy 18 20 2/skippable/pause 500/move farmer 0 -1 0/speak Glenda.EcosDaAmazonia_Benedito \"Ahoy! Welcome to Vila Igarapé, @! Look who hitched a canoe ride with me today!\"/speak Willy \"Haha! Couldn't miss your first visit here, @. Mestre Benedito and I are old friends of sea and river alike!\"/speak Glenda.EcosDaAmazonia_Iara \"Nice to meet you, @! I'm Iara, curator of Casa da Memória right on the plaza. Bring all 12 Amazonian treasures to our Mini Museum and legend says the Golden Guaraná will awaken!\"/speak Glenda.EcosDaAmazonia_Caua \"And I'm Cauã. North of here lies Samaúma Forest — full of monsters, rare fruits, and incredible fish. Monster drops are great for quests, selling, and the museum!\"/speak Glenda.EcosDaAmazonia_Taina \"I'm Tainá! My stall on the plaza carries Amazonian seeds, ceramics, and warm regional dishes. Drop by anytime!\"/speak Glenda.EcosDaAmazonia_Jurema \"And I am Dona Jurema. May the Samaúma bless your journeys between Pelican Town and our igarapé.$h\"/pause 400/end",
    "Glenda.EcosDaAmazonia_EventTainaGus/f Glenda.EcosDaAmazonia_Taina 500/t 900 1900": "jaunty/14 12/farmer 14 14 0 Glenda.EcosDaAmazonia_Taina 13 11 2 Gus 15 11 3 Leah 12 12 1/skippable/pause 400/speak Glenda.EcosDaAmazonia_Taina \"Look who crossed the river today, @! Gus and Leah came to visit my stall!\"/speak Gus \"This steaming Tacacá is sensational, Tainá! Folks at the Stardrop Saloon are going to go wild when they taste it!$h\"/speak Leah \"And the Marajoara motifs on your pottery are pure inspiration! Thank you for introducing us to Vila Igarapé, @.$h\"/speak Glenda.EcosDaAmazonia_Taina \"It makes me so happy seeing our two worlds meet like this...$h\"/pause 400/end"
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

(EVT_EN / "MiniMuseu.json").write_text(json.dumps({
    "Glenda.EcosDaAmazonia_EventIaraDemetrius/f Glenda.EcosDaAmazonia_Iara 500/t 900 1800": "libraryTheme/9 8/farmer 9 11 0 Glenda.EcosDaAmazonia_Iara 8 7 1 Demetrius 10 7 3/skippable/pause 400/move farmer 0 -2 0/speak Demetrius \"Remarkable, Iara! The biodiversity of Samaúma Forest surpasses anything I've ever logged in the valley!\"/speak Glenda.EcosDaAmazonia_Iara \"And best of all, Demetrius, @ has been helping us preserve every single specimen right here in Casa da Memória!$h\"/speak Demetrius \"Keep up the great work, @. Completing this collection will be a landmark for science and culture across the whole region!$h\"/speak Glenda.EcosDaAmazonia_Iara \"Thank you for believing in our dream, @... it means so much to me.$l\"/pause 400/end"
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 4. Build Content Patcher i18n/default.json (EN) and i18n/pt.json (PT-BR)
i18n_en = {
    "loc.vila": "Vila Igarapé",
    "loc.museu": "Casa da Memória (Amazonian Mini Museum)",
    "loc.floresta": "Samaúma Forest",
    "loc.casa_iara": "Iara's Stilt House",
    "loc.casa_caua": "Cauã's Stilt House",
    "loc.casa_taina": "Tainá's Studio",
    "loc.casa_benedito": "Mestre Benedito's Cabin",
    "loc.casa_jurema": "Dona Jurema's Herb House",
    "fisharea.vila": "Vila Igarapé River",
    "fisharea.floresta": "Samaúma Stream",

    "obj.quitina.name": "Emerald Chitin",
    "obj.quitina.desc": "Metallic green carapace dropped by the Forest Hercules Beetle. Valuable for artisans, quests, and Casa da Memória.",
    "obj.seda.name": "Forest Silk",
    "obj.seda.desc": "Luminous silver thread spun by the Mist Tarantula. Prized for weaving and village offerings.",
    "obj.brasa.name": "Spirit Ember",
    "obj.brasa.desc": "Crystallized spark left by the Boitatá Fire Spirit. Radiates gentle warmth without burning your hands.",
    "obj.escama.name": "Iridescent Scale",
    "obj.escama.desc": "Blue-violet scale that shimmers in forest sunlight, dropped by the Shadow Igapó Piranha.",
    "obj.orvalho.name": "Golden Dewdrop",
    "obj.orvalho.desc": "Rare radiant drop from the Enchanted Dart Frog. Dona Jurema and Iara study its revitalizing properties.",
    "obj.vaso.name": "Marajoara Urn",
    "obj.vaso.desc": "Ancestral pottery painted with geometric patterns preserved beneath Samaúma roots. Sought by Casa da Memória.",
    "obj.muiraquita.name": "Jade Muiraquitã",
    "obj.muiraquita.desc": "Green jade amulet carved in the shape of a guardian frog. Legend says it brings luck and protection.",
    "obj.mascara.name": "Tapajonic Mask",
    "obj.mascara.desc": "Ceremonial clay mask with golden details, revealing the artistic richness of ancient rainforest peoples.",
    "obj.tambaqui.name": "Tambaqui",
    "obj.tambaqui.desc": "Sturdy Amazonian river fish, famous for its rich flavor when roasted over embers.",
    "obj.tucunare.name": "Tucunaré",
    "obj.tucunare.desc": "Agile golden-scaled predator with dark stripes. Beloved by igarapé anglers.",
    "obj.pirarucu.name": "Pirarucu",
    "obj.pirarucu.desc": "The red-tailed giant of Amazonian waters. A rare specimen worthy of Casa da Memória.",
    "obj.peixeboi.name": "Mystic Manatee",
    "obj.peixeboi.desc": "A serene, ultra-rare creature wrapped in bluish river glow. Mestre Benedito says it appears only to friends of the river.",
    "obj.acai.name": "Açaí",
    "obj.acai.desc": "Cluster of deep purple energy-rich berries harvested from floodplain palms.",
    "obj.cupuacu.name": "Cupuaçu",
    "obj.cupuacu.desc": "Amazonian fruit with creamy pulp and unmistakable aroma, prized for juices and desserts.",
    "obj.guarana.name": "Wild Guaraná",
    "obj.guarana.desc": "Bright red berry whose opened center resembles a watchful eye. Quickly restores rainforest explorers.",
    "obj.mandioca.name": "Cassava",
    "obj.mandioca.desc": "Nutritious root at the heart of riverside cooking — from golden tucupi broth to flour.",
    "obj.sem_acai.name": "Açaí Seeds",
    "obj.sem_acai.desc": "Plant in Spring or Summer. Takes 7 days to mature and regrows every 3 days.",
    "obj.sem_cupuacu.name": "Cupuaçu Seeds",
    "obj.sem_cupuacu.desc": "Plant in Summer or Fall. Takes 8 days to mature and regrows every 4 days.",
    "obj.sem_guarana.name": "Guaraná Seeds",
    "obj.sem_guarana.desc": "Plant in Spring, Summer, or Fall. Takes 7 days to mature and keeps producing.",
    "obj.sem_mandioca.name": "Cassava Cuttings",
    "obj.sem_mandioca.desc": "Plant in Spring, Summer, or Fall. Matures in 5 days with bountiful roots.",
    "obj.tigela_acai.name": "Açaí Bowl",
    "obj.tigela_acai.desc": "Chilled whipped açaí with a hint of guaraná. Instant boost for exploring the rainforest!",
    "obj.tacaca.name": "Steaming Tacacá",
    "obj.tacaca.desc": "Hot tucupi broth served in a traditional cuia. Brings a lively tingle, luck, and defense.",
    "obj.suco_cupuacu.name": "Cupuaçu Juice",
    "obj.suco_cupuacu.desc": "Refreshing, creamy, and fragrant. Perfect for warm foraging days in the woods.",
    "obj.peixe_tucupi.name": "Fish in Tucupi",
    "obj.peixe_tucupi.desc": "Traditional Vila Igarapé dish of fresh river fish simmered in golden cassava broth.",
    "obj.apito.name": "Boatman's Whistle",
    "obj.apito.desc": "Carved by Mestre Benedito. Use with the action button to summon the canoe to Vila Igarapé (or return to the valley).",
    "obj.guarana_dourado.name": "Golden Guaraná",
    "obj.guarana_dourado.desc": "Legendary relic awarded for completing Casa da Memória. Use to permanently awaken Samaúma's Blessing (+34 Max Energy)!",

    "shop.taina.greeting": "Welcome to my stall! I have rainforest seeds, warm Amazonian dishes, and riverside crafts.",
    "mail.boasvindas": "Hello, @![^]Old Willy spoke very fondly of you! My name is Mestre Benedito, boatman of Vila Igarapé — a cozy riverside village beside Samaúma Forest.[^]I've enclosed this Boatman's Whistle as a gift. Whenever you want to cross by canoe to our village, use the whistle (or press your travel hotkey) and I'll row you right over. Iara is curating Casa da Memória, our Mini Museum, and would love your help![^]— Mestre Benedito, Vila Igarapé%item id (O)Glenda.EcosDaAmazonia_ApitoBarqueiro 1 %%[#]Invitation to Vila Igarapé",
    "mail.museucompleto": "Dear @,[^]You completed the entire collection of Casa da Memória! Even Gunther sent a letter praising how carefully we preserved the heritage of the forest and river.[^]The Golden Guaraná now shines upon the altar and Samaúma's Blessing walks with you. Thank you for bringing Vila Igarapé to life![^]Warmly, Iara, Cauã, Tainá, Mestre Benedito & Dona Jurema.[#]Achievement: Guardian of the Amazon",

    "quest.quitina": "ItemDelivery/Samaúma Carapace/Cauã asked for an Emerald Chitin dropped by Forest Hercules Beetles in Samaúma Forest to reinforce trail gear./Deliver an Emerald Chitin to Cauã in Vila Igarapé./Glenda.EcosDaAmazonia_Caua Glenda.EcosDaAmazonia_QuitinaEsmeralda/-1/550/-1/true/Awesome! This emerald chitin is tough as ironwood. The forest already recognizes your courage!",
    "quest.brasa": "ItemDelivery/Flame of the Boitatá/Dona Jurema needs a Spirit Ember from the Boitatá Fire Spirit to prepare protective incense./Deliver a Spirit Ember to Dona Jurema in Vila Igarapé./Glenda.EcosDaAmazonia_Jurema Glenda.EcosDaAmazonia_BrasaFatua/-1/750/-1/true/Oh, what a serene glow! With this Spirit Ember, our nights on the stilt houses will be even safer.",
    "quest.seda": "ItemDelivery/Threads of the Mist/Tainá wants to test Forest Silk from the Mist Tarantula in her artisan crafts./Deliver a Forest Silk to Tainá./Glenda.EcosDaAmazonia_Taina Glenda.EcosDaAmazonia_SedaDaFloresta/-1/650/-1/true/Look at that silver sheen! Emily is going to be amazed when I show her what we can weave with this!",
    "quest.orvalho": "ItemDelivery/Golden Dewdrop Sample/Iara is cataloging Golden Dewdrops from Enchanted Dart Frogs to share her findings with Demetrius./Deliver a Golden Dewdrop to Iara./Glenda.EcosDaAmazonia_Iara Glenda.EcosDaAmazonia_OrvalhoDourado/-1/800/-1/true/Incredible! I'll record this in Casa da Memória's ledger — Demetrius won't believe this discovery!",
    "quest.escama": "ItemDelivery/Igapó Shimmer/Mestre Benedito wants an Iridescent Scale from the Shadow Piranha to show his old friend Willy./Deliver an Iridescent Scale to Mestre Benedito./Glenda.EcosDaAmazonia_Benedito Glenda.EcosDaAmazonia_EscamaIridescente/-1/700/-1/true/Haha! Wait till Willy sees a scale like this... he'll want to learn canoe paddling tomorrow!",

    "order.floresta.name": "Samaúma Forest Expedition",
    "order.floresta.text": "The monsters of Samaúma Forest have grown restless this week. Gather 5 Amazonian monster drops and deliver them to Cauã to keep the trails safe.",
    "order.floresta.obj1": "Collect 5 monster drops in Samaúma Forest",
    "order.floresta.obj2": "Deliver 5 Amazonian monster drops to Cauã",
    "order.floresta.msg": "Flawless work in the forest! The trails are safe and you earned every gold coin.",

    "vanilla.willy.vila": "Aha! So old Mestre Benedito finally ferried you over to Vila Igarapé? That boatman knows every bend of the river — and rumor says their Pirarucu puts up quite a fight on the line!$h",
    "vanilla.willy.museu": "Heard you completed Casa da Memória over in Vila Igarapé and won the Golden Guaraná! Benedito came by beaming with pride!$h",
    "vanilla.demetrius.vila": "Have you met Iara in Vila Igarapé? We've been exchanging scientific correspondence about Samaúma Forest's biodiversity! Her work at Casa da Memória is admirable.$h",
    "vanilla.demetrius.museu": "Fascinating! Iara sent me the full catalog of all 12 Amazonian specimens you donated. The Golden Guaraná deserves a whole research paper!$h",
    "vanilla.gus.vila": "Hey, @! Tainá from Vila Igarapé brought over Tacacá and Cupuaçu Juice for me to try at the Saloon yesterday! What an explosion of flavor — I've got to learn how to make tucupi!$h",
    "vanilla.gus.museu": "Tainá told me you completed the Amazonian Mini Museum! A glass of Cupuaçu Juice on the house for the Guardian of the Amazon!$h",
    "vanilla.leah.vila": "I met Tainá from Vila Igarapé recently! The Marajoara geometric designs she paints on pottery are breathtaking. I'd love to swap sculpting techniques with her.$h",
    "vanilla.leah.museu": "Casa da Memória looks stunning with all the Marajoara and Tapajonic relics you gathered, @! Congrats on the Golden Guaraná!$h",
    "vanilla.emily.vila": "Tainá showed me a strand of Forest Silk from Samaúma Forest... it shimmers like moonlight on water! I want to design an Amazon-inspired outfit!$h",
    "vanilla.emily.museu": "I sense a radiant golden aura around you today, @! That must be Samaúma's Blessing from the Golden Guaraná!$h",
    "vanilla.linus.vila": "Young Cauã from Vila Igarapé has a rare respect for the forest. Sometimes we meet by the treeline to talk about wild fruits and quiet trails.$h",
    "vanilla.linus.museu": "The forest smiles upon those who preserve its stories. Cauã told me the Golden Guaraná chose its guardian well.$h",
    "vanilla.evelyn.vila": "Dona Jurema over in Vila Igarapé is such a sweetheart, dear. She sent me fragrant rainforest cuttings for my garden!$h",
    "vanilla.evelyn.museu": "I'm so proud of you, dear! Dona Jurema sent a lovely note saying you completed Casa da Memória!$h",
    "vanilla.caroline.vila": "Dona Jurema taught me an herbal infusion with guaraná leaves from Vila Igarapé. My sunroom has never smelled so wonderful!$h",
    "vanilla.caroline.museu": "Congratulations on earning the Golden Guaraná, @! The whole valley is talking about Casa da Memória!",
    "vanilla.wizard.vila": "Hmm... so you have crossed the waters to Vila Igarapé. Dona Jurema keeps ancient wisdom of the Boitatá and Samaúma Forest. Treat the spirits there with reverence.",
    "vanilla.wizard.museu": "Remarkable. The Golden Guaraná blooms only when echoes of forest, river, and ancestors unite in harmony. You have proven your worth.",
    "vanilla.robin.vila": "Tainá invited me to check out the stilt houses in Vila Igarapé! Building right above the igarapé waters is brilliant carpentry!$h",
    "vanilla.abigail.vila": "Hey! Cauã told me there are Hercules Beetles and Boitatá Spirits in Samaúma Forest! Take me along next time you go exploring!$h",

    "gift.iara": "Whoa! What an incredible specimen! I'll log this in Casa da Memória today!/Glenda.EcosDaAmazonia_OrvalhoDourado Glenda.EcosDaAmazonia_MuiraquitaJade Glenda.EcosDaAmazonia_TigelaAcai Glenda.EcosDaAmazonia_VasoMarajoara 74/Thank you so much! I love studying things like this./Glenda.EcosDaAmazonia_Acai Glenda.EcosDaAmazonia_Cupuacu Glenda.EcosDaAmazonia_SucoCupuacu 253 395/Hmm... I don't think I can catalog this, sorry./168 169 170/Oh no... this really doesn't belong in the lab./167 171 172/Thank you for thinking of me!//",
    "gift.caua": "Now we're talking! This carries the strength of Samaúma Forest! Thanks a ton!/Glenda.EcosDaAmazonia_QuitinaEsmeralda Glenda.EcosDaAmazonia_BrasaFatua Glenda.EcosDaAmazonia_PeixeTucupi Glenda.EcosDaAmazonia_GuaranaSilvestre/Nice! This will really help on the trails./Glenda.EcosDaAmazonia_EscamaIridescente Glenda.EcosDaAmazonia_TigelaAcai Glenda.EcosDaAmazonia_Tambaqui 227/Hmm, I don't really use this in the woods./168 169/Seriously? This is river trash!/167 170 171 172/Thanks for bringing this!//",
    "gift.taina": "Oh, I love it!! This will inspire my next Marajoara vessel — and my next recipe!/Glenda.EcosDaAmazonia_SedaDaFloresta Glenda.EcosDaAmazonia_VasoMarajoara Glenda.EcosDaAmazonia_Tacaca Glenda.EcosDaAmazonia_SucoCupuacu 207/How thoughtful! Thank you, straight to the studio!/Glenda.EcosDaAmazonia_Acai Glenda.EcosDaAmazonia_Cupuacu Glenda.EcosDaAmazonia_Mandioca 330/Ah... thanks, though I'm not sure what to do with this./168 169/Yuck! Better keep that far away from the kitchen./167 170 171 172/Thank you, how kind!//",
    "gift.benedito": "Hahaha! Look at that beauty! Even Willy would be jealous of a gift like this!/Glenda.EcosDaAmazonia_Pirarucu Glenda.EcosDaAmazonia_PeixeTucupi Glenda.EcosDaAmazonia_EscamaIridescente Glenda.EcosDaAmazonia_Tambaqui 346/Splendid, young friend! The river thanks you./Glenda.EcosDaAmazonia_Tucunare Glenda.EcosDaAmazonia_Tacaca 136 142/Hmm... won't even work as bait, but I appreciate it./168 169/Never toss trash in the river! Let's care for the waters./167 170 171 172/Thank you for the thought!//",
    "gift.jurema": "What a blessing from the forest! I can feel its good energy. Thank you, dear!/Glenda.EcosDaAmazonia_BrasaFatua Glenda.EcosDaAmazonia_OrvalhoDourado Glenda.EcosDaAmazonia_MascaraTapajonica Glenda.EcosDaAmazonia_Tacaca 614/Oh, what a lovely treat! I'll brew a warm tea with care./Glenda.EcosDaAmazonia_GuaranaSilvestre Glenda.EcosDaAmazonia_Cupuacu Glenda.EcosDaAmazonia_Acai 340/I don't need this right now, dear./168 169/This carries heavy energy... best let it go./167 170 171 172/How kind of you, thank you!//"
}

i18n_pt = {
    "loc.vila": "Vila Igarapé",
    "loc.museu": "Casa da Memória Amazônica",
    "loc.floresta": "Floresta da Samaúma",
    "loc.casa_iara": "Palafita da Iara",
    "loc.casa_caua": "Palafita do Cauã",
    "loc.casa_taina": "Ateliê da Tainá",
    "loc.casa_benedito": "Cabana do Mestre Benedito",
    "loc.casa_jurema": "Casa das Ervas da Dona Jurema",
    "fisharea.vila": "Igarapé da Vila",
    "fisharea.floresta": "Igarapé da Samaúma",

    "obj.quitina.name": "Quitina Esmeralda",
    "obj.quitina.desc": "Carapaça verde-metálica caída do Besouro-Hércules da Mata. Valiosa para artesãos, missões e para a Casa da Memória.",
    "obj.seda.name": "Seda da Floresta",
    "obj.seda.desc": "Fio prateado e resistente fiado pela Aranha-Caranguejeira da Névoa. Muito procurado para tecelagem e oferendas.",
    "obj.brasa.name": "Brasa-Fátua",
    "obj.brasa.desc": "Fagulha cristalizada deixada pelo Espírito do Boitatá. Ainda irradia um calor suave sem queimar as mãos.",
    "obj.escama.name": "Escama Iridescente",
    "obj.escama.desc": "Escama azul-violeta que brilha sob o sol da mata, caída da Piranha-Sombria do Igapó.",
    "obj.orvalho.name": "Orvalho Dourado",
    "obj.orvalho.desc": "Gota rara e luminosa coletada do Sapo-Flecha Encantado. Dona Jurema e Iara estudam suas propriedades revitalizantes.",
    "obj.vaso.name": "Vaso Marajoara",
    "obj.vaso.desc": "Cerâmica ancestral pintada com grafismos geométricos preservados sob as raízes da Samaúma. Peça cobiçada pela Casa da Memória.",
    "obj.muiraquita.name": "Muiraquitã de Jade",
    "obj.muiraquita.desc": "Amuleto esculpido em pedra verde no formato de um pequeno sapo guardião. Segundo as lendas, traz sorte e proteção.",
    "obj.mascara.name": "Máscara Tapajônica",
    "obj.mascara.desc": "Máscara cerimonial em argila e detalhes dourados. Revela a riqueza artística dos antigos povos da floresta.",
    "obj.tambaqui.name": "Tambaqui",
    "obj.tambaqui.desc": "Peixe robusto dos rios amazônicos, famoso pelo sabor marcante quando assado na brasa.",
    "obj.tucunare.name": "Tucunaré",
    "obj.tucunare.desc": "Predador ágil de escamas douradas e listras escuras. Adorado pelos pescadores do igarapé.",
    "obj.pirarucu.name": "Pirarucu",
    "obj.pirarucu.desc": "O gigante de escamas avermelhadas das águas amazônicas. Espécime raro digno da Casa da Memória.",
    "obj.peixeboi.name": "Peixe-Boi Místico",
    "obj.peixeboi.desc": "Uma criatura serena e raríssima envolta em brilho azulado do igarapé. Mestre Benedito diz que aparece apenas para quem respeita o rio.",
    "obj.acai.name": "Açaí",
    "obj.acai.desc": "Cacho de pequenos frutos roxos cheios de energia, colhidos no alto das palmeiras da várzea.",
    "obj.cupuacu.name": "Cupuaçu",
    "obj.cupuacu.desc": "Fruto amazônico de polpa cremosa e aroma inconfundível, muito usado em sucos e doces.",
    "obj.guarana.name": "Guaraná Silvestre",
    "obj.guarana.desc": "Fruto vermelho-vivo cujo interior parece um pequeno olho atento. Revigora rapidamente quem explora a mata.",
    "obj.mandioca.name": "Mandioca",
    "obj.mandioca.desc": "Raiz nutritiva que é a base da culinária ribeirinha — do tucupi à farinha d'água.",
    "obj.sem_acai.name": "Semente de Açaí",
    "obj.sem_acai.desc": "Plante na Primavera ou Verão. Leva 7 dias para crescer e volta a produzir a cada 3 dias.",
    "obj.sem_cupuacu.name": "Semente de Cupuaçu",
    "obj.sem_cupuacu.desc": "Plante no Verão ou Outono. Leva 8 dias para crescer e volta a produzir a cada 4 dias.",
    "obj.sem_guarana.name": "Semente de Guaraná",
    "obj.sem_guarana.desc": "Plante na Primavera, Verão ou Outono. Leva 7 dias para amadurecer e produz continuamente.",
    "obj.sem_mandioca.name": "Rama de Mandioca",
    "obj.sem_mandioca.desc": "Plante na Primavera, Verão ou Outono. Cresce em 5 dias e rende raízes fartas.",
    "obj.tigela_acai.name": "Tigela de Açaí",
    "obj.tigela_acai.desc": "Açaí batido bem gelado com toque de guaraná. Dá um ânimo instantâneo para atravessar a floresta!",
    "obj.tacaca.name": "Tacacá Fumegante",
    "obj.tacaca.desc": "Caldo quente de tucupi servido na cuia. Traz um leve formigamento saboroso, sorte e proteção.",
    "obj.suco_cupuacu.name": "Suco de Cupuaçu",
    "obj.suco_cupuacu.desc": "Refrescante, cremoso e aromático. Perfeito para dias quentes de coleta na mata.",
    "obj.peixe_tucupi.name": "Peixe no Tucupi",
    "obj.peixe_tucupi.desc": "Receita tradicional da Vila Igarapé preparada com peixe fresco e caldo dourado de mandioca.",
    "obj.apito.name": "Apito do Barqueiro",
    "obj.apito.desc": "Um apito entalhado pelo Mestre Benedito. Use-o com o botão de ação para chamar a canoa até a Vila Igarapé (ou voltar ao vale).",
    "obj.guarana_dourado.name": "Guaraná Dourado",
    "obj.guarana_dourado.desc": "Relíquia lendária concedida ao completar a Casa da Memória Amazônica. Use para despertar permanentemente a Bênção da Samaúma (+34 de Energia Máxima)!",

    "shop.taina.greeting": "Bem-vindo à minha barraquinha! Tenho sementes da mata, pratos quentinhos e artesanato ribeirinho.",
    "mail.boasvindas": "Olá, @![^]O velho Willy falou muito bem de você! Meu nome é Mestre Benedito, barqueiro da Vila Igarapé — uma pequena comunidade ribeirinha cercada pela Floresta da Samaúma.[^]Enviei este Apito do Barqueiro de presente. Sempre que quiser atravessar de canoa até nossa vila, use o apito (ou aperte a tecla de travessia) e eu levo você até lá. A Iara está montando a Casa da Memória, nosso Mini Museu, e adoraria sua ajuda![^]— Mestre Benedito, Vila Igarapé%item id (O)Glenda.EcosDaAmazonia_ApitoBarqueiro 1 %%[#]Convite para a Vila Igarapé",
    "mail.museucompleto": "Querido(a) @,[^]Você conseguiu completar toda a coleção da Casa da Memória Amazônica! Até o Gunther mandou uma carta elogiando o cuidado com que preservamos a história da floresta e do rio.[^]O Guaraná Dourado agora brilha no altar e a Bênção da Samaúma acompanha seus passos. Obrigada por tornar a Vila Igarapé ainda mais viva![^]Com carinho, Iara, Cauã, Tainá, Mestre Benedito e Dona Jurema.[#]Conquista: Guardião da Amazônia",

    "quest.quitina": "ItemDelivery/Carapaça da Samaúma/Cauã pediu uma Quitina Esmeralda caída dos Besouros-Hércules na Floresta da Samaúma para reforçar os equipamentos da trilha./Entregue uma Quitina Esmeralda ao Cauã na Vila Igarapé./Glenda.EcosDaAmazonia_Caua Glenda.EcosDaAmazonia_QuitinaEsmeralda/-1/550/-1/true/Excelente! Essa quitina esmeralda é resistente como madeira de lei. A floresta já reconhece sua coragem!",
    "quest.brasa": "ItemDelivery/Chama do Boitatá/Dona Jurema precisa de uma Brasa-Fátua deixada pelo Espírito do Boitatá para preparar seus incensos protetores./Entregue uma Brasa-Fátua para Dona Jurema na Vila Igarapé./Glenda.EcosDaAmazonia_Jurema Glenda.EcosDaAmazonia_BrasaFatua/-1/750/-1/true/Ah, que brilho sereno! Com esta Brasa-Fátua, nossas noites na palafita ficarão ainda mais protegidas.",
    "quest.seda": "ItemDelivery/Fios da Névoa/Tainá quer testar a Seda da Floresta caída da Aranha-Caranguejeira da Névoa em suas peças artesanais./Entregue uma Seda da Floresta para a Tainá./Glenda.EcosDaAmazonia_Taina Glenda.EcosDaAmazonia_SedaDaFloresta/-1/650/-1/true/Olha esse brilho prateado! A Emily vai ficar encantada quando eu mostrar o que dá para tecer com isso!",
    "quest.orvalho": "ItemDelivery/Amostra de Orvalho Dourado/Iara está catalogando o Orvalho Dourado dos Sapos-Flecha Encantados para compartilhar a pesquisa com o Demetrius./Entregue um Orvalho Dourado para a Iara./Glenda.EcosDaAmazonia_Iara Glenda.EcosDaAmazonia_OrvalhoDourado/-1/800/-1/true/Incrível! Vou anotar tudo no caderno da Casa da Memória — o Demetrius mal vai acreditar nessa descoberta!",
    "quest.escama": "ItemDelivery/Brilho do Igapó/Mestre Benedito quer uma Escama Iridescente da Piranha-Sombria para mostrar ao velho amigo Willy./Entregue uma Escama Iridescente ao Mestre Benedito./Glenda.EcosDaAmazonia_Benedito Glenda.EcosDaAmazonia_EscamaIridescente/-1/700/-1/true/Haha! Espera só até o Willy ver uma escama dessas... ele vai querer aprender a remar no igarapé amanhã mesmo!",

    "order.floresta.name": "Expedição na Floresta da Samaúma",
    "order.floresta.text": "Os monstros da Floresta da Samaúma ficaram agitados nesta semana. Colete 5 itens caídos de monstros amazônicos e entregue-os ao Cauã para manter as trilhas seguras.",
    "order.floresta.obj1": "Colete 5 drops de monstros na Floresta da Samaúma",
    "order.floresta.obj2": "Entregue 5 drops de monstros amazônicos ao Cauã",
    "order.floresta.msg": "Trabalho impecável na floresta! As trilhas estão seguras e você mereceu cada moeda de ouro.",

    "vanilla.willy.vila": "Aham! Então o velho Mestre Benedito finalmente te levou de canoa até a Vila Igarapé? Aquele barqueiro conhece cada curva do rio — e dizem que o Pirarucu de lá dá uma briga boa na linha!$h",
    "vanilla.willy.museu": "Ouvi dizer que você completou a Casa da Memória lá na Vila Igarapé e ganhou o Guaraná Dourado! O Benedito veio me contar todo orgulhoso!$h",
    "vanilla.demetrius.vila": "Você conheceu a Iara na Vila Igarapé? Estamos trocando correspondência científica sobre a fauna e a flora da Floresta da Samaúma! O trabalho dela na Casa da Memória é admirável.$h",
    "vanilla.demetrius.museu": "Fascinante! A Iara me enviou o catálogo completo das 12 peças amazônicas que você doou. A existência do Guaraná Dourado merece um artigo científico inteiro!$h",
    "vanilla.gus.vila": "Ei, @! A Tainá lá da Vila Igarapé trouxe Tacacá e Suco de Cupuaçu para eu provar ontem no Saloon! Que explosão de sabores — já quero aprender a fazer tucupi!$h",
    "vanilla.gus.museu": "A Tainá me contou que você completou o Mini Museu Amazônico! Um brinde de Suco de Cupuaçu por conta da casa para o Guardião da Amazônia!$h",
    "vanilla.leah.vila": "Conheci a Tainá da Vila Igarapé recentemente! Os grafismos marajoaras que ela faz na cerâmica são de tirar o fôlego. Quero trocar técnicas de escultura com ela.$h",
    "vanilla.leah.museu": "A Casa da Memória ficou linda com todas as relíquias marajoaras e tapajônicas que você reuniu, @! Parabéns pelo Guaraná Dourado!$h",
    "vanilla.emily.vila": "A Tainá me mostrou um fio de Seda da Floresta da Samaúma... ele brilha como água ao luar! Quero muito criar uma coleção inspirada na Amazônia!$h",
    "vanilla.emily.museu": "Sinto uma aura dourada ao seu redor hoje, @! Deve ser a Bênção da Samaúma do Guaraná Dourado!$h",
    "vanilla.linus.vila": "O jovem Cauã da Vila Igarapé tem um respeito raro pela floresta. Às vezes nos encontramos na beira da mata para conversar sobre as trilhas e os frutos silvestres.$h",
    "vanilla.linus.museu": "A floresta sorri para quem preserva suas histórias. O Cauã me disse que o Guaraná Dourado escolheu bem seu guardião.$h",
    "vanilla.evelyn.vila": "A Dona Jurema lá da Vila Igarapé é um amor de pessoa, querido(a). Ela me enviou sementes perfumadas da floresta para meu jardim!$h",
    "vanilla.evelyn.museu": "Que orgulho de você, meu bem! A Dona Jurema mandou um bilhetinho dizendo que você completou a Casa da Memória!$h",
    "vanilla.caroline.vila": "Dona Jurema me ensinou uma infusão com folhas de guaraná e ervas da Vila Igarapé. Minha sala de chá nunca cheirou tão bem!$h",
    "vanilla.caroline.museu": "Parabéns pela conquista do Guaraná Dourado, @! Todo o vale está comentando sobre a Casa da Memória Amazônica!",
    "vanilla.wizard.vila": "Hmm... então você atravessou as águas até a Vila Igarapé. Dona Jurema guarda saberes antigos sobre o Boitatá e a Floresta da Samaúma. Trate os espíritos de lá com cautela e respeito.",
    "vanilla.wizard.museu": "Notável. O Guaraná Dourado só floresce quando os ecos da floresta, do rio e dos antigos são reunidos em harmonia. Você provou seu valor.",
    "vanilla.robin.vila": "A Tainá me convidou para conhecer as casas de palafita da Vila Igarapé! A engenharia sobre as águas do igarapé é genial!$h",
    "vanilla.abigail.vila": "Ei! O Cauã me contou que existem Besouros-Hércules e Espíritos do Boitatá na Floresta da Samaúma! Na próxima vez me chama para explorar junto!$h",

    "gift.iara": "Uau! Que espécime incrível! Vou registrar isso hoje mesmo na Casa da Memória!/Glenda.EcosDaAmazonia_OrvalhoDourado Glenda.EcosDaAmazonia_MuiraquitaJade Glenda.EcosDaAmazonia_TigelaAcai Glenda.EcosDaAmazonia_VasoMarajoara 74/Muito obrigada! Adoro estudar coisas assim./Glenda.EcosDaAmazonia_Acai Glenda.EcosDaAmazonia_Cupuacu Glenda.EcosDaAmazonia_SucoCupuacu 253 395/Hm... acho que não consigo catalogar isso, desculpe./168 169 170/Ah não... isso realmente não combina com o laboratório./167 171 172/Obrigada pela lembrança!//",
    "gift.caua": "Aí sim! Isso tem a força da Floresta da Samaúma! Valeu demais!/Glenda.EcosDaAmazonia_QuitinaEsmeralda Glenda.EcosDaAmazonia_BrasaFatua Glenda.EcosDaAmazonia_PeixeTucupi Glenda.EcosDaAmazonia_GuaranaSilvestre/Boa! Vai ajudar muito nas trilhas./Glenda.EcosDaAmazonia_EscamaIridescente Glenda.EcosDaAmazonia_TigelaAcai Glenda.EcosDaAmazonia_Tambaqui 227/Hmm, não costumo usar isso na mata./168 169/Sério? Isso aqui é lixo do rio!/167 170 171 172/Valeu por trazer!//",
    "gift.taina": "Nossa, eu amei!! Vai inspirar minha próxima cerâmica marajoara — e meu próximo prato!/Glenda.EcosDaAmazonia_SedaDaFloresta Glenda.EcosDaAmazonia_VasoMarajoara Glenda.EcosDaAmazonia_Tacaca Glenda.EcosDaAmazonia_SucoCupuacu 207/Que carinho! Muito obrigada, vai direto para o ateliê./Glenda.EcosDaAmazonia_Acai Glenda.EcosDaAmazonia_Cupuacu Glenda.EcosDaAmazonia_Mandioca 330/Ah... obrigada, mas não sei bem o que fazer com isso./168 169/Eca! Melhor deixar isso bem longe da cozinha./167 170 171 172/Obrigada, que gentileza!//",
    "gift.benedito": "Hahaha! Olha só que beleza! Até o Willy ia ficar com inveja de um presente desses!/Glenda.EcosDaAmazonia_Pirarucu Glenda.EcosDaAmazonia_PeixeTucupi Glenda.EcosDaAmazonia_EscamaIridescente Glenda.EcosDaAmazonia_Tambaqui 346/Muito bom, meu jovem! O rio agradece./Glenda.EcosDaAmazonia_Tucunare Glenda.EcosDaAmazonia_Tacaca 136 142/Hum... não serve nem de isca, mas agradeço./168 169/Lixo no rio nunca, rapaz! Vamos cuidar das águas./167 170 171 172/Obrigado pela consideração!//",
    "gift.jurema": "Que bênção da floresta! Sinto a energia boa daqui. Muito obrigada, meu bem!/Glenda.EcosDaAmazonia_BrasaFatua Glenda.EcosDaAmazonia_OrvalhoDourado Glenda.EcosDaAmazonia_MascaraTapajonica Glenda.EcosDaAmazonia_Tacaca 614/Ah, que mimo gostoso! Vou preparar um chá com carinho./Glenda.EcosDaAmazonia_GuaranaSilvestre Glenda.EcosDaAmazonia_Cupuacu Glenda.EcosDaAmazonia_Acai 340/Não preciso disso por agora, querido(a)./168 169/Isso carrega uma energia pesada... melhor descartar./167 170 171 172/Que gentileza sua, obrigada!//"
}

assert set(i18n_en.keys()) == set(i18n_pt.keys()), "i18n key mismatch between EN and PT!"
(I18N_DIR / "default.json").write_text(json.dumps(i18n_en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(I18N_DIR / "pt.json").write_text(json.dumps(i18n_pt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 5. Update content.json to add LangFolder DynamicToken
cp_root = json.loads((CP / "content.json").read_text(encoding="utf-8"))
cp_root["DynamicTokens"] = [
    {"Name": "LangFolder", "Value": "en"},
    {"Name": "LangFolder", "Value": "pt", "When": {"Language": "pt"}}
]
(CP / "content.json").write_text(json.dumps(cp_root, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 6. Update dialogues_npcs.json & events.json to use {{LangFolder}}
dlg_npcs = json.loads((DATA / "dialogues_npcs.json").read_text(encoding="utf-8"))
for ch in dlg_npcs["Changes"]:
    ch["FromFile"] = ch["FromFile"].replace("data/dialogues/", "data/dialogues_{{LangFolder}}/")
(DATA / "dialogues_npcs.json").write_text(json.dumps(dlg_npcs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

evts = json.loads((DATA / "events.json").read_text(encoding="utf-8"))
for ch in evts["Changes"]:
    ch["FromFile"] = ch["FromFile"].replace("data/events/", "data/events_{{LangFolder}}/")
(DATA / "events.json").write_text(json.dumps(evts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 7. Wire {{i18n:...}} into objects.json, locations.json, shops.json, mail.json, quests.json, gifts.json, dialogues_vanilla.json, recipes.json
obj_key_map = {
    "Glenda.EcosDaAmazonia_QuitinaEsmeralda": "quitina",
    "Glenda.EcosDaAmazonia_SedaDaFloresta": "seda",
    "Glenda.EcosDaAmazonia_BrasaFatua": "brasa",
    "Glenda.EcosDaAmazonia_EscamaIridescente": "escama",
    "Glenda.EcosDaAmazonia_OrvalhoDourado": "orvalho",
    "Glenda.EcosDaAmazonia_VasoMarajoara": "vaso",
    "Glenda.EcosDaAmazonia_MuiraquitaJade": "muiraquita",
    "Glenda.EcosDaAmazonia_MascaraTapajonica": "mascara",
    "Glenda.EcosDaAmazonia_Tambaqui": "tambaqui",
    "Glenda.EcosDaAmazonia_Tucunare": "tucunare",
    "Glenda.EcosDaAmazonia_Pirarucu": "pirarucu",
    "Glenda.EcosDaAmazonia_PeixeBoiMistico": "peixeboi",
    "Glenda.EcosDaAmazonia_Acai": "acai",
    "Glenda.EcosDaAmazonia_Cupuacu": "cupuacu",
    "Glenda.EcosDaAmazonia_GuaranaSilvestre": "guarana",
    "Glenda.EcosDaAmazonia_Mandioca": "mandioca",
    "Glenda.EcosDaAmazonia_SementeAcai": "sem_acai",
    "Glenda.EcosDaAmazonia_SementeCupuacu": "sem_cupuacu",
    "Glenda.EcosDaAmazonia_SementeGuarana": "sem_guarana",
    "Glenda.EcosDaAmazonia_SementeMandioca": "sem_mandioca",
    "Glenda.EcosDaAmazonia_TigelaAcai": "tigela_acai",
    "Glenda.EcosDaAmazonia_Tacaca": "tacaca",
    "Glenda.EcosDaAmazonia_SucoCupuacu": "suco_cupuacu",
    "Glenda.EcosDaAmazonia_PeixeTucupi": "peixe_tucupi",
    "Glenda.EcosDaAmazonia_ApitoBarqueiro": "apito",
    "Glenda.EcosDaAmazonia_GuaranaDourado": "guarana_dourado",
}
objs = json.loads((DATA / "objects.json").read_text(encoding="utf-8"))
for oid, short in obj_key_map.items():
    objs["Changes"][0]["Entries"][oid]["DisplayName"] = f"{{{{i18n:obj.{short}.name}}}}"
    objs["Changes"][0]["Entries"][oid]["Description"] = f"{{{{i18n:obj.{short}.desc}}}}"
(DATA / "objects.json").write_text(json.dumps(objs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

locs = json.loads((DATA / "locations.json").read_text(encoding="utf-8"))
loc_map = {
    "Glenda.EcosDaAmazonia_VilaIgarape": "loc.vila",
    "Glenda.EcosDaAmazonia_MiniMuseu": "loc.museu",
    "Glenda.EcosDaAmazonia_Floresta": "loc.floresta",
    "Glenda.EcosDaAmazonia_CasaIara": "loc.casa_iara",
    "Glenda.EcosDaAmazonia_CasaCaua": "loc.casa_caua",
    "Glenda.EcosDaAmazonia_CasaTaina": "loc.casa_taina",
    "Glenda.EcosDaAmazonia_CasaBenedito": "loc.casa_benedito",
    "Glenda.EcosDaAmazonia_CasaJurema": "loc.casa_jurema",
}
for lid, ikey in loc_map.items():
    locs["Changes"][0]["Entries"][lid]["DisplayName"] = f"{{{{i18n:{ikey}}}}}"
locs["Changes"][0]["Entries"]["Glenda.EcosDaAmazonia_VilaIgarape"]["FishAreas"]["IgarapeVila"]["DisplayName"] = "{{i18n:fisharea.vila}}"
locs["Changes"][0]["Entries"]["Glenda.EcosDaAmazonia_Floresta"]["FishAreas"]["IgarapeFloresta"]["DisplayName"] = "{{i18n:fisharea.floresta}}"
(DATA / "locations.json").write_text(json.dumps(locs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

shops = json.loads((DATA / "shops.json").read_text(encoding="utf-8"))
shops["Changes"][0]["Entries"]["Glenda.EcosDaAmazonia_ShopTaina"]["Owners"][0]["Dialogues"][0]["Dialogue"] = "{{i18n:shop.taina.greeting}}"
(DATA / "shops.json").write_text(json.dumps(shops, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

mail = json.loads((DATA / "mail.json").read_text(encoding="utf-8"))
mail["Changes"][0]["Entries"]["Glenda.EcosDaAmazonia_MailBoasVindas"] = "{{i18n:mail.boasvindas}}"
mail["Changes"][0]["Entries"]["Glenda.EcosDaAmazonia_MailMuseuCompleto"] = "{{i18n:mail.museucompleto}}"
(DATA / "mail.json").write_text(json.dumps(mail, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

quests = json.loads((DATA / "quests.json").read_text(encoding="utf-8"))
q_entries = quests["Changes"][0]["Entries"]
q_entries["Glenda.EcosDaAmazonia_QuestQuitina"] = "{{i18n:quest.quitina}}"
q_entries["Glenda.EcosDaAmazonia_QuestBrasa"] = "{{i18n:quest.brasa}}"
q_entries["Glenda.EcosDaAmazonia_QuestSeda"] = "{{i18n:quest.seda}}"
q_entries["Glenda.EcosDaAmazonia_QuestOrvalho"] = "{{i18n:quest.orvalho}}"
q_entries["Glenda.EcosDaAmazonia_QuestEscama"] = "{{i18n:quest.escama}}"
ord_f = quests["Changes"][1]["Entries"]["Glenda.EcosDaAmazonia_OrderFloresta"]
ord_f["Name"] = "{{i18n:order.floresta.name}}"
ord_f["Text"] = "{{i18n:order.floresta.text}}"
ord_f["Objectives"][0]["Text"] = "{{i18n:order.floresta.obj1}}"
ord_f["Objectives"][1]["Text"] = "{{i18n:order.floresta.obj2}}"
ord_f["Objectives"][1]["Data"]["Message"] = "{{i18n:order.floresta.msg}}"
(DATA / "quests.json").write_text(json.dumps(quests, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

gifts = json.loads((DATA / "gifts.json").read_text(encoding="utf-8"))
for npc_id, short in [
    ("Glenda.EcosDaAmazonia_Iara", "iara"),
    ("Glenda.EcosDaAmazonia_Caua", "caua"),
    ("Glenda.EcosDaAmazonia_Taina", "taina"),
    ("Glenda.EcosDaAmazonia_Benedito", "benedito"),
    ("Glenda.EcosDaAmazonia_Jurema", "jurema"),
]:
    gifts["Changes"][0]["Entries"][npc_id] = f"{{{{i18n:gift.{short}}}}}"
(DATA / "gifts.json").write_text(json.dumps(gifts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

recipes = json.loads((DATA / "recipes.json").read_text(encoding="utf-8"))
r_e = recipes["Changes"][0]["Entries"]
r_e["Glenda.EcosDaAmazonia_TigelaAcai"] = "Glenda.EcosDaAmazonia_Acai 2 Glenda.EcosDaAmazonia_GuaranaSilvestre 1/1 1/Glenda.EcosDaAmazonia_TigelaAcai/default/{{i18n:obj.tigela_acai.name}}"
r_e["Glenda.EcosDaAmazonia_Tacaca"] = "Glenda.EcosDaAmazonia_Mandioca 2 720 1/1 1/Glenda.EcosDaAmazonia_Tacaca/f Glenda.EcosDaAmazonia_Taina 3/{{i18n:obj.tacaca.name}}"
r_e["Glenda.EcosDaAmazonia_SucoCupuacu"] = "Glenda.EcosDaAmazonia_Cupuacu 2 245 1/1 1/Glenda.EcosDaAmazonia_SucoCupuacu/default/{{i18n:obj.suco_cupuacu.name}}"
r_e["Glenda.EcosDaAmazonia_PeixeTucupi"] = "Glenda.EcosDaAmazonia_Tambaqui 1 Glenda.EcosDaAmazonia_Mandioca 2/1 1/Glenda.EcosDaAmazonia_PeixeTucupi/f Glenda.EcosDaAmazonia_Jurema 3/{{i18n:obj.peixe_tucupi.name}}"
(DATA / "recipes.json").write_text(json.dumps(recipes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

v_dlg = json.loads((DATA / "dialogues_vanilla.json").read_text(encoding="utf-8"))
for ch in v_dlg["Changes"]:
    npc_lower = ch["Target"].split("/")[-1].lower()
    entries = ch["Entries"]
    if "Glenda.EcosDaAmazonia_TopicVilaDescoberta" in entries:
        entries["Glenda.EcosDaAmazonia_TopicVilaDescoberta"] = f"{{{{i18n:vanilla.{npc_lower}.vila}}}}"
    if "Glenda.EcosDaAmazonia_TopicMuseuCompleto" in entries:
        entries["Glenda.EcosDaAmazonia_TopicMuseuCompleto"] = f"{{{{i18n:vanilla.{npc_lower}.museu}}}}"
(DATA / "dialogues_vanilla.json").write_text(json.dumps(v_dlg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("BILINGUAL EN + PT-BR CONTENT PATCHER LOCALIZATION COMPLETE!")
