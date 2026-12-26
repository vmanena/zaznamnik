# Propagace Záznamníku

Samostatné propagační materiály pro [zaznamnik.manena.info](https://zaznamnik.manena.info/). Nejsou součástí webové aplikace ani jejího návodu v adresáři `public/`.

## Hotová videa

Obě verze mají 74 sekund, 30 fps, obraz H.264, stereo zvuk AAC a stejný hudební doprovod.

- [Video na šířku – 1280 × 720 (16:9)](https://raw.githubusercontent.com/vmanena/zaznamnik/main/propagace/video/Zaznamnik-jak-nahrat-prednasku-s-hudbou.mp4)
- [Video na výšku pro Shorts – 1080 × 1920 (9:16)](https://raw.githubusercontent.com/vmanena/zaznamnik/main/propagace/video/Zaznamnik-jak-nahrat-prednasku-Shorts-s-hudbou.mp4)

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
