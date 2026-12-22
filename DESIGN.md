# Sistema visivo del sito: fotoromanzo

Lo stile completo vale per video, copertine e sito ed è in Obsidian: `04-areas/divulgazione/brand/design.md`. Qui c'è solo ciò che serve per toccare il sito.

## Regole

- **Bianco parla l'AI, rosso parla Domenico.** Le parole dell'AI stanno nella nuvola bianca (`.nuvola`), quelle di Domenico nel rosso pieno (`.rosso`, `.didascalia`). Mai il contrario.
- **Tre colori**: `--rosso #e4002b`, `--nero #0c0a0b`, `--bianco #ffffff`. Un test blocca gli altri.
- **Un carattere**: Archivo. Largo e pesante (125, 850) per i titoli, normale per il testo, stretto (92) nella nuvola. Licenza in `site/fonts/OFL.txt`.
- **Foto vere** di Domenico, mai generate. Ogni foto è una vignetta ad angoli vivi, separata dalle altre da un taglio bianco (`--taglio`).
- Niente retino, cuori, font da fumetto, ombre, sfumature o animazioni.

## Cambiare i testi e i video

Tutto è in `site/index.html`, in quattro strisce commentate: apertura, video, chi sono, invito. Per un video nuovo si cambiano indirizzo, foto in `site/img/` e titolo; una foto nuova va aggiunta anche a `PUBLIC_FILES` in `tests/test_pages_artifact.py`. La pagina non ha script propri.

Le foto attuali sono fotogrammi dei Reel pubblici: si sostituiscono con scatti originali quando ci sono.

## Prima di pubblicare

`python3 -m unittest discover -s tests -v`, poi guardare la pagina a 320, 390, 768 e 1440 px. Ogni push su `main` va online da solo.
