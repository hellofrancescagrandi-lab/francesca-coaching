# Guida alla Gestione del Blog — www.francescagrandi.it

Questa guida spiega come pubblicare nuovi articoli nel tuo blog in modo semplice, veloce e completamente gratuito, senza dipendere da CMS a pagamento o abbonamenti esterni.

---

## Opzione 1: Il metodo più comodo (tramite l'assistente)
Puoi semplicemente incollare il testo della tua riflessione, bozza o articolo direttamente qui in chat e dirmi:
> *"Pubblica questo nuovo articolo sul blog nella categoria 'Blocchi mentali e overthinking'..."*

L'assistente creerà il file Markdown, imposterà i meta tag SEO (titolo, descrizione, Schema.org, Open Graph), genererà l'indice, collegherà le immagini, aggiornerà la sitemap e pubblicherà tutto online su GitHub Pages.

---

## Opzione 2: Gestione autonoma in 3 semplici passaggi

Tutti gli articoli si trovano nella cartella:
```
blog/posts/
```

### 1. Crea un nuovo file `.md`
Crea un file di testo con estensione `.md` (Markdown) all'interno di `blog/posts/`.  
Il nome del file dovrebbe essere il "permallink" dell'articolo, tutto in minuscolo e con trattini (es. `gestire-ansia-da-prestazione.md`).

### 2. Inserisci l'intestazione (Frontmatter) e il testo
All'inizio del file inserisci le informazioni dell'articolo racchiuse tra tre trattini `---`:

```markdown
---
title: "Titolo completo dell'articolo (H1)"
slug: "gestire-ansia-da-prestazione"
date: "2026-12-05"
category: "Blocchi mentali e overthinking"
description: "Breve sintesi dell'articolo per Google e per l'anteprima nella scheda del blog (1-2 frasi chiare)."
lead: "Paragrafo iniziale in evidenza che aggancia subito il lettore e sintetizza il tema trattato."
keywords: "ansia, blocchi mentali, overthinking, gestione emozioni"
read_time: "5 min di lettura"
# image: "immagine.jpg" (opzionale: se omesso, l'articolo e la scheda adottano un layout editoriale puramente testuale)
---

Qui comincia il testo vero e proprio dell'articolo...

## Sottotitolo H2: Il punto centrale
Puoi scrivere liberamente usando i paragrafi normali.

### Sottotitolo H3: Un approfondimento pratico
- Primo punto dell'elenco
- Secondo punto dell'elenco

> **Consiglio pratico:** I riquadri di evidenziazione si creano con il simbolo ">".
```

#### Le 6 Categorie consentite (scrivi esattamente una di queste):
1. `Blocchi mentali e overthinking`
2. `Perfezionismo e paura di sbagliare`
3. `Autostima e fiducia in se stessi`
4. `Cambiamento di vita e insoddisfazione personale`
5. `Procrastinazione, motivazione e disciplina`
6. `Consapevolezza personale e gestione delle emozioni`

### 3. Aggiorna il blog
Apri il terminale nella cartella del sito ed esegui un solo comando:
```bash
python3 build-blog.py
```
In una frazione di secondo il generatore:
1. Crea la pagina dell'articolo (`blog/gestire-ansia-da-prestazione.html`) con layout elegante, TOC automatico, Schema.org, meta tag SEO, box autore e CTA Metodo Grandi.
2. Inserisce automaticamente l'articolo nella griglia di `blog.html` (e `blog/index.html`).
3. Aggiorna `sitemap.xml` per la corretta indicizzazione su Google.

Infine, invia le modifiche online:
```bash
git add -A
git commit -m "Aggiunto nuovo articolo: Titolo"
git push origin main
```

---

## Caratteristiche automatiche di ogni articolo
Non devi preoccuparti di aggiungere manualmente codice complesso o banner, perché il generatore applica in automatico:
* **Codice Google Analytics (GA4)** per monitorare lettori e conversioni.
* **Dati strutturati Schema.org** (`Article` e `BreadcrumbList`) per la massima visibilità nei risultati di ricerca Google.
* **Indice interattivo (TOC)** che permette al lettore di saltare direttamente ai capitoli dell'articolo.
* **Box "Il mio approccio di Mental Coaching"** con presentazione professionale.
* **Box di Conversione Metodo Grandi** con la CTA ufficiale e i collegamenti diretti alla richiesta della call gratuita di 30 minuti e a WhatsApp.
* **Sezione Articoli Correlati** per mantenere vivo l'interesse del lettore.
