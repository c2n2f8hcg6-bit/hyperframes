# WE ON GO – CapCut receptas

Tas pats montažas, kurį padariau HyperFrames, išrašytas taip, kad galėtum jį atkurti arba keisti CapCut programoje.
Laikai sekundėmis. Jie surišti su dainos ritmu: **131 BPM, 1 taktas = 1,832 s**.

## 0. Projektas

- Formatas **9:16, 1080×1920, 30 fps** (jei nori sklandesnių sulėtinimų, rinkis 60 fps).
- Daina: „WE ON GO – BIA“. Pradėk ją nuo pat pradžios. Video laike **0,9 s** (ten, kur intro paspaudžiamas „play“) turi skambėti dainos 0,0 s.
- **Licencija:** dainą ištraukiau iš tavo Spotify ekrano įrašo, todėl ji tinka tik asmeniniam naudojimui.
  Keldamas į TikTok pridėk dainą iš **TikTok garsų bibliotekos**, o ne įkeptą į video. Taip ji nebus užblokuota.
  CapCut bibliotekos dainos su žyma „Commercial use“ dažnai licencijuotos tik TikTok, ne YouTube ir ne Instagram.

## 1. Spalvos (visiems klipams: Adjust)

Brightness −10 · Contrast +25 · Saturation −60 · Temperature −10 (šaltesni šešėliai) · Highlights −10 ·
Vignette +30 · Grain +20. Viršuje ir apačioje uždėk juodas juostas po ~150 px (kino rėmas).

## 2. Kadrų sąrašas (iškirpimas → laikas montaže → greitis)

| #   | Failas (tavo įkeltas)      | Nuo (s) | Montaže     | Ilgis | Greitis   | Pastaba                                                     |
| --- | -------------------------- | ------- | ----------- | ----- | --------- | ----------------------------------------------------------- |
| 0   | 7489AA3D… (boksas)         | 3,3     | 0,00–2,83   | 2,83  | 1.0×      | bokso batai žengia, intro su iPhone valdymo centru          |
| 1   | 7489AA3D… (boksas)         | 31,6    | 2,83–6,50   | 3,66  | 1.0×      | **Crop** ant kriaušės ir pirštinių (dešinė viršutinė dalis) |
| 2   | IMG_3880 (dipsai)          | 26,25   | 6,50–10,16  | 3,66  | 1.0×      | keli dipsai                                                 |
| 3   | a8f2138f… (prisitraukimai) | 8,2     | 10,16–13,82 | 3,66  | 1.1×      | crop arčiau tavęs                                           |
| 4   | 7489AA3D… (boksas)         | 11,4    | 13,82–15,66 | 1,83  | 0.6×      | sulėtinta smūgių kombinacija                                |
| 5   | 9B2A6733… (pritūpimai)     | 13,8    | 15,66–19,32 | 3,66  | 0.9×      |                                                             |
| 6   | 7489AA3D… (boksas)         | 26,0    | 19,32–22,99 | 3,66  | 1.0×      | antras raundas                                              |
| 7   | IMG_3880 (dipsai)          | 36,2    | 22,99–26,65 | 3,66  | 1.0×      | vėlesnė serija                                              |
| 8   | E67B062A… (snatch)         | 5,97    | 26,65–33,98 | 7,33  | **Curve** | žr. 3 skyrių                                                |
| 9   | IMG_3880 (dipsai)          | 50,2    | 33,98–37,64 | 3,66  | 0.72×     | rankos ant ausinių, paskui užtemsta                         |

Kadrus 1, 2, 4 ir 6 CapCut'e geriausia sulėtinti per **Speed → Smooth slow-mo** (optical flow).

## 3. Snatch greičio kreivė (Speed → Curve → Custom)

Laikas skaičiuojamas nuo klipo pradžios:

- 0–2,2 s **0.9×** (pakėlimas)
- 2,2–2,55 s nuleisk iki **0.38×**
- 2,55–3,66 s **0.38×** (sulėtintas apsisukimas po štanga)
- **3,66 s = dainos „drop“ (30,31 s montaže) = pagavimas.** Čia: baltas blyksnis 1–2 kadrus, kameros drebėjimas ~0,3 s, juodos juostos atsiveria.
- 3,66–7,33 s ~**0.45–0.5×** (laikai štangą virš galvos)

## 4. Perėjimai (judesio taisyklės: keyframe'ai, ne CapCut perėjimų efektai)

Visi klipai per visą trukmę **Scale 122 %**, kad slenkant nesimatytų kraštų.

**KAIRĖN** (kirpimai ties 6,50 · 10,16 · 13,82 · 19,32 · 22,99 · 26,65):

- Išeinantis klipas: keyframe'as `Position X 0` likus 0,3 s iki kirpimo, keyframe'as `X −110` ties kirpimu, kreivė **Ease in**.
- Įeinantis klipas: keyframe'as `X +110` ties kirpimu, keyframe'as `X 0` po 0,3 s, kreivė **Ease out**.
- Abiejose pusėse tas pats atstumas ir ta pati trukmė, todėl judesys „perneša“ akį per kirpimą.

**PRIARTINIMAS** (2,83 intro → boksas ir 15,66 sulėtintas boksas → pritūpimai):

- Išeinantis klipas: Scale 128 % → 150 % per paskutines 0,3 s, **Ease in**.
- Įeinantis klipas: Scale 100 % → 122 % per pirmas 0,3 s, **Ease out**. Abiejose pusėse kadras **didėja**, niekada nemažėja.

**AUKŠTYN** (33,98 snatch → paskutinis kadras):

- Išeinantis klipas: `Position Y 0 → −110` per paskutines 0,3 s, Ease in.
- Įeinantis klipas: `Y +110 → 0` per pirmas 0,3 s, Ease out.

**Klipo viduryje:** lėtas priartinimas nuo 122 % iki 130 % (linear). Jokio „kvėpavimo“ ar siūbavimo, kad kadras niekada nestovėtų vietoje.

## 5. Tekstai (Text → šriftas Oswald Bold arba Bebas Neue)

Auksinė #C8A96A, raudona #C8283D. Užpildytos raidės ir tik kontūrai (Stroke) pakaitomis. Animacija In: „Wipe up“ arba „Blur in“ (~0,4 s).

| Montaže               | Tekstas                              | Stilius                      |
| --------------------- | ------------------------------------ | ---------------------------- |
| 2,83                  | **LOCK** / IN.                       | auksinis užpildas / kontūras |
| 6,50                  | **DISCI** / PLINE                    |                              |
| 10,16                 | over                                 | mažos raidės, retinti tarpai |
| 12,00                 | **MOTI** / VATION.                   |                              |
| 15,66                 | **F\*CK** / LIMITS.                  | raudona                      |
| 19,32                 | when it hurts,                       | mažos raidės                 |
| 22,99                 | one more rep.                        | mažos raidės                 |
| 28,48 / 29,40 / 30,31 | **NEVER** / GIVE / **UP.**           | UP. tiksliai ties „drop“     |
| 34,08                 | **NEVER LET** / THE DREAM / **DIE.** | DIE. raudona                 |

## 6. Prieš eksportą (EDITS patikra)

- [ ] Pirma sekundė: valdymo centras su dainos kortele aiškus net be garso.
- [ ] Kas 2–4 s kažkas keičiasi (kirpimas, tekstas ar kameros judesys).
- [ ] Tekstai tarp 288 ir 1248 px nuo viršaus, toliau nuo dešinės TikTok mygtukų juostos.
- [ ] Garsas apie −14 LUFS, be papildomų perėjimų garsų.
- [ ] Eksportas: 1080×1920, 30 (arba 60) fps, H.264, Bitrate „Higher“.
- [ ] Projekto su asmeniniais kadrais nesinchronizuok į CapCut debesį, jei nenori (debesyje įkeltam turiniui taikoma ByteDance licencija).
