# Propagace Záznamníku

Samostatné propagační materiály pro [zaznamnik.manena.info](https://zaznamnik.manena.info/). Obě videa jsou k přehrání a stažení na [zaznamnik.manena.info/propagace/](https://zaznamnik.manena.info/propagace/). Původní aplikace a návod zůstávají nezměněné.

## Hotová videa

Obě verze mají 74 sekund, 30 fps, obraz H.264, stereo zvuk AAC a stejný hudební doprovod.

- [Video na šířku – 1280 × 720 (16:9)](https://zaznamnik.manena.info/propagace/#video-sirka)
- [Video na výšku pro Shorts – 1080 × 1920 (9:16)](https://zaznamnik.manena.info/propagace/#video-vyska)

## Zdrojové soubory

- `zdroje/paint.py` – animace na šířku.
- `zdroje/vertical.py` – samostatné rozložení animace na výšku.
- `zdroje/maket.py` – kreslení stylizované makety webu, včetně tlačítka Kupte mi kafe.
- `zdroje/stylized-page.png` – vygenerovaná maketa (obnoví ji `maket.py`).
- `zdroje/hudba.m4a` – původně vytvořený instrumentální doprovod ve finálním mixu, společný oběma videím.
- `zdroje/fonty/` – písmo Inter včetně licence SIL Open Font License.
- `zdroje/build.py` – generování obou formátů a spojení s hudebním doprovodem.

Animace vznikají programově v Pythonu (Pillow); snímky se kódují v FFmpegu. Nepoužívají skutečné snímky webu ani externí služby při generování obrazu. Hudba byla vygenerována samostatně pomocí OpenAI Sound, její hotová stopa je součástí zdrojů. Není zapotřebí ji znovu generovat.

## Opětovné vytvoření videí

Vyžaduje Python 3, FFmpeg (včetně enkodéru libx264) a Pillow. Spouštějte z adresáře `propagace/`:

```sh
python -m pip install -r zdroje/requirements.txt
python zdroje/build.py
```

Nové výstupy se uloží do `build/` (ignorováno Gitem). Hotová videa v `video/` zůstávají nedotčena. Pro jiný výstupní adresář použijte `python zdroje/build.py cesta`.

Náhledy jednotlivých scén:

```sh
python zdroje/maket.py
python zdroje/paint.py preview
python zdroje/vertical.py preview
```

Při změnách funkcí upravte text, časování a grafiku v příslušném skriptu. Při změně délky videa je potřeba odpovídajícím způsobem upravit i hudební stopu. Výstup se může binárně lišit v závislosti na verzi FFmpegu, Pillow a platformě.

## Zveřejnění aktualizovaných videí

Po schválení nových výstupů je zkopírujte do `video/` a spusťte z adresáře `propagace/`:

```sh
python zdroje/publish.py
```

Skript synchronizuje obě MP4 a jejich náhledy do `../public/propagace/`. Verze v `video/` a ve veřejné části musí být totožné; Git ukládá shodné soubory jako tentýž blob. Při změnách v `public/` zvyšte verzi cache v `public/sw.js` podle pravidel repozitáře.
