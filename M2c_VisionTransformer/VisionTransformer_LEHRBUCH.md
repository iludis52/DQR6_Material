# Vision Transformer Schritt für Schritt

**Begleittext zur App „TransformerVision“ und zum Jupyter-Notebook**

Dieser Text erklärt, *warum* das Modell so gebaut ist, wie die App es zeigt. Die App zeigt, *was* passiert. Wer beides zusammen liest, öffnet in der App die Station und den Reiter, den das jeweilige Kapitel nennt.

**Voraussetzung:** Sie kennen den Sprach-Transformer (GPT-artig, etwa das GuppyLM aus dem Vorgängerkurs): Token-Embedding, Self-Attention mit Query, Key und Value, kausale Maske, Feed-Forward-Netz, Residualverbindungen, Next-Token-Vorhersage. Dieser Text knüpft an dieses Wissen an. Jedes Kapitel endet deshalb mit einem Vergleich: **Wie im Sprachmodell** und **Anders als im Sprachmodell**.

**Aufbau jedes Stationskapitels:**

1. **Gegenstand:** Was diese Station behandelt und wo sie im Modell liegt.
2. **Ein Abschnitt je Reiter** in der Reihenfolge der App.
3. **Vergleich mit dem Sprach-Transformer.**

---

## Inhalt

- [0 Überblick](#0-überblick)
- [0.1 Die Oberfläche der App](#01-die-oberfläche-der-app)
- [1 Daten](#1-daten)
- [2 Bild → Patches](#2-bild--patches)
- [3 Patch-Embedding](#3-patch-embedding)
- [4 CLS + Position](#4-cls--position)
- [5 Attention](#5-attention)
- [6 LayerNorm · FFN · Residual](#6-layernorm--ffn--residual)
- [7 Kopf und Verlust](#7-kopf-und-verlust)
- [8 Rückwärts · Update](#8-rückwärts--update)
- [9 Training](#9-training)
- [10 Prüfen](#10-prüfen)
- [Anhang A Parameter zählen](#anhang-a-parameter-zählen)
- [Anhang B Vereinfachungen gegenüber dem Original-ViT](#anhang-b-vereinfachungen-gegenüber-dem-original-vit)
- [Anhang C Notation und Glossar](#anhang-c-notation-und-glossar)

---

## 0 Überblick

### Die Aufgabe

Das Modell erhält ein Graustufenbild von 28 × 28 Pixeln und nennt eine von zehn Kleidungsklassen. Ein Sprach-Transformer löst eine andere Aufgabe: Er sagt zu jeder Position das nächste Token voraus. Die Bausteine dazwischen sind fast dieselben. Der Vision Transformer (ViT) übersetzt deshalb zuerst das Bild in eine Folge von Vektoren, also in die Form, die ein Transformer verarbeitet. Danach rechnet er wie ein Sprachmodell.

### Der Weg eines Bilds durch das Modell

```mermaid
flowchart LR
    A["Bild<br/>(B, 1, 28, 28)"] -->|"zerlegen<br/>Station 2"| B["Patches<br/>(B, 49, 16)"]
    B -->|"Linear 16→128<br/>Station 3"| C["Patch-Vektoren<br/>(B, 49, 128)"]
    C -->|"[CLS] davor,<br/>+ Position<br/>Station 4"| D["Sequenz<br/>(B, 50, 128)"]
    D --> E["4 × Block<br/>Attention + FFN<br/>Stationen 5–6"]
    E -->|"LayerNorm,<br/>Zeile 0"| F["[CLS]-Vektor<br/>(B, 128)"]
    F -->|"Linear 128→10<br/>Station 7"| G["Logits<br/>(B, 10)"]
    G -->|"Kreuzentropie"| H["Verlust<br/>(Skalar)"]
```

Stationen 1–7 beschreiben diesen Vorwärtsweg. Stationen 8–10 beschreiben das Lernen: Gradient, Gewichtsänderung, Trainingsverlauf, Prüfung.

### Die Konfiguration

| Größe | Wert | Bedeutung |
|---|---|---|
| `image_size` | 28 | Bildkante in Pixeln |
| `in_channels` | 1 | Graustufen, ein Kanal |
| `patch_size` | 4 | Kantenlänge eines Patches |
| `d_model` | 128 | Breite jedes Vektors im Modell |
| `n_layers` | 4 | Zahl der Transformer-Blöcke |
| `n_heads` | 4 | Attention-Köpfe je Block |
| `ffn_hidden` | 512 | Breite der FFN-Zwischenschicht |
| `n_classes` | 10 | Zahl der Klassen |
| `dropout` | 0,1 | Anteil zufällig genullter Werte im Training |

Daraus folgen:

$$
N = \left(\tfrac{28}{4}\right)^2 = 49 \text{ Patches},\qquad
T = N + 1 = 50 \text{ Positionen},\qquad
d_h = \tfrac{128}{4} = 32 \text{ je Kopf},\qquad
P = 4\cdot 4 = 16 \text{ Pixel je Patch}.
$$

Das Modell hat **803.338** Parameter (Aufschlüsselung in [Anhang A](#anhang-a-parameter-zählen)).

### Sprach-Transformer und Vision Transformer im Vergleich

Die Tabelle ist die Landkarte dieses Texts. Jede Zeile wird in einem der folgenden Kapitel begründet.

| Baustein | Sprach-Transformer (GPT) | Vision Transformer (dieses Modell) | Kapitel |
|---|---|---|---|
| Eingabeeinheit | Token (Wortteil) | Patch (4 × 4 Pixel) | 2 |
| Vom Eingang zum Vektor | Nachschlagen einer Zeile in der Embedding-Tabelle | lineare Abbildung der 16 Pixelwerte | 3 |
| Menge möglicher Eingaben | endliches Vokabular | unendlich viele Pixelkombinationen | 3 |
| Sequenzlänge | variabel, bis zur Kontextlänge | fest: 50 | 2, 4 |
| Sonderposition | keine (GPT) bzw. [CLS] (BERT) | [CLS] an Position 0 | 4 |
| Position | gelerntes oder festes Positions-Embedding, 1D | gelerntes Positions-Embedding, 1D über ein 2D-Raster | 4 |
| Attention-Maske | kausal: nur nach links | keine: alle sehen alle | 5 |
| Block | Pre-Norm, Attention + FFN, Residual | identisch | 5, 6 |
| Ausgabe | Logits über das Vokabular an **jeder** Position | Logits über 10 Klassen nur an **Position 0** | 7 |
| Verlust | Kreuzentropie, gemittelt über alle Positionen | Kreuzentropie, eine pro Bild | 7 |
| Optimierung | AdamW, Warm-up, Kosinus, Clipping | identisch | 8, 9 |

Die Faustregel: **Eingang und Ausgang unterscheiden sich, die Mitte ist gleich.**

---

## 0.1 Die Oberfläche der App

Die App ist eine Lernumgebung, kein Werkzeug. Ihr Aufbau folgt drei Entscheidungen.

**Eine Station je Rechenschritt.** Die Prozessleiste oben ordnet die zehn Stationen in zwei Gruppen: den Vorwärtsweg (1–7) und das Lernen (8–10). Unter den Stationen 1–7 steht die Tensorform am Ausgang. So bleibt sichtbar, wie sich die Form von `(B, 1, 28, 28)` zu `(B, 10)` ändert.

**Ein Probebild für alle Stationen.** Jede Station zeigt dieselbe Rechnung für dasselbe Bild. Wechseln Sie das Probebild in der Fußleiste oder per Klick auf ein Bild, ändern sich alle Stationen. Die Rechnung läuft im Auswertungsmodus (`eval()`), also ohne Dropout. Gezeigte Zahlen sind deshalb reproduzierbar.

**Echte Zahlen statt Illustrationen.** Jede Matrix ist ein echter Tensor des aktuellen Modells. Wo die App eine Rechnung vorführt, steht in Klammern der Wert, den das Modell selbst berechnet hat („Modell: …“). Beide Werte müssen übereinstimmen. Diese Kontrolle zeigt: Die Formel im Text ist die Rechnung im Modell.

Weitere Elemente:

- **Codespalte:** zeigt die Notebook-Zelle zur Station und hebt die Zeilen zum aktiven Reiter hervor. Sie verbindet Bild und Code.
- **Fußleiste:** startet, pausiert und setzt das Training zurück. Das Training läuft in Hintergrundprozessen (Web Workers), damit die Oberfläche bedienbar bleibt.
- **Gemeinsame Auswahl:** Block, Kopf und Position gelten in den Stationen 3–6 gemeinsam. Wer in Station 4 Position 25 wählt, sieht in Station 5 dieselbe Position.
- **Lupe 🔍:** erscheint bei Matrizen, die zu dicht für den Bildschirm sind, und zeigt sie vergrößert.

Die Bedienung im Einzelnen beschreibt `ANLEITUNG.md`.

---

## 1 Daten

### Gegenstand

Diese Station behandelt die Eingabe: welche Bilder das Modell sieht, wie sie auf drei Mengen verteilt sind und welche Zahlen ein Pixel trägt. Hier wird noch nichts gelernt. Die Entscheidungen dieser Station bestimmen trotzdem, ob das spätere Ergebnis aussagekräftig ist.

### 1.1 Reiter „Klassen“

**Was die Daten sind.** Fashion-MNIST enthält 70.000 Graustufenbilder von Kleidungsstücken in zehn Klassen. Jedes Bild hat 28 × 28 Pixel und genau ein Label, eine Zahl von 0 bis 9.

| ID | Klasse | ID | Klasse |
|---|---|---|---|
| 0 | T-Shirt/Top | 5 | Sandale |
| 1 | Hose | 6 | Hemd |
| 2 | Pullover | 7 | Sneaker |
| 3 | Kleid | 8 | Tasche |
| 4 | Mantel | 9 | Stiefelette |

**Warum Fashion-MNIST.** Der Datensatz hat Format und Größe des Ziffern-Datensatzes MNIST, ist aber schwerer. Auf MNIST erreichen schon einfache Modelle fast 100 %. Dort ließe sich kaum zeigen, was ein Modell verwechselt. In Fashion-MNIST sind einige Klassen echte Verwandte: Hemd, T-Shirt, Pullover und Mantel teilen Umriss und Ärmel. Station 10 macht diese Verwechslungen in der Konfusionsmatrix sichtbar.

**Warum das Label eine Zahl ist.** Das Modell gibt am Ende zehn Zahlen aus, eine je Klasse. Das Label wählt aus, welche davon groß sein soll. Die Reihenfolge der Klassen ist willkürlich. Für das Modell sind 5 (Sandale) und 6 (Hemd) nicht „benachbart“. Deshalb ist die Aufgabe eine Klassifikation und keine Regression.

**Wie im Sprachmodell:** Auch dort ist das Ziel eine Klassen-ID, nämlich die Nummer des nächsten Tokens. Das Vokabular eines Sprachmodells umfasst zehntausende „Klassen“, hier sind es zehn.

### 1.2 Reiter „Aufteilung“

**Drei Mengen, drei Rollen.**

```mermaid
flowchart LR
    T["Training<br/>2000 Bilder"] -->|"Gradient, Update"| M["Gewichte"]
    V["Validierung<br/>200 Bilder"] -->|"nach jeder Epoche messen,<br/>besten Stand wählen"| S["gewählter Stand"]
    M --> S
    S -->|"einmal, ganz am Ende"| E["Test<br/>400 Bilder"]
```

- **Training** verändert die Gewichte. Nur diese Bilder erzeugen Gradienten.
- **Validierung** verändert keine Gewichte, trifft aber eine Entscheidung: welcher Trainingsstand der beste ist.
- **Test** trifft keine Entscheidung. Er misst nur, wie gut der gewählte Stand auf unbekannten Bildern ist.

**Warum drei und nicht zwei Mengen.** Jede Entscheidung, die eine Menge beeinflusst, macht ihr Ergebnis optimistisch. Die Validierungsquote des gewählten Stands ist ein Maximum über 15 Messungen und damit zu gut. Ein unabhängiges Urteil liefert nur eine Menge, die an keiner Entscheidung beteiligt war. Kapitel 10 greift das auf.

**Warum dieselbe Klassenverteilung.** Der Split zieht aus jeder Klasse getrennt (stratifiziert). Jede Menge enthält daher alle zehn Klassen zu gleichen Anteilen. Sonst könnte die Validierung eine Klasse über- oder unterbewerten.

**Warum kein Bild doppelt.** Ein Bild in Training und Validierung würde die Validierung zur Gedächtnisprüfung machen. Das Notebook prüft deshalb mit `assert`, dass die Mengen disjunkt sind.

**App und Notebook.** Das Notebook nutzt 55.000 Trainings-, 5.000 Validierungs- und 10.000 Testbilder. Die App nutzt 200 / 20 / 40 Bilder je Klasse, damit das Training im Browser in Minuten läuft. Die kleinere Datenmenge senkt die erreichbare Genauigkeit und lässt Überanpassung früher sichtbar werden. Das ist für die Lehre ein Vorteil.

**Warum gemischt wird.** Die Trainingsbilder liegen nach Klasse sortiert vor. Ohne Mischen enthielte ein Batch nur eine Klasse. Der Gradient würde das Modell dann Schritt für Schritt zu dieser einen Klasse ziehen und beim nächsten Klassenblock wieder weg. `shuffle=True` mischt deshalb in jeder Epoche neu.

### 1.3 Reiter „Pixelwerte“

**Drei Darstellungen desselben Pixels.** Ein Pixel liegt als Ganzzahl von 0 bis 255 vor. Die Vorverarbeitung rechnet in zwei Schritten:

$$
x_{\text{roh}} \in \{0,\dots,255\}
\;\xrightarrow{\;\div 255\;}\;
x \in [0, 1]
\;\xrightarrow{\;(x - 0{,}5)/0{,}5\;}\;
x' \in [-1, 1].
$$

**Warum um null zentrieren.** Die erste Schicht des Modells rechnet $W x + b$. Sind alle Eingaben positiv, haben die Gradienten aller Gewichte einer Zeile dasselbe Vorzeichen wie der Fehler. Die Gewichte können sich dann nur gemeinsam nach oben oder unten bewegen. Werte um null erlauben unabhängige Richtungen und beschleunigen das Lernen.

**Warum feste Konstanten.** Die Werte 0,5 und 0,5 sind gesetzt, nicht aus den Daten geschätzt. Das hält die Vorverarbeitung einfach und gleich für alle drei Mengen. Würde man Mittelwert und Streuung schätzen, dürfte man das nur auf den Trainingsdaten tun. Sonst flösse Information aus Validierung und Test ins Modell.

**Folge für den Hintergrund.** Der schwarze Hintergrund wird zu $-1$, nicht zu $0$. „Leer“ ist für das Modell also ein kräftiges Signal. Das hat eine Folge in Station 3: Alle reinen Hintergrund-Patches ergeben denselben Vektor $W\cdot(-\mathbf{1}) + b$.

**Wie im Sprachmodell:** Ein Sprachmodell braucht keine solche Normierung. Seine Eingabe ist eine Token-ID, also ein Index und kein Messwert. Diesen Unterschied vertieft Kapitel 3.

---

## 2 Bild → Patches

### Gegenstand

Ein Transformer verarbeitet eine Folge von Vektoren. Ein Bild ist aber ein zweidimensionales Raster. Diese Station zerlegt das Raster in 49 Quadrate zu je 4 × 4 Pixeln und legt jedes Quadrat als Zeile mit 16 Zahlen ab. Aus `(B, 1, 28, 28)` wird `(B, 49, 16)`. Die Operation hat keine Parameter: Sie sortiert Zahlen nur um.

### 2.1 Reiter „Animation“

**Was passiert.** Jedes der 784 Pixel wandert an genau einen Platz in einer Tabelle mit 49 Zeilen und 16 Spalten. $49 \cdot 16 = 784$: Kein Pixel geht verloren, keines kommt hinzu.

**Warum Patches statt einzelner Pixel.** Ein Transformer vergleicht in der Attention jede Position mit jeder. Der Aufwand wächst mit dem Quadrat der Sequenzlänge $T$:

| Patchgröße | Patches $N$ | Scores je Kopf ($T^2$, mit [CLS]) | Pixel je Patch |
|---|---|---|---|
| 1 (jedes Pixel) | 784 | 616.225 | 1 |
| 2 | 196 | 38.809 | 4 |
| **4** | **49** | **2.500** | **16** |
| 7 | 16 | 289 | 49 |
| 14 | 4 | 25 | 196 |

Kleine Patches liefern feine Details, aber lange Sequenzen. Große Patches liefern kurze Sequenzen, aber jeder Patch muss viel Bild in einem Vektor zusammenfassen. Patchgröße 4 liegt dazwischen. Außerdem teilt 4 die Bildkante 28 ohne Rest.

**Wie im Sprachmodell:** Die Patchgröße entspricht der Wahl des Tokenizers. Zeichen-Tokens ergeben lange Sequenzen mit wenig Inhalt je Token. Wort-Tokens ergeben kurze Sequenzen mit viel Inhalt je Token. Moderne Tokenizer (BPE) wählen dazwischen, genau wie Patchgröße 4.

**Anders als im Sprachmodell:** Ein Tokenizer zerlegt nach Inhalt: Häufige Wörter werden ein Token, seltene mehrere. Die Patch-Zerlegung ist starr: Jeder Patch ist gleich groß, egal ob er Hintergrund oder ein Detail zeigt.

### 2.2 Reiter „Zuordnung“

**Die Regel.** Ein Pixel in Zeile $z$ und Spalte $s$ (beide 0 … 27) landet in

$$
\text{Patch } n = \left\lfloor \tfrac{z}{4} \right\rfloor \cdot 7 + \left\lfloor \tfrac{s}{4} \right\rfloor,
\qquad
\text{Stelle } j = (z \bmod 4)\cdot 4 + (s \bmod 4).
$$

Die ganzzahlige Division sagt, in welchem Patch das Pixel liegt. Der Rest sagt, wo es innerhalb des Patches liegt. Beide Nummerierungen laufen zeilenweise von links oben: die Patches im 7 × 7-Raster, die Stellen im 4 × 4-Patch.

<svg width="560" height="250" viewBox="0 0 560 250" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11">
<rect x="10" y="20" width="210" height="210" fill="#f4f6f8" stroke="#555"/>
<g stroke="#999" stroke-width="1">
<line x1="40" y1="20" x2="40" y2="230"/><line x1="70" y1="20" x2="70" y2="230"/><line x1="100" y1="20" x2="100" y2="230"/><line x1="130" y1="20" x2="130" y2="230"/><line x1="160" y1="20" x2="160" y2="230"/><line x1="190" y1="20" x2="190" y2="230"/>
<line x1="10" y1="50" x2="220" y2="50"/><line x1="10" y1="80" x2="220" y2="80"/><line x1="10" y1="110" x2="220" y2="110"/><line x1="10" y1="140" x2="220" y2="140"/><line x1="10" y1="170" x2="220" y2="170"/><line x1="10" y1="200" x2="220" y2="200"/>
</g>
<text x="25" y="39" text-anchor="middle">0</text><text x="55" y="39" text-anchor="middle">1</text><text x="85" y="39" text-anchor="middle">2</text><text x="205" y="39" text-anchor="middle">6</text>
<text x="25" y="69" text-anchor="middle">7</text><text x="55" y="69" text-anchor="middle">8</text>
<rect x="100" y="110" width="30" height="30" fill="#f0a040" stroke="#c06000" stroke-width="2"/>
<text x="115" y="129" text-anchor="middle" font-weight="bold">24</text>
<text x="205" y="219" text-anchor="middle">48</text>
<text x="115" y="14" text-anchor="middle">Bild: 7 × 7 Patches</text>
<line x1="132" y1="125" x2="300" y2="80" stroke="#c06000" stroke-dasharray="4 3"/>
<line x1="132" y1="138" x2="300" y2="200" stroke="#c06000" stroke-dasharray="4 3"/>
<rect x="300" y="80" width="120" height="120" fill="#fde8cc" stroke="#c06000" stroke-width="2"/>
<g stroke="#c06000" stroke-width="0.8"><line x1="330" y1="80" x2="330" y2="200"/><line x1="360" y1="80" x2="360" y2="200"/><line x1="390" y1="80" x2="390" y2="200"/><line x1="300" y1="110" x2="420" y2="110"/><line x1="300" y1="140" x2="420" y2="140"/><line x1="300" y1="170" x2="420" y2="170"/></g>
<text x="315" y="99" text-anchor="middle">0</text><text x="345" y="99" text-anchor="middle">1</text><text x="375" y="99" text-anchor="middle">2</text><text x="405" y="99" text-anchor="middle">3</text>
<text x="315" y="129" text-anchor="middle">4</text><text x="345" y="129" text-anchor="middle">5</text><text x="375" y="129" text-anchor="middle">6</text><text x="405" y="129" text-anchor="middle">7</text>
<text x="315" y="159" text-anchor="middle">8</text><text x="345" y="159" text-anchor="middle">9</text><text x="375" y="159" text-anchor="middle">10</text><text x="405" y="159" text-anchor="middle">11</text>
<text x="315" y="189" text-anchor="middle">12</text><text x="345" y="189" text-anchor="middle">13</text><text x="375" y="189" text-anchor="middle">14</text><text x="405" y="189" text-anchor="middle">15</text>
<text x="360" y="72" text-anchor="middle">Patch 24: 16 Stellen</text>
<text x="430" y="130">→ Zeile 24 der</text><text x="430" y="145">Patchsequenz</text><text x="430" y="160">(49 × 16)</text>
</svg>

*Beispiel:* Pixel $(z, s) = (13, 18)$ liegt in Patch $3\cdot 7 + 4 = 25$, an Stelle $1\cdot 4 + 2 = 6$.

**Warum das wichtig ist.** Nach der Zerlegung ist die Nachbarschaft im Bild nur noch teilweise sichtbar. Pixel innerhalb eines Patches bleiben beisammen, in einer Zeile. Benachbarte Patches liegen dagegen in der Sequenz manchmal weit auseinander: Patch 3 und Patch 10 berühren sich im Bild (übereinander), stehen in der Folge aber 7 Plätze getrennt. Das Modell muss diese Nachbarschaft über das Positions-Embedding lernen (Kapitel 4).

### 2.3 Reiter „reshape · permute“

**Die drei Befehle.** Das Notebook zerlegt ohne Schleife:

```python
x = bilder.reshape(B, C, H//p, p, W//p, p)   # (B, 1, 7, 4, 7, 4)
x = x.permute(0, 2, 4, 1, 3, 5)              # (B, 7, 7, 1, 4, 4)
x = x.reshape(B, 49, 16)                     # (B, 49, 16)
```

**Was `reshape` tut.** `reshape` ändert, wie ein Index gelesen wird, nicht die Reihenfolge der Zahlen im Speicher. Aus Zeile $z$ werden zwei Indizes: Rasterzeile $\lfloor z/4 \rfloor$ und Patchzeile $z \bmod 4$. Es gilt $z = 4\cdot\text{Rasterzeile} + \text{Patchzeile}$. Dasselbe gilt für die Spalte.

**Was `permute` tut.** `permute` vertauscht Achsen. Danach stehen die beiden Patch-Adressen (Rasterzeile, Rasterspalte) vorn und die Lage im Patch (Kanal, Patchzeile, Patchspalte) hinten. Erst diese Reihenfolge erlaubt das letzte `reshape`: Es fasst die beiden vorderen Achsen zur Patchnummer und die drei hinteren zur Stelle zusammen.

**Warum ein `reshape` allein nicht genügt.** Ein direktes `reshape(B, 49, 16)` des Bilds würde einfach je 16 aufeinanderfolgende Pixel zusammenfassen, also Streifen aus einer Bildzeile statt Quadrate. Das Ergebnis hätte die richtige Form, aber den falschen Inhalt. Formfehler meldet PyTorch, Bedeutungsfehler nicht. Diesen Unterschied zeigt der Reiter farbig: Jede Farbe steht für eine Bedeutung, und die Farben müssen in der gewünschten Reihenfolge stehen, bevor man Achsen zusammenfasst.

**Wie im Sprachmodell:** Dieselbe Technik steckt in der Attention jedes Transformers. Dort teilt `reshape` die 128 Komponenten in 4 Köpfe zu 32, und `permute` holt die Kopfachse nach vorn (Kapitel 5.1). Wer diese Station versteht, versteht auch die Kopfaufteilung.

---

## 3 Patch-Embedding

### Gegenstand

Jeder Patch ist jetzt eine Zeile mit 16 Pixelwerten. Diese Station bildet jede Zeile linear auf einen Vektor mit 128 Komponenten ab:

$$
\mathbf{e}_n = W\,\mathbf{x}_n + \mathbf{b},
\qquad W \in \mathbb{R}^{128\times 16},\;
\mathbf{b} \in \mathbb{R}^{128},\;
n = 0,\dots,48.
$$

Aus `(B, 49, 16)` wird `(B, 49, 128)`. Hier beginnt das Lernen: $W$ und $\mathbf{b}$ sind die ersten 2.176 Parameter des Modells.

### 3.1 Reiter „Projektion“

**Was eine Komponente ist.** Komponente $j$ des Ausgangs ist ein Skalarprodukt:

$$
e_{n,j} = \sum_{k=0}^{15} W_{j,k}\, x_{n,k} + b_j .
$$

Sie misst, wie stark der Patch dem Muster in Zeile $j$ von $W$ ähnelt. Die App rechnet diese Summe beim Überfahren einer Komponente vor.

**Warum genau 128.** Die Zahl 128 ist keine Eigenschaft des Patches, sondern des Modells: `d_model`. Jeder Vektor im ganzen Modell hat diese Breite: nach dem Embedding, in jedem Block, am [CLS]-Ausgang. Der Grund ist die Residualverbindung (Kapitel 6). Sie addiert in jedem Block das Ergebnis zur Eingabe, $x + f(x)$, und eine Addition verlangt gleiche Länge. Das Embedding hat also eine einzige Pflicht: die Eingabe auf die Breite des Residualstroms zu bringen.

**Warum aufwärts, von 16 auf 128.** Die Projektion erzeugt keine neue Information. Alle 49 Patch-Vektoren liegen in einem höchstens 16-dimensionalen (affinen) Unterraum des $\mathbb{R}^{128}$, denn $W$ hat höchstens Rang 16. Die übrigen Richtungen sind frei. Dort legen spätere Schritte etwas ab: Positions-Embedding (Kapitel 4), Ergebnisse der Attention, Ergebnisse des FFN. Die 128 Dimensionen sind also Arbeitsfläche für das ganze Modell, nicht Speicher für den Patch allein. Außerdem braucht die Attention die Breite: Vier Köpfe zu je 32 Dimensionen ergeben genau 128.

**Warum linear.** Eine lineare Abbildung ist der einfachste lernbare Übersetzer. Nichtlinearität liefern die Blöcke später (GELU im FFN, Softmax in der Attention). Eine Nichtlinearität schon hier würde die Station nicht stärker machen, nur schwerer zu deuten.

**Warum gleiche Patches gleiche Vektoren ergeben.** Alle 49 Patches verwenden dieselbe Matrix $W$ und denselben Bias $\mathbf{b}$. Zwei Patches mit identischen Pixeln ergeben deshalb identische Vektoren, egal wo sie im Bild liegen. Die App markiert solche Paare grün. Am deutlichsten zeigt es der Hintergrund: Jeder reine Hintergrund-Patch ist $\mathbf{x} = -\mathbf{1}$ und ergibt

$$
\mathbf{e}_{\text{Hintergrund}} = -W\mathbf{1} + \mathbf{b}.
$$

Das Modell kann an dieser Stelle also nicht wissen, *wo* ein Patch liegt. Das ist Absicht: Ein Ärmel soll oben links dieselben Merkmale haben wie oben rechts. Den Ort liefert Station 4 getrennt.

**Gleiche Gewichte für alle Patches entsprechen einer Faltung.** Dieselbe Rechnung lässt sich als Faltung schreiben: `Conv2d(1, 128, kernel_size=4, stride=4)`. Der Kern ist 4 × 4, der Schritt ist 4, die Fenster überlappen also nicht. Das Original-ViT implementiert das Embedding oft genau so. Das Notebook zerlegt ausdrücklich und nutzt `nn.Linear`, damit jeder Rechenschritt einzeln sichtbar bleibt.

**Wie im Sprachmodell:** Ein Sprachmodell schlägt für Token $t$ die Zeile $t$ der Embedding-Tabelle $E \in \mathbb{R}^{V\times d}$ nach. Nachschlagen ist eine lineare Abbildung eines One-hot-Vektors:

$$
\mathbf{e}_t = E^\top \mathbf{o}_t,
\qquad \mathbf{o}_t = (0,\dots,0,\underbrace{1}_{t},0,\dots,0) \in \mathbb{R}^{V}.
$$

Beide Modelle machen also dasselbe: $\text{Vektor} = \text{Matrix}\cdot\text{Eingabe}$. Beide teilen die Matrix über alle Positionen.

**Anders als im Sprachmodell:**

| | Sprach-Embedding | Patch-Embedding |
|---|---|---|
| Eingabevektor | One-hot, Länge $V$ (z. B. 50.257) | dicht, Länge 16 |
| Werte | genau eine 1, sonst 0 | 16 reelle Zahlen in $[-1, 1]$ |
| Matrixgröße | $V \times d$, groß | $16 \times d$, klein |
| Ähnliche Eingaben | „Hund“ und „Hunde“ haben unabhängige Zeilen | ähnliche Pixel ergeben ähnliche Vektoren, denn die Abbildung ist stetig |
| Bias | keiner | $\mathbf{b}$ |
| Unbekannte Eingabe | unmöglich, Vokabular ist fest | jede Pixelkombination hat einen Vektor |

Der wichtigste Unterschied: Ein Sprachmodell muss Ähnlichkeit zwischen Tokens erst lernen. Ein Patch-Embedding erbt Ähnlichkeit von den Pixeln. Zwei fast gleiche Patches liegen von Anfang an nah beieinander.

### 3.2 Reiter „Gewichtsmatrix“

**Jede Zeile ist ein Bildfilter.** Zeile $j$ von $W$ hat 16 Gewichte, eines je Pixel. Als 4 × 4 angeordnet ist sie ein kleines Bild. Der Patch wird mit diesem Bild verglichen (Skalarprodukt). Die Matrix enthält also 128 Filter.

**Was die Startwerte bedeuten.** PyTorch initialisiert `nn.Linear` gleichverteilt im Intervall

$$
\left[-\tfrac{1}{\sqrt{16}},\; +\tfrac{1}{\sqrt{16}}\right] = [-0{,}25,\; 0{,}25].
$$

Der Faktor $1/\sqrt{\text{Eingänge}}$ hält die Ausgabe ungefähr so groß wie die Eingabe: Bei 16 Summanden wächst die Streuung einer Summe mit $\sqrt{16}$, der Faktor gleicht das aus. Vor dem Training sind die Filter Rauschen.

**Was das Training daraus macht.** Mit dem Training entstehen Muster: Kanten in einer Richtung, helle Flächen, Übergänge von hell nach dunkel. Ein Faltungsnetz lernt in seiner ersten Schicht ähnliche Filter. Der ViT kommt also auf anderem Weg zu einer ähnlichen ersten Stufe. Beobachten Sie den Reiter während eines Trainingslaufs.

---

## 4 [CLS] + Position

### Gegenstand

Die 49 Patch-Vektoren beschreiben Inhalte, aber keine Orte. Diese Station ergänzt zwei Dinge: einen zusätzlichen Vektor [CLS] an Position 0, der am Ende die Klasse trägt, und zu jeder der 50 Positionen einen gelernten Ortsvektor. Aus `(B, 49, 128)` wird `(B, 50, 128)`:

$$
X^{(0)} = \operatorname{Dropout}\!\Big(\big[\,\mathbf{c};\; \mathbf{e}_0;\; \dots;\; \mathbf{e}_{48}\,\big] + P\Big),
\qquad \mathbf{c} \in \mathbb{R}^{128},\; P \in \mathbb{R}^{50\times 128}.
$$

### 4.1 Reiter „[CLS]“

**Was [CLS] ist.** [CLS] („classification“) ist ein lernbarer Vektor $\mathbf{c}$. Er enthält keine Pixel und ist für jedes Bild gleich. Das Modell stellt ihn vor die Patches.

**Warum ein eigener Vektor.** Am Ende braucht der Kopf *einen* Vektor, der das ganze Bild beschreibt. Jeder Patch-Vektor beschreibt aber zuerst seinen eigenen Ort. [CLS] gehört zu keinem Ort. In jedem Block liest er per Attention aus allen Patches (Kapitel 5) und sammelt so das Bild ein. Nach vier Blöcken liest der Kopf nur ihn (Kapitel 7).

**Die Alternative.** Statt [CLS] kann man den Mittelwert aller 49 Patch-Ausgaben nehmen („mean pooling“). Beide Wege funktionieren. [CLS] hat einen didaktischen Vorteil: Seine Attention-Zeile zeigt direkt, woher er Information holt (Kapitel 10.3).

**Warum ein Parameter, kein Bildinhalt.** `cls_token.expand(B, -1, -1)` erzeugt keine Kopien, nur Ansichten auf denselben Speicher. Im Rückwärtsschritt addieren sich deshalb die Gradienten aller Bilder eines Batchs auf diesen einen Vektor. [CLS] lernt also, was für *alle* Bilder ein guter Ausgangspunkt zum Sammeln ist.

**Warum klein initialisiert.** $\mathbf{c}$ startet mit `trunc_normal_(std=0.02)`, also nahe null. Ein großer Startwert würde die Attention zu Beginn verzerren.

**Wie im Sprachmodell:** BERT verwendet genau dieses Token. Dort steht [CLS] vor jedem Satz, und sein Ausgangsvektor dient der Satzklassifikation (z. B. Stimmung positiv/negativ). Der ViT übernimmt die Idee von BERT.

**Anders als im Sprachmodell (GPT):** GPT hat kein [CLS]. Wegen der kausalen Maske sieht nur die *letzte* Position die ganze Sequenz. Wer GPT zur Klassifikation nutzt, liest deshalb den letzten Vektor. Im ViT sieht jede Position alles (Kapitel 5). [CLS] kann deshalb vorn stehen.

### 4.2 Reiter „Positions-Embedding“

**Das Problem: Attention kennt keine Reihenfolge.** Die Attention rechnet mit Skalarprodukten zwischen allen Paaren und summiert über alle Positionen. Vertauscht man die Eingabezeilen mit einer Permutationsmatrix $\Pi$, vertauschen sich die Ausgabezeilen genauso:

$$
\operatorname{Attn}(\Pi X) = \Pi\, \operatorname{Attn}(X).
$$

Die Eigenschaft heißt *Permutations-Äquivarianz*. FFN und LayerNorm rechnen je Position und sind ebenfalls äquivariant. Ohne Ortsangabe wäre ein Bild für das Modell eine ungeordnete *Menge* von Patches. Ein Schuh mit vertauschten Patches sähe genauso aus wie ein Schuh.

**Die Lösung: zu jeder Position einen Vektor addieren.** Zeile $t$ der Matrix $P$ wird zu Position $t$ addiert, für jedes Bild dieselbe. Ein Hintergrund-Patch oben links und einer unten rechts ergeben in Station 3 denselben Vektor. Nach der Addition unterscheiden sie sich um $P_1 - P_{49}$.

**Warum addieren statt anhängen.** Anhängen (Verketten) würde die Breite ändern, z. B. auf $128 + 16$. Der Residualstrom verlangt aber überall dieselbe Breite. Addieren behält 128 bei. Es vermischt Inhalt und Ort nicht unentwirrbar: Wie Kapitel 3.1 zeigt, belegen die Patch-Vektoren höchstens 16 der 128 Richtungen. Das Training kann den Ort in die übrigen Richtungen legen.

**Warum gelernt.** Die Tabelle $P$ ist ein Parameter (50 × 128 = 6.400 Zahlen). Das Modell entscheidet selbst, welche Ortsinformation nützt.

**Die Grenze: Die Tabelle ist eindimensional.** $P$ kennt nur die Nummern 0 bis 49. Dass Patch 10 unter Patch 3 liegt, steht nirgends. Das Modell muss es aus den Daten lernen. Der Reiter zeigt das als Kosinus-Ähnlichkeit einer gewählten Zeile zu allen 49 Patch-Zeilen, angeordnet im 7 × 7-Raster:

$$
\cos(P_a, P_b) = \frac{P_a \cdot P_b}{\lVert P_a\rVert\,\lVert P_b\rVert}.
$$

Vor dem Training ist das Raster Rauschen: zufällige Vektoren in 128 Dimensionen sind fast orthogonal, $\cos \approx 0$. Nach einem langen Training ähneln sich oft benachbarte Plätze, in Zeile *und* Spalte. Dann hat das Modell das 2D-Raster aus einer 1D-Nummerierung rekonstruiert. Mit 2.000 Trainingsbildern gelingt das nur teilweise.

**Wie im Sprachmodell:** GPT-2 verwendet genau diese Technik: eine gelernte Tabelle mit einer Zeile je Position, zum Token-Embedding addiert. Auch dort gilt: Ohne Positions-Embedding wären „Hund beißt Mann“ und „Mann beißt Hund“ dasselbe.

**Anders als im Sprachmodell:**

- Die Sequenz ist im Bild **zweidimensional**, das Positions-Embedding aber eindimensional. In der Sprache passt 1D zur Struktur, im Bild nicht.
- Der Original-Transformer (2017) verwendet **feste** Sinus-Kosinus-Werte statt einer gelernten Tabelle. Das GuppyLM-Notebook verbindet beides: Es startet seine Tabelle mit Sinuswerten und lernt sie weiter. Dieses Modell startet mit Zufallswerten. Neuere Sprachmodelle verwenden **relative** Verfahren wie RoPE, die in die Attention eingreifen statt in die Eingabe. Dieses Modell bleibt beim einfachsten Verfahren.
- Die Länge ist fest: Jedes Bild hat 50 Positionen. Ein Sprachmodell muss mit verschiedenen Längen umgehen.

### 4.3 Reiter „Summe“

**Was der Reiter zeigt.** Für eine gewählte Position: Patch-Vektor (bzw. [CLS]) plus Positionszeile gleich Eingang von Block 1. Im Training folgt Dropout. Die App rechnet ohne Dropout.

**Warum Dropout gerade hier.** Dropout setzt im Training zufällig 10 % der Komponenten auf null und skaliert den Rest mit $1/0{,}9$. Das Modell kann sich so nicht auf einzelne Komponenten verlassen. Auf der Eingabe wirkt Dropout wie eine leichte Störung des Bilds und bremst Auswendiglernen.

**Das Experiment „ohne Positions-Embedding“.** Der Reiter setzt $P = 0$ und vertauscht die Patches zufällig. Die Logits ändern sich nicht. Das beweist die Äquivarianz aus 4.2 am echten Modell. [CLS] bleibt dabei an Position 0, und seine Attention summiert über alle Patches. Eine Summe hängt nicht von der Reihenfolge ihrer Summanden ab. Mit $P \neq 0$ ändern sich die Logits: Der Ort zählt.

```mermaid
flowchart LR
    subgraph mit["mit Positions-Embedding"]
        A1["Patches in<br/>Originalreihenfolge"] --> L1["Logits ℓ"]
        A2["Patches<br/>vertauscht"] --> L2["Logits ℓ' ≠ ℓ"]
    end
    subgraph ohne["ohne Positions-Embedding"]
        B1["Patches in<br/>Originalreihenfolge"] --> M1["Logits ℓ"]
        B2["Patches<br/>vertauscht"] --> M2["Logits ℓ (gleich!)"]
    end
```

---

## 5 Attention

### Gegenstand

Bis hier kennt jeder Vektor nur seinen eigenen Patch und seinen Ort. In der Attention liest jede Position aus allen anderen und mischt deren Inhalt in sich hinein. Das ist der einzige Schritt im ganzen Modell, in dem Information zwischen Positionen fließt. Die Form bleibt `(B, 50, 128)`.

Die Attention steht in jedem der vier Blöcke. Die App zeigt den Block und den Kopf, die in der gemeinsamen Auswahl eingestellt sind. Eingang ist nicht $X$ selbst, sondern die normierte Kopie $\operatorname{norm1}(X)$ (Kapitel 6.2).

Die ganze Rechnung eines Kopfs $h$ in einer Zeile:

$$
\operatorname{head}_h = \operatorname{softmax}\!\left(\frac{Q_h K_h^\top}{\sqrt{d_h}}\right) V_h,
\qquad Q_h, K_h, V_h \in \mathbb{R}^{50\times 32}.
$$

Die fünf Reiter zerlegen diese Zeile von innen nach außen.

### 5.1 Reiter „Q · K · V“

**Drei Rollen für jeden Vektor.** Aus jedem Vektor $\mathbf{x}_i$ entstehen drei:

- **Query** $\mathbf{q}_i$: Wonach sucht Position $i$?
- **Key** $\mathbf{k}_j$: Wodurch ist Position $j$ auffindbar?
- **Value** $\mathbf{v}_j$: Was gibt Position $j$ weiter, wenn sie gefunden wird?

**Warum drei getrennte Vektoren.** Ein Vektor allein müsste Frage, Merkmal und Inhalt zugleich sein. Getrennte Projektionen entkoppeln das: Ein Patch kann als Key „ich bin Kante oben“ sagen und als Value etwas ganz anderes weitergeben. Außerdem wird die Beziehung unsymmetrisch: $\mathbf{q}_i\cdot\mathbf{k}_j \neq \mathbf{q}_j\cdot\mathbf{k}_i$. Position $i$ kann $j$ beachten, ohne dass $j$ auch $i$ beachtet.

**Eine Matrix statt drei.** Das Notebook rechnet Q, K und V mit *einer* linearen Schicht `qkv`: 128 → 384. Die 384 Ausgänge werden danach nur umsortiert:

$$
\text{Spalte } c \;\mapsto\;
\Big(\underbrace{\lfloor c/128 \rfloor}_{Q,K,V},\;
\underbrace{\lfloor (c \bmod 128)/32 \rfloor}_{\text{Kopf}},\;
\underbrace{c \bmod 32}_{\text{Dimension}}\Big).
$$

`reshape(B, T, 3, 4, 32)` teilt die Achse, `permute(2, 0, 3, 1, 4)` holt Q/K/V und die Köpfe nach vorn. Das ist dieselbe Technik wie in Kapitel 2.3. Eine große Matrixmultiplikation ist auf der Hardware schneller als zwölf kleine. Mathematisch ist es dasselbe.

**Warum vier Köpfe zu 32 statt einem zu 128.** Beide Varianten haben gleich viele Parameter und fast denselben Rechenaufwand. Der Unterschied liegt in der Softmax: Ein Kopf erzeugt *eine* Gewichtsverteilung je Position. Wer zugleich auf den Kragen und auf die Sohle achten will, muss die Aufmerksamkeit teilen, und die Mischung verwischt beides. Vier Köpfe erzeugen vier unabhängige Verteilungen, jede in ihrem eigenen 32-dimensionalen Unterraum. Die App zeigt die Köpfe nebeneinander. Nach dem Training unterscheiden sie sich meist deutlich.

### 5.2 Reiter „Scores“

**Jede Query gegen jeden Key.** Die Score-Matrix eines Kopfs ist

$$
S = \frac{Q K^\top}{\sqrt{d_h}} \in \mathbb{R}^{50\times 50},
\qquad
S_{ij} = \frac{\mathbf{q}_i \cdot \mathbf{k}_j}{\sqrt{32}}.
$$

**Zeile = fragende Position, Spalte = gefragte Position.** Das ist die Darstellung, die Sie aus dem Sprachmodell kennen: Query-Zeilen, Key-Spalten. Zeile 0 ist [CLS], Zeilen 1–49 sind die Patches. Die App markiert beim Überfahren einer Zelle links die Zeile von $Q$ und oben die Spalte von $K^\top$ und rechnet das Skalarprodukt vor.

**Warum durch $\sqrt{d_h}$ teilen.** Angenommen, die Komponenten von $\mathbf{q}$ und $\mathbf{k}$ sind unabhängig mit Mittelwert 0 und Varianz 1. Dann gilt für ihr Skalarprodukt aus $d_h$ Summanden:

$$
\operatorname{Var}(\mathbf{q}\cdot\mathbf{k}) = \sum_{m=1}^{d_h} \operatorname{Var}(q_m k_m) = d_h .
$$

Die Streuung wächst mit $\sqrt{d_h}$. Große Scores treiben die Softmax in die Sättigung: Ein Eintrag bekommt fast 1, alle anderen fast 0, und der Gradient verschwindet. Die Division durch $\sqrt{d_h}$ bringt die Streuung zurück auf 1, unabhängig von der Kopfbreite.

**Warum keine Maske.** Siehe Reiter „Softmax“.

### 5.3 Reiter „Softmax“

**Aus Scores werden Anteile.** Die Softmax arbeitet zeilenweise:

$$
A_{ij} = \frac{e^{S_{ij}}}{\sum_{m=0}^{49} e^{S_{im}}},
\qquad A_{ij} > 0,\qquad \sum_{j} A_{ij} = 1 .
$$

**Warum jede Zeile die Summe 1 hat.** Jede Zeile wird durch ihre eigene Summe geteilt. $A_{ij}$ ist deshalb ein Anteil: Wie viel ihrer Aufmerksamkeit gibt Query $i$ an Position $j$? Eine *Spalte* hat keine feste Summe. Ein Patch kann von vielen Positionen beachtet werden oder von keiner.

**Warum am Anfang alles gleich aussieht.** Vor dem Training sind die Scores klein und ähnlich. Dann ist $e^{S_{ij}} \approx 1$ für alle $j$, und jede Zeile ist fast gleichverteilt:

$$
A_{ij} \approx \tfrac{1}{50} = 0{,}02 .
$$

Die App skaliert die Farben deshalb auf den tatsächlich größten Wert, nicht auf 1. Sonst wäre die Matrix vor dem Training einfach weiß.

**Warum keine kausale Maske.** Die App stellt die volle Matrix des ViT der Matrix mit kausaler Maske gegenüber.

<svg width="560" height="250" viewBox="0 0 560 250" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11">
<text x="130" y="16" text-anchor="middle" font-weight="bold">ViT: keine Maske</text>
<text x="420" y="16" text-anchor="middle" font-weight="bold">GPT: kausale Maske</text>
<text x="130" y="244" text-anchor="middle">Key-Spalten j →</text>
<text x="420" y="244" text-anchor="middle">Key-Spalten j →</text>
<text x="14" y="130" text-anchor="middle" transform="rotate(-90 14 130)">Query-Zeilen i →</text>
<g stroke="#fff" stroke-width="2">
<rect x="40" y="40" width="30" height="30" fill="#2b6cb0"/><rect x="70" y="40" width="30" height="30" fill="#4a86c8"/><rect x="100" y="40" width="30" height="30" fill="#90b8e0"/><rect x="130" y="40" width="30" height="30" fill="#4a86c8"/><rect x="160" y="40" width="30" height="30" fill="#2b6cb0"/><rect x="190" y="40" width="30" height="30" fill="#90b8e0"/>
<rect x="40" y="70" width="30" height="30" fill="#90b8e0"/><rect x="70" y="70" width="30" height="30" fill="#2b6cb0"/><rect x="100" y="70" width="30" height="30" fill="#4a86c8"/><rect x="130" y="70" width="30" height="30" fill="#90b8e0"/><rect x="160" y="70" width="30" height="30" fill="#4a86c8"/><rect x="190" y="70" width="30" height="30" fill="#90b8e0"/>
<rect x="40" y="100" width="30" height="30" fill="#4a86c8"/><rect x="70" y="100" width="30" height="30" fill="#90b8e0"/><rect x="100" y="100" width="30" height="30" fill="#2b6cb0"/><rect x="130" y="100" width="30" height="30" fill="#4a86c8"/><rect x="160" y="100" width="30" height="30" fill="#90b8e0"/><rect x="190" y="100" width="30" height="30" fill="#4a86c8"/>
<rect x="40" y="130" width="30" height="30" fill="#90b8e0"/><rect x="70" y="130" width="30" height="30" fill="#4a86c8"/><rect x="100" y="130" width="30" height="30" fill="#90b8e0"/><rect x="130" y="130" width="30" height="30" fill="#2b6cb0"/><rect x="160" y="130" width="30" height="30" fill="#4a86c8"/><rect x="190" y="130" width="30" height="30" fill="#90b8e0"/>
<rect x="40" y="160" width="30" height="30" fill="#4a86c8"/><rect x="70" y="160" width="30" height="30" fill="#90b8e0"/><rect x="100" y="160" width="30" height="30" fill="#4a86c8"/><rect x="130" y="160" width="30" height="30" fill="#90b8e0"/><rect x="160" y="160" width="30" height="30" fill="#2b6cb0"/><rect x="190" y="160" width="30" height="30" fill="#4a86c8"/>
<rect x="40" y="190" width="30" height="30" fill="#90b8e0"/><rect x="70" y="190" width="30" height="30" fill="#4a86c8"/><rect x="100" y="190" width="30" height="30" fill="#90b8e0"/><rect x="130" y="190" width="30" height="30" fill="#4a86c8"/><rect x="160" y="190" width="30" height="30" fill="#90b8e0"/><rect x="190" y="190" width="30" height="30" fill="#2b6cb0"/>
<rect x="330" y="40" width="30" height="30" fill="#2b6cb0"/><rect x="360" y="40" width="30" height="30" fill="#ddd"/><rect x="390" y="40" width="30" height="30" fill="#ddd"/><rect x="420" y="40" width="30" height="30" fill="#ddd"/><rect x="450" y="40" width="30" height="30" fill="#ddd"/><rect x="480" y="40" width="30" height="30" fill="#ddd"/>
<rect x="330" y="70" width="30" height="30" fill="#4a86c8"/><rect x="360" y="70" width="30" height="30" fill="#2b6cb0"/><rect x="390" y="70" width="30" height="30" fill="#ddd"/><rect x="420" y="70" width="30" height="30" fill="#ddd"/><rect x="450" y="70" width="30" height="30" fill="#ddd"/><rect x="480" y="70" width="30" height="30" fill="#ddd"/>
<rect x="330" y="100" width="30" height="30" fill="#90b8e0"/><rect x="360" y="100" width="30" height="30" fill="#4a86c8"/><rect x="390" y="100" width="30" height="30" fill="#2b6cb0"/><rect x="420" y="100" width="30" height="30" fill="#ddd"/><rect x="450" y="100" width="30" height="30" fill="#ddd"/><rect x="480" y="100" width="30" height="30" fill="#ddd"/>
<rect x="330" y="130" width="30" height="30" fill="#4a86c8"/><rect x="360" y="130" width="30" height="30" fill="#90b8e0"/><rect x="390" y="130" width="30" height="30" fill="#4a86c8"/><rect x="420" y="130" width="30" height="30" fill="#2b6cb0"/><rect x="450" y="130" width="30" height="30" fill="#ddd"/><rect x="480" y="130" width="30" height="30" fill="#ddd"/>
<rect x="330" y="160" width="30" height="30" fill="#90b8e0"/><rect x="360" y="160" width="30" height="30" fill="#4a86c8"/><rect x="390" y="160" width="30" height="30" fill="#90b8e0"/><rect x="420" y="160" width="30" height="30" fill="#4a86c8"/><rect x="450" y="160" width="30" height="30" fill="#2b6cb0"/><rect x="480" y="160" width="30" height="30" fill="#ddd"/>
<rect x="330" y="190" width="30" height="30" fill="#4a86c8"/><rect x="360" y="190" width="30" height="30" fill="#90b8e0"/><rect x="390" y="190" width="30" height="30" fill="#4a86c8"/><rect x="420" y="190" width="30" height="30" fill="#90b8e0"/><rect x="450" y="190" width="30" height="30" fill="#4a86c8"/><rect x="480" y="190" width="30" height="30" fill="#2b6cb0"/>
</g>
<rect x="38" y="38" width="184" height="34" fill="none" stroke="#e07000" stroke-width="3"/>
<rect x="328" y="188" width="184" height="34" fill="none" stroke="#e07000" stroke-width="3"/>
<text x="228" y="59" fill="#e07000">[CLS]</text>
<text x="518" y="209" fill="#e07000">letztes</text><text x="518" y="222" fill="#e07000">Token</text>
<text x="420" y="34" text-anchor="middle" fill="#777" font-size="10">grau: −∞ vor der Softmax → Gewicht 0</text>
</svg>

Die kausale Maske des Sprachmodells setzt vor der Softmax alle Scores mit $j > i$ auf $-\infty$. Ihr Zweck: Beim Next-Token-Training ist das Ziel von Position $i$ das Token an Position $i+1$. Dürfte Position $i$ nach rechts sehen, läse sie die Antwort ab. Die Maske verhindert dieses Abschreiben.

Im ViT gibt es nichts abzuschreiben. Keine Position sagt eine andere voraus. Das Ziel, die Klasse, liegt außerhalb der Sequenz. Jede Position darf deshalb alle sehen, auch [CLS] in Zeile 0. Mit Maske sähe [CLS] nur sich selbst: $A_{00} = 1$, und das Bild bliebe ihm verborgen.

**Wo die interessante Zeile liegt (orange markiert).** Im Sprachmodell trägt die *letzte* Zeile die meiste Information, denn nur sie sieht die ganze Sequenz. Im ViT ist es *Zeile 0*: Sie gehört [CLS], dessen Vektor am Ende klassifiziert wird. Die Stationen 9 und 10 zeigen deshalb genau diese Zeile als Bildkarte. Dazu ordnen sie die 49 Patch-Einträge $A_{0,1}, \dots, A_{0,49}$ als 7 × 7-Raster an.

**Was eine Bildkarte zeigt und was nicht.** Im Sprachmodell kann man eine Attention-Zeile lesen: Das Wort „sie“ beachtet „Katze“. Im Bild sind die Spalten Patches. Ein Patch ist nur in Block 1 noch „dieser Ausschnitt“. Ab Block 2 hat jede Position bereits gemischt (Reiter „Mischung“). Spätere Karten zeigen deshalb, aus welcher *Position* gelesen wird, nicht aus welchem *Bildausschnitt*.

### 5.4 Reiter „Mischung“

**Gewichteter Mittelwert der Values.** Der Ausgang eines Kopfs an Position $i$ ist

$$
\mathbf{y}_i = \sum_{j=0}^{49} A_{ij}\, \mathbf{v}_j .
$$

Weil die Gewichte positiv sind und sich zu 1 summieren, ist $\mathbf{y}_i$ eine *Konvexkombination*: Er liegt „zwischen“ den Values. Position $i$ übernimmt Inhalt von den Positionen, die sie beachtet, im Verhältnis der Gewichte. Die App zeigt jeden Summanden $A_{ij}\mathbf{v}_j$ als Zeile. Die Spaltensummen ergeben $\mathbf{y}_i$.

**Warum hier Dropout.** Im Training setzt Dropout einzelne Gewichte $A_{ij}$ auf null und skaliert den Rest mit $1/0{,}9$. Eine Position darf sich dann nicht auf eine einzige Quelle verlassen. Die Zeilensumme ist im Training deshalb nur im Mittel 1. Die App rechnet ohne Dropout.

### 5.5 Reiter „out“

**Köpfe zusammenführen.** Jeder Kopf liefert 32 Zahlen je Position. `transpose(1, 2).view(B, T, 128)` legt sie nebeneinander: Kopf 1 in Spalten 0–31, Kopf 2 in 32–63 usw. Die lineare Schicht `out` (128 → 128) mischt dann über alle Köpfe:

$$
\operatorname{Attn}(X) = \big[\operatorname{head}_1, \dots, \operatorname{head}_4\big]\, W_O^\top + \mathbf{b}_O,
\qquad W_O \in \mathbb{R}^{128\times 128}.
$$

**Warum eine Ausgabeschicht.** Ohne `out` blieben die Köpfe getrennt: Komponente 0–31 käme nur von Kopf 1. Mit `out` liest jede Ausgabekomponente aus allen vier Köpfen. Die App zeigt den Anteil jedes Kopfs an einer gewählten Komponente. Außerdem bringt `out` das Ergebnis in die Richtungen des Residualstroms, zu dem es im nächsten Schritt addiert wird.

**Die Form muss gleich bleiben.** `attn` hat die Form `(B, 50, 128)`, genau wie die Eingabe. Das ist Voraussetzung für $X + \operatorname{Attn}(\cdot)$ in Kapitel 6.

### Vergleich mit dem Sprach-Transformer

**Wie im Sprachmodell:** Die Rechnung ist Zeichen für Zeichen dieselbe: Q, K, V aus einer Projektion, Skalierung mit $\sqrt{d_h}$, zeilenweise Softmax, gewichtete Summe der Values, mehrere Köpfe, Ausgabeprojektion. Wer Attention in GPT verstanden hat, hat sie hier verstanden.

**Anders als im Sprachmodell:**

| | GPT | ViT |
|---|---|---|
| Maske | kausal (untere Dreiecksmatrix) | keine (volle Matrix) |
| Verwandtschaft | Decoder | Encoder, wie BERT |
| Zeile mit dem Gesamtbild | letzte | 0 ([CLS]) |
| Spalten bedeuten | Tokens, als Wörter lesbar | Patches, als Bildkarte lesbar |
| Matrixgröße | wächst mit der Textlänge | fest 50 × 50 |
| Nachbarschaft | durch Positions-Embedding, 1D passt | durch Positions-Embedding, 2D muss gelernt werden |

Ein Faltungsnetz (CNN) verknüpft in jeder Schicht nur Nachbarn. Der ViT verknüpft schon in Block 1 jeden Patch mit jedem. Das ist seine Stärke bei globalen Mustern und seine Schwäche bei wenigen Daten: Er muss erst lernen, dass Nachbarn meist wichtiger sind.

---

## 6 LayerNorm · FFN · Residual

### Gegenstand

Die Attention ist nur eine Hälfte eines Blocks. Diese Station zeigt den Rahmen: die Residualverbindung, die zwei LayerNorms und das Feed-Forward-Netz (FFN). Ein Block rechnet:

$$
\begin{aligned}
U &= X + \operatorname{Attn}\big(\operatorname{norm1}(X)\big),\\
X' &= U + \operatorname{FFN}\big(\operatorname{norm2}(U)\big).
\end{aligned}
$$

```mermaid
flowchart LR
    X["X"] --> P1(("⊕"))
    X --> N1["norm1"] --> A["Attention"] --> P1
    P1 --> U["U"]
    U --> P2(("⊕"))
    U --> N2["norm2"] --> F["FFN"] --> P2
    P2 --> Y["X'"]
```

Vier solche Blöcke liegen hintereinander. Die Form bleibt `(B, 50, 128)`.

### 6.1 Reiter „Residualstrom“

**Das Bild vom Strom.** Man kann den Block als waagerechtes Band lesen. Der Vektor $X$ fließt ohne jede Rechnung zum ⊕. Attention und FFN zweigen ab, rechnen mit einer normierten Kopie und addieren ihr Ergebnis auf. Über alle vier Blöcke aufgerollt:

$$
X^{(4)} = X^{(0)} + \sum_{l=1}^{4} \Big(\operatorname{Attn}_l(\cdot) + \operatorname{FFN}_l(\cdot)\Big).
$$

Der Ausgang ist die Eingabe plus acht Beiträge. Kein Block kann den Vektor ersetzen, jeder kann nur ergänzen.

**Warum so gebaut.** Zwei Gründe.

1. **Gradientenfluss.** Die Ableitung einer Residualschicht nach ihrer Eingabe ist
   $$\frac{\partial X'}{\partial X} = I + \frac{\partial f}{\partial X}.$$
   Der Summand $I$ (Einheitsmatrix) ist ein direkter Weg. Der Gradient vom Verlust erreicht so jeden Block ungeschwächt, auch wenn die Teilnetze ihn dämpfen. Ohne diesen Weg schrumpft der Gradient in tiefen Netzen von Schicht zu Schicht (Kapitel 8.1).
2. **Sanfter Start.** Zu Beginn liefern Attention und FFN kleine Beiträge. Der Block ist dann fast die Identität. Das Modell startet mit „nichts verändern“ und lernt nur die nötigen Korrekturen.

**Was der Reiter misst.** Die App zeigt für eine Position die Länge des Vektors vor und nach jedem Teilschritt und die Kosinus-Ähnlichkeit zwischen Eingang und Ausgang jedes Blocks. Werte nahe 1 bedeuten: Die Richtung bleibt weitgehend erhalten, der Block ergänzt nur.

**Pre-Norm statt Post-Norm.** Der Original-Transformer von 2017 normiert *nach* der Addition: $\operatorname{norm}(X + f(X))$. Dann liegt die Norm auf dem Hauptweg, und der direkte Gradientenweg ist unterbrochen. Solche Modelle brauchen eine sorgfältige Warm-up-Phase. Pre-Norm normiert nur die Abzweigung. Der Hauptweg bleibt frei. GPT-2 und der ViT verwenden Pre-Norm.

### 6.2 Reiter „LayerNorm“

**Was LayerNorm rechnet.** Für einen einzelnen Vektor $\mathbf{x} \in \mathbb{R}^{128}$:

$$
\mu = \frac{1}{128}\sum_{d} x_d,\qquad
\sigma^2 = \frac{1}{128}\sum_{d} (x_d - \mu)^2,\qquad
\hat{x}_d = \frac{x_d - \mu}{\sqrt{\sigma^2 + \varepsilon}},\qquad
y_d = \gamma_d\, \hat{x}_d + \beta_d .
$$

Mit $\varepsilon = 10^{-5}$. Danach hat $\hat{\mathbf{x}}$ Mittelwert 0 und Streuung 1. Die lernbaren Vektoren $\boldsymbol{\gamma}$ (Start 1) und $\boldsymbol{\beta}$ (Start 0) strecken und verschieben jede Komponente wieder. Die App rechnet das für eine Komponente vor.

**Warum normieren.** Der Residualstrom wächst: Jeder Block addiert etwas. Ohne Normierung bekäme Block 4 viel größere Eingaben als Block 1. Seine Gewichte müssten zu dieser Größe passen, und die Scores der Attention würden zu groß (vgl. 5.2). LayerNorm gibt jedem Teilnetz Eingaben in derselben Größenordnung.

**Warum $\gamma$ und $\beta$.** Die Normierung erzwingt Mittelwert 0 und Streuung 1. Das ist nicht immer günstig. $\gamma$ und $\beta$ erlauben dem Modell, eine andere Lage zu lernen, im Grenzfall sogar die Normierung rückgängig zu machen.

**Warum über die Merkmale und nicht über den Batch.** Ein CNN verwendet oft BatchNorm: Mittelwert über alle Bilder eines Batchs, je Merkmal. LayerNorm mittelt über die 128 Merkmale *eines* Vektors. Jede Position und jedes Bild wird also für sich normiert. Daraus folgt: Das Ergebnis hängt nicht von den anderen Bildern im Batch ab, Training und Auswertung rechnen gleich, und Batchgröße 1 funktioniert.

**Warum am Ende noch eine Norm.** Bei Pre-Norm wird der Hauptstrom selbst nie normiert. Vor dem Kopf steht deshalb eine letzte LayerNorm, `self.norm`. Der Reiter erlaubt, zwischen `norm1`, `norm2` und dieser letzten Norm zu wechseln.

### 6.3 Reiter „FFN“

**Was das FFN rechnet.** Für jede Position einzeln:

$$
\operatorname{FFN}(\mathbf{x}) = W_2\, \operatorname{GELU}(W_1 \mathbf{x} + \mathbf{b}_1) + \mathbf{b}_2,
\qquad W_1 \in \mathbb{R}^{512\times 128},\; W_2 \in \mathbb{R}^{128\times 512}.
$$

Im Notebook heißen die Schichten `hoch` und `runter`. Danach folgt im Training Dropout.

**Attention verbindet, FFN verarbeitet.** Die Attention ist der einzige Ort, an dem Positionen Information austauschen. Sie ist aber fast linear in den Values: Sie bildet Mittelwerte. Das FFN liefert die Nichtlinearität und rechnet an jeder Position für sich, mit denselben Gewichten für alle 50 Positionen. Ein Block wechselt also zwischen „sammeln“ (Attention) und „auswerten“ (FFN).

**Warum erst breiter, dann schmaler.** Die Zwischenschicht hat 512 Neuronen, viermal `d_model`. Jedes Neuron prüft ein Muster im Eingangsvektor. GELU lässt nur positive Treffer deutlich durch. `runter` schreibt für jedes aktive Neuron eine Richtung zurück in den Strom. Mehr Neuronen bedeuten mehr unterscheidbare Muster. Der Faktor 4 ist eine Konvention aus dem Original-Transformer (512 → 2048). Das FFN enthält mit 131.712 Parametern zwei Drittel jedes Blocks.

**Warum GELU.**

$$
\operatorname{GELU}(x) \approx \tfrac12\, x\left(1 + \tanh\!\Big(\sqrt{2/\pi}\,\big(x + 0{,}044715\,x^3\big)\Big)\right).
$$

GELU verhält sich für große $|x|$ wie ReLU: positiv durchlassen, negativ abschneiden. Um null ist sie glatt und lässt kleine negative Werte leicht durch. Ihr Gradient ist dort nicht abrupt null. Das Notebook verwendet die tanh-Näherung, wie GPT-2.

**Wie im Sprachmodell:** Residualstrom, Pre-Norm, LayerNorm je Position, FFN mit Faktor 4 und GELU: alles identisch mit GPT-2. Auch dort rechnen FFN und LayerNorm je Token. Man deutet das FFN im Sprachmodell oft als Speicher: Neuronen erkennen ein Muster („Hauptstadt von …“) und schreiben eine passende Richtung in den Strom. Im ViT erkennen die Neuronen Bildmuster, etwa „Kante mit Ärmel daneben“.

**Anders als im Sprachmodell:** Nichts am Block selbst. Der Unterschied liegt nur in dem, was durch ihn fließt: Patch-Vektoren statt Token-Vektoren.

---

## 7 Kopf und Verlust

### Gegenstand

Nach vier Blöcken liegen 50 Vektoren vor. Diese Station macht daraus eine Vorhersage und einen Verlust:

$$
\mathbf{c} = \operatorname{norm}\big(X^{(4)}\big)_0,\qquad
\boldsymbol{\ell} = W_k\, \mathbf{c} + \mathbf{b}_k \in \mathbb{R}^{10},\qquad
L = -\ln \operatorname{softmax}(\boldsymbol{\ell})_y .
$$

Aus `(B, 50, 128)` wird `(B, 10)` und daraus eine Zahl.

### 7.1 Reiter „CLS-Vektor“

**Nur Zeile 0 zählt.** `x[:, 0, :]` liest den [CLS]-Vektor. Die 49 Patch-Ausgaben gehen nicht in die Vorhersage ein.

**Warum die Patch-Ausgaben trotzdem nicht nutzlos sind.** In jedem Block hat [CLS] per Attention aus den Patch-*Eingängen* dieses Blocks gelesen. Die Patch-Vektoren in Block 1–3 sind also Zwischenstufen, aus denen [CLS] in Block 2–4 liest. Nur die Patch-*Ausgänge* von Block 4 bleiben ungenutzt. Kapitel 8.1 zeigt die Folge: Dort ist ihr Gradient genau null.

**Der Weg von [CLS].** Der Reiter zeigt den [CLS]-Vektor am Eingang und nach jedem Block. Am Eingang ist er für jedes Bild gleich: $\mathbf{c} + P_0$. Erst die Blöcke machen ihn bildabhängig. Alles, was das Modell über das Bild weiß, muss bis zum Ende in diesen 128 Zahlen angekommen sein.

### 7.2 Reiter „Logits“

**Zehn Skalarprodukte.** Die Schicht `kopf` (128 → 10) rechnet für jede Klasse $k$:

$$
\ell_k = \mathbf{w}_k \cdot \mathbf{c} + b_k .
$$

Zeile $\mathbf{w}_k$ von $W_k$ ist eine Richtung im 128-dimensionalen Raum, eine Art Prototyp der Klasse $k$. Das Logit misst, wie weit der [CLS]-Vektor in diese Richtung zeigt.

**Logits sind keine Wahrscheinlichkeiten.** Sie können negativ sein und haben keine feste Summe. Für die Vorhersage zählt nur die Reihenfolge: Das größte Logit gewinnt.

**Wie im Sprachmodell:** GPT hat am Ende dieselbe Schicht: eine lineare Abbildung von `d_model` auf die Zahl der Klassen, dort die Größe des Vokabulars.

**Anders als im Sprachmodell:**

| | GPT | ViT |
|---|---|---|
| Ausgabeschicht | `d_model` → $V$ (z. B. 50.257) | 128 → 10 |
| angewendet an | jeder Position | nur Position 0 |
| Vorhersagen je Beispiel | $T$ (eine je Token) | 1 |
| Gewichte geteilt mit Embedding | oft (*weight tying*, $W_k = E$) | nicht möglich: Die Eingabe ist kein Vokabular |

Die dritte Zeile hat Folgen. Ein Satz mit 1.000 Tokens liefert dem Sprachmodell 1.000 Lernsignale. Ein Bild liefert dem ViT eines. ViTs brauchen deshalb viele Bilder. Mit 2.000 Trainingsbildern stößt dieses Modell früh an die Grenze (Kapitel 9).

### 7.3 Reiter „Softmax“

**Aus Logits werden Wahrscheinlichkeiten.**

$$
p_k = \frac{e^{\ell_k}}{\sum_{m=0}^{9} e^{\ell_m}} .
$$

Die Exponentialfunktion macht jeden Wert positiv. Die Division macht die Summe 1. Der Abstand zweier Logits bestimmt das Verhältnis ihrer Wahrscheinlichkeiten: $p_a / p_b = e^{\ell_a - \ell_b}$. Ein Abstand von 1 bedeutet Faktor $e \approx 2{,}7$.

**Warum Verschieben nichts ändert.** Der Regler addiert zu allen Logits dieselbe Zahl $c$:

$$
\frac{e^{\ell_k + c}}{\sum_m e^{\ell_m + c}} = \frac{e^{c}\, e^{\ell_k}}{e^{c} \sum_m e^{\ell_m}} = p_k .
$$

Der Faktor $e^c$ kürzt sich. Jede numerisch stabile Softmax nutzt das: Sie zieht vorher das größte Logit ab. Dann ist der größte Exponent $e^0 = 1$, und nichts läuft über.

**Wie im Sprachmodell:** Dieselbe Softmax steht dort am Ausgang, und dieselbe Formel steht in jeder Attention-Zeile (Kapitel 5.3). Sie normiert einmal über zehn Klassen und einmal über 50 Positionen.

### 7.4 Reiter „Kreuzentropie“

**Der Verlust.** Für die wahre Klasse $y$:

$$
L = -\ln p_y = -\ell_y + \ln \sum_{m} e^{\ell_m} .
$$

Der zweite Summand heißt *log-sum-exp*. $L = 0$ heißt: sicher und richtig ($p_y = 1$). $L$ wächst unbegrenzt, je sicherer das Modell sich irrt. Man kann $L$ als Überraschung lesen: Wie überrascht ist das Modell von der richtigen Antwort?

**Der Startwert.** Vor dem Training sind die Logits fast gleich, also $p_k \approx 1/10$ und

$$
L \approx -\ln \tfrac{1}{10} = \ln 10 \approx 2{,}303 .
$$

Weicht der erste gemessene Verlust deutlich davon ab, stimmt etwas an der Initialisierung nicht. Diese Prüfung lohnt sich bei jedem neuen Modell.

**Warum `cross_entropy` rohe Logits erhält.** `F.cross_entropy` rechnet die Softmax selbst, als `log_softmax` mit log-sum-exp. Zwei Gründe sprechen dagegen, vorher selbst `softmax` anzuwenden:

1. **Doppelte Normierung.** Nach einer ersten Softmax liegen die Eingaben in $[0, 1]$. Die zweite Softmax macht daraus fast eine Gleichverteilung. Selbst im besten Fall, $(1, 0, \dots, 0)$, bleibt
   $$L_{\min} = -\ln \frac{e^1}{e^1 + 9\,e^0} = \ln\!\Big(1 + \tfrac{9}{e}\Big) \approx 1{,}461 .$$
   Der Verlust kann nicht unter 1,461 fallen, und die Gradienten werden klein. Die App führt das als Gegenbeispiel vor.
2. **Numerik.** Getrennt gerechnet wird $p_y$ in `float32` für sehr unsichere Vorhersagen zu 0, und $\ln 0 = -\infty$. Die zusammengefasste Formel $-\ell_y + \operatorname{logsumexp}(\boldsymbol\ell)$ bleibt endlich.

**Der Batch.** Im Training ist der Verlust der Mittelwert über alle Bilder des Batchs.

**Wie im Sprachmodell:** Dieselbe Kreuzentropie, derselbe Startwert-Test, dort mit $\ln V$ statt $\ln 10$. Auch dort erhält `cross_entropy` rohe Logits.

**Anders als im Sprachmodell:** Das Sprachmodell mittelt über $B \cdot T$ Vorhersagen, der ViT über $B$.

---

## 8 Rückwärts · Update

### Gegenstand

Bis hier lief alles vorwärts: vom Bild zum Verlust. Diese Station zeigt den Rückweg. `backward()` berechnet für jeden der 803.338 Parameter, wie der Verlust auf eine kleine Änderung reagiert: den Gradienten. Clipping begrenzt seine Gesamtlänge. AdamW macht daraus eine Gewichtsänderung. Diese drei Schritte zusammen sind ein Trainingsschritt.

```mermaid
flowchart LR
    L["Verlust L"] -->|"backward()<br/>Kettenregel"| G["Gradient g<br/>803.338 Zahlen"]
    G -->|"clip_grad_norm_<br/>‖g‖ ≤ 1"| GC["gekürzter g"]
    GC -->|"AdamW<br/>m, v, Weight Decay"| W["neue Gewichte"]
```

### 8.1 Reiter „Gradientenfluss“

**Der Startpunkt.** Für Softmax mit Kreuzentropie hat der Gradient nach den Logits eine einfache Form:

$$
\frac{\partial L}{\partial \ell_k} = p_k - [k = y] .
$$

Die wahre Klasse bekommt $p_y - 1 < 0$: Ihr Logit soll steigen. Jede andere Klasse bekommt $p_k > 0$: Ihr Logit soll fallen, umso stärker, je wahrscheinlicher sie war. Ist das Modell sicher und richtig, sind alle Einträge fast null, und es lernt kaum noch aus diesem Bild.

**Die Kettenregel, Baustein für Baustein.** Jeder Baustein kennt seine lokale Ableitung. `backward()` multipliziert sie rückwärts:

$$
\frac{\partial L}{\partial W_{\text{proj}}}
= \frac{\partial L}{\partial \boldsymbol\ell}\cdot
\frac{\partial \boldsymbol\ell}{\partial \mathbf c}\cdot
\frac{\partial \mathbf c}{\partial X^{(4)}}\cdot
\frac{\partial X^{(4)}}{\partial X^{(3)}}\cdots
\frac{\partial X^{(1)}}{\partial X^{(0)}}\cdot
\frac{\partial X^{(0)}}{\partial W_{\text{proj}}} .
$$

Die App zeigt die Länge des Gradienten $\lVert\partial L/\partial \mathbf{x}_t\rVert$ für jede Position $t$ an jeder Stufe.

**Warum der Gradient oben nur an [CLS] liegt.** Der Kopf liest nur Zeile 0. Am Ausgang von Block 4 ist der Gradient deshalb an allen 49 Patch-Positionen *genau* null. FFN und LayerNorm rechnen je Position. Sie können den Gradienten nicht auf andere Positionen verteilen.

**Wie die Attention ihn verteilt.** Erst die Attention verbindet Positionen. [CLS] hat in Block 4 aus allen Positionen gelesen, über deren Keys und Values:

$$
\mathbf{y}_0 = \sum_j A_{0j}\, \mathbf{v}_j
\quad\Longrightarrow\quad
\frac{\partial L}{\partial \mathbf{v}_j} = A_{0j}\, \frac{\partial L}{\partial \mathbf{y}_0} .
$$

Jede Position $j$ bekommt also einen Gradienten, gewichtet mit der Aufmerksamkeit, die [CLS] ihr geschenkt hat. Über $\mathbf{k}_j$ kommt ein zweiter Anteil hinzu. Unterhalb der Attention von Block 4 tragen deshalb alle 50 Positionen einen Gradienten.

**Was der Residualpfad beiträgt.** Er reicht den Gradienten unverändert nach unten weiter (Kapitel 6.1, Summand $I$). Block 1 bekommt so ein Signal, das nicht durch drei Blöcke gedämpft wurde.

**Wo der Gradient ankommt.**

- Beim **Positions-Embedding**: Weil $P$ einfach addiert wird, ist $\partial L/\partial P_t$ genau der Gradient am Eingang an Position $t$.
- Beim **[CLS]-Vektor**: der Gradient an Position 0, summiert über alle Bilder des Batchs.
- Bei der **Patchprojektion**: eine Summe über alle Patches, denn alle verwenden dieselbe Matrix:
  $$\frac{\partial L}{\partial W_{\text{proj}}} = \sum_{n=0}^{48} \frac{\partial L}{\partial \mathbf{e}_n}\, \mathbf{x}_n^\top .$$

Der Reiter zeigt außerdem die Gradientenlänge jedes der 56 Parametertensoren auf logarithmischer Skala. Jeder bekommt etwas ab, aber die Größen unterscheiden sich um Zehnerpotenzen. Das ist ein Grund für Adam (8.3).

**Wie im Sprachmodell:** Backpropagation, Residualpfad, Verteilung über die Attention: identisch.

**Anders als im Sprachmodell:** Im Sprachmodell trägt jede Position einen eigenen Verlust. Der Gradient beginnt dort an *allen* Positionen. Im ViT beginnt er an *einer*. Alle Patches lernen nur über die Attention von [CLS]: indirekt und schwächer. Das ist ein weiterer Grund, warum ViTs viele Daten brauchen.

### 8.2 Reiter „Clipping“

**Die Gesamtlänge.** Nach `backward()` werden alle 803.338 Gradienten als ein einziger Vektor betrachtet:

$$
\lVert \mathbf g \rVert = \sqrt{\sum_{i=1}^{803.338} g_i^2} .
$$

**Die Regel.** Ist $\lVert \mathbf g\rVert$ größer als `GRAD_CLIP` $= 1$, werden alle Komponenten mit demselben Faktor verkleinert:

$$
\mathbf g \leftarrow \mathbf g \cdot \min\!\left(1,\; \frac{1}{\lVert \mathbf g\rVert + 10^{-6}}\right).
$$

**Warum die Richtung erhalten bleibt.** Ein gemeinsamer Faktor ändert nur die Länge, nicht die Richtung. Der Schritt geht weiter bergab, nur nicht beliebig weit.

**Warum das nötig ist.** Ein einzelner ungewöhnlicher Batch kann einen sehr großen Gradienten erzeugen. Ohne Begrenzung würde er die gleitenden Mittel $m$ und $v$ von AdamW verzerren (8.3), und das wirkt viele Schritte nach. Clipping hält solche Ausreißer klein.

**Was die Kurve zeigt.** Die App protokolliert $\lVert\mathbf g\rVert$ für jeden Schritt. Bei Batchgröße 16 liegt sie meist bei 10 bis 15. Jeder Schritt wird gekürzt. Der Grund ist das Rauschen: Ein Batch-Gradient ist ein Mittelwert über $B$ Bilder, und sein Zufallsanteil schrumpft mit $1/\sqrt{B}$. Mit Batchgröße 128 wie im Notebook wäre $\lVert\mathbf g\rVert$ deutlich kleiner. Clipping ist dann eine Sicherung für Ausnahmen, keine Dauerkorrektur.

**Wie im Sprachmodell:** Clipping auf Norm 1,0 ist Standard beim Training großer Sprachmodelle.

### 8.3 Reiter „AdamW-Schritt“

**Was der Reiter zeigt.** Ein Knopf rechnet einen echten Trainingsschritt und zeichnet alles auf: Batch, Verlust, Lernrate, Gradient, die Momente $m$ und $v$, die Gewichte vor und nach dem Update. Für jedes einzelne Gewicht rechnet die App die fünf Teilschritte vor.

**Die fünf Teilschritte** für ein Gewicht $p$ mit Gradient $g$ im Schritt $t$:

$$
\begin{aligned}
&\textbf{(1)}\quad p \leftarrow p\,(1 - \eta\,\lambda) && \text{Weight Decay}\\
&\textbf{(2)}\quad m \leftarrow \beta_1 m + (1-\beta_1)\, g && \text{gleitendes Mittel von } g\\
&\textbf{(3)}\quad v \leftarrow \beta_2 v + (1-\beta_2)\, g^2 && \text{gleitendes Mittel von } g^2\\
&\textbf{(4)}\quad \hat m = \frac{m}{1-\beta_1^{\,t}},\quad \hat v = \frac{v}{1-\beta_2^{\,t}} && \text{Startkorrektur}\\
&\textbf{(5)}\quad p \leftarrow p - \eta\, \frac{\hat m}{\sqrt{\hat v} + \varepsilon} && \text{Update}
\end{aligned}
$$

mit Lernrate $\eta$ aus dem Plan (Kapitel 9.2), $\lambda = 0{,}01$, $\beta_1 = 0{,}9$, $\beta_2 = 0{,}95$, $\varepsilon = 10^{-8}$.

**Warum $m$: Glätten.** Der Batch-Gradient ist verrauscht. $m$ mittelt über etwa die letzten $1/(1-\beta_1) = 10$ Schritte. Zufällige Ausschläge heben sich auf, die beständige Richtung bleibt.

**Warum durch $\sqrt{v}$ teilen: Schrittweite je Gewicht angleichen.** $\sqrt{v}$ ist die typische Größe des Gradienten *dieses* Gewichts. Die Division macht den Schritt fast unabhängig davon, wie groß $g$ ist. Kapitel 8.1 hat gezeigt: Die Gradienten verschiedener Tensoren unterscheiden sich um Zehnerpotenzen. Reiner Gradientenabstieg ($p \leftarrow p - \eta g$) würde manche Gewichte kaum bewegen und andere zu stark. Adam gibt jedem Gewicht einen Schritt in der Größenordnung von $\eta$. Die App zeigt das als Median von $|\Delta p| / \eta$ je Tensor.

**Warum die Startkorrektur.** $m$ und $v$ starten bei 0 und sind in den ersten Schritten zu klein. Die Division durch $1-\beta^t$ gleicht das aus. Im allerersten Schritt ($t = 1$) gilt $\hat m = g$ und $\hat v = g^2$. Dann ist

$$
\Delta p = -\eta\,\frac{g}{|g|} = -\eta\,\operatorname{sign}(g) :
$$

Jedes Gewicht ändert sich um genau $\eta$ gegen sein Gradientenvorzeichen.

**Warum Weight Decay getrennt (das „W“ in AdamW).** Weight Decay zieht jedes Gewicht in jedem Schritt ein wenig zur Null. Große Gewichte werden so nur gehalten, wenn der Gradient sie immer wieder bestätigt. Das bremst Auswendiglernen. Klassisches Adam rechnet den Abbau als Term $\lambda p$ in den Gradienten ein. Dann würde er in Teilschritt (5) durch $\sqrt{\hat v}$ geteilt, und Gewichte mit großen Gradienten würden kaum abgebaut. AdamW wendet den Abbau getrennt an, in Teilschritt (1). So wirkt er auf alle Gewichte gleich.

**Warum $\beta_2 = 0{,}95$ statt des Standards 0,999.** Mit 0,95 mittelt $v$ über etwa 20 Schritte statt über 1.000. Der Optimierer passt sich schneller an, wenn sich die Gradientengröße ändert. Das ist robuster bei verrauschten Gradienten.

**Wie im Sprachmodell:** Das gesamte Rezept dieses Kapitels stammt aus dem Training großer Sprachmodelle: AdamW mit $\beta = (0{,}9;\ 0{,}95)$, $\varepsilon = 10^{-8}$, Clipping auf 1,0. GPT-3 wurde so trainiert. Der Trainingsschritt kennt keine Bilder. Er sieht nur Parameter und Gradienten. Er ist deshalb für ViT und Sprachmodell Zeile für Zeile gleich.

---

## 9 Training

### Gegenstand

Ein Trainingsschritt verarbeitet einen Batch. Eine Epoche besteht aus so vielen Schritten, bis jedes Trainingsbild einmal dran war: bei 2.000 Bildern und Batchgröße 16 sind das 125 Schritte. Nach jeder Epoche misst die Validierung, wie gut der aktuelle Stand ist. Diese Station zeigt den Verlauf über alle Epochen und die Regeln, die ihn steuern.

```mermaid
flowchart TD
    S(["Epoche e"]) --> B["125 Schritte:<br/>Batch → Verlust → backward → clip → AdamW"]
    B --> V["Validierung<br/>200 Bilder, eval(), ohne Gradient"]
    V --> Q{"Val-Verlust<br/>kleiner als bisher?"}
    Q -->|ja| C["Stand als Checkpoint merken"]
    Q -->|nein| N["Stand verwerfen"]
    C --> E{"letzte Epoche?"}
    N --> E
    E -->|nein| S
    E -->|ja| T(["weiter zu Station 10"])
```

### 9.1 Reiter „Kurven“

**Drei Kurven.**

- **Batchverlust** (hellblau): der Verlust jedes einzelnen Schritts. Er springt stark, denn jeder Batch enthält andere 16 Bilder, und Dropout ist aktiv.
- **Trainverlust je Epoche** (blau): der Mittelwert der Batchverluste einer Epoche.
- **Validierungsverlust** (orange): nach jeder Epoche gemessen, ohne Dropout, auf 200 Bildern, die nie ein Update erzeugt haben.

**Zwei Fehlerbilder.**

| | Trainverlust | Validierungsverlust | Bedeutung |
|---|---|---|---|
| Unteranpassung | hoch | hoch | Das Modell hat die Muster noch nicht gelernt. Weiter trainieren oder größeres Modell. |
| gesundes Lernen | fällt | fällt | Weiter trainieren. |
| Überanpassung | fällt weiter | stagniert oder steigt | Das Modell lernt Eigenheiten der Trainingsbilder auswendig. Die Lücke wächst. |

Mit 2.000 Trainingsbildern tritt Überanpassung früh auf. Im Beispiellauf der App (Batch 16, 15 Epochen) war der Validierungsverlust in Epoche 11 am kleinsten: 0,701 bei 76,0 % Treffern. Der Trainverlust lag dort bei 0,518 und fiel danach weiter.

**Warum die Validierung anfangs unter dem Training liegen darf.** Zwei Gründe. Erstens läuft das Training mit Dropout, die Validierung ohne: Das Modell ist im Training absichtlich behindert. Zweitens ist der Trainverlust ein Mittel über die ganze Epoche, also auch über die schlechteren Stände vom Anfang der Epoche. Die Validierung misst den Stand am Ende.

**Warum der Stand mit dem kleinsten Verlust, nicht mit der höchsten Quote.** Die Quote auf 200 Bildern ändert sich in Sprüngen von 0,5 %. Zwei Epochen haben oft dieselbe Quote. Der Verlust ist stetig und berücksichtigt auch, *wie sicher* das Modell richtig oder falsch liegt. Er ist deshalb das feinere Auswahlmaß.

### 9.2 Reiter „Lernrate“

**Der Plan.** Die Lernrate $\eta$ ändert sich mit jedem Schritt $s$:

$$
\eta(s) =
\begin{cases}
\eta_{\max}\cdot\dfrac{s+1}{W} & s < W \quad\text{(Warm-up)}\\[2ex]
\eta_{\min} + \tfrac12\,(\eta_{\max} - \eta_{\min})\,\big(1 + \cos(\pi f)\big),\quad
f = \dfrac{s - W}{S - W - 1} & s \ge W \quad\text{(Kosinus)}
\end{cases}
$$

mit $\eta_{\max} = 3\cdot 10^{-4}$, $\eta_{\min} = 3\cdot 10^{-5}$, $W$ = Schritte einer Epoche, $S$ = alle Schritte. Bei Batch 16 und 15 Epochen: $W = 125$, $S = 1.875$.

<svg width="560" height="240" viewBox="0 0 560 240" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11">
<line x1="50" y1="200" x2="530" y2="200" stroke="#333"/>
<line x1="50" y1="200" x2="50" y2="25" stroke="#333"/>
<text x="290" y="230" text-anchor="middle">Schritt s</text>
<text x="50" y="214" text-anchor="middle">0</text><text x="81" y="214" text-anchor="middle">125</text><text x="520" y="214" text-anchor="middle">1875</text>
<text x="44" y="44" text-anchor="end">3·10⁻⁴</text><text x="44" y="188" text-anchor="end">3·10⁻⁵</text>
<line x1="50" y1="40" x2="530" y2="40" stroke="#ccc" stroke-dasharray="3 3"/>
<line x1="50" y1="184" x2="530" y2="184" stroke="#ccc" stroke-dasharray="3 3"/>
<rect x="50" y="25" width="31.3" height="175" fill="#f0a040" opacity="0.15"/>
<text x="66" y="22" text-anchor="middle" fill="#c06000">Warm-up</text>
<text x="300" y="95" fill="#2b6cb0">Kosinus-Abstieg</text>
<polyline fill="none" stroke="#2b6cb0" stroke-width="2.5" points="50.0,198.7 53.8,179.5 57.5,160.3 61.3,141.1 65.0,121.9 68.8,102.7 72.6,83.5 76.3,64.3 80.1,45.1 83.8,40.0 87.6,40.1 91.4,40.2 95.1,40.4 98.9,40.6 102.6,40.8 106.4,41.2 110.2,41.5 113.9,42.0 117.7,42.4 121.4,43.0 125.2,43.5 129.0,44.2 132.7,44.8 136.5,45.5 140.2,46.3 144.0,47.1 147.8,48.0 151.5,48.9 155.3,49.9 159.0,50.9 162.8,51.9 166.6,53.0 170.3,54.1 174.1,55.3 177.8,56.5 181.6,57.8 185.4,59.1 189.1,60.4 192.9,61.8 196.6,63.2 200.4,64.7 204.2,66.1 207.9,67.6 211.7,69.2 215.4,70.8 219.2,72.4 223.0,74.0 226.7,75.7 230.5,77.4 234.2,79.1 238.0,80.8 241.8,82.6 245.5,84.3 249.3,86.1 253.0,88.0 256.8,89.8 260.6,91.7 264.3,93.5 268.1,95.4 271.8,97.3 275.6,99.2 279.4,101.1 283.1,103.0 286.9,105.0 290.6,106.9 294.4,108.8 298.2,110.8 301.9,112.7 305.7,114.7 309.4,116.6 313.2,118.5 317.0,120.5 320.7,122.4 324.5,124.3 328.2,126.2 332.0,128.1 335.8,130.0 339.5,131.9 343.3,133.7 347.0,135.5 350.8,137.4 354.6,139.2 358.3,141.0 362.1,142.7 365.8,144.5 369.6,146.2 373.4,147.9 377.1,149.6 380.9,151.2 384.6,152.8 388.4,154.4 392.2,155.9 395.9,157.5 399.7,159.0 403.4,160.4 407.2,161.8 411.0,163.2 414.7,164.6 418.5,165.9 422.2,167.1 426.0,168.4 429.8,169.5 433.5,170.7 437.3,171.8 441.0,172.8 444.8,173.9 448.6,174.8 452.3,175.8 456.1,176.6 459.8,177.5 463.6,178.3 467.4,179.0 471.1,179.7 474.9,180.3 478.6,180.9 482.4,181.4 486.2,181.9 489.9,182.4 493.7,182.7 497.4,183.1 501.2,183.4 505.0,183.6 508.7,183.8 512.5,183.9 516.2,184.0 519.7,184.0"/>
</svg>

**Warum Warm-up.** Am Anfang sind die Gewichte zufällig, und $m$ und $v$ beruhen auf wenigen Schritten. Kapitel 8.3 hat gezeigt: Im ersten Schritt bewegt Adam *jedes* Gewicht um volle $\eta$. Mit voller Lernrate könnte das Modell gleich zu Beginn in eine ungünstige Richtung springen. Der lineare Anstieg hält die ersten Schritte klein, bis die Statistik verlässlich ist.

**Warum Kosinus-Abstieg.** Gegen Ende soll das Modell sich setzen, statt um ein Minimum herumzuspringen. Kleinere Schritte mitteln das Batch-Rauschen heraus. Die Kosinusform fällt erst langsam, dann schneller, am Ende wieder langsam. Sie bleibt also lange nahe $\eta_{\max}$ und landet sanft bei $\eta_{\min}$.

**Warum der Plan von der Epochenzahl abhängt.** $S$ steht in der Formel. Wer mehr Epochen wählt, streckt die ganze Kurve. Die App rechnet den Plan deshalb bei jedem Start neu.

**Wie im Sprachmodell:** Warm-up plus Kosinus-Abstieg auf 10 % des Höchstwerts ist das Standardrezept für Sprachmodelle, z. B. bei GPT-3. $\eta_{\min} = \eta_{\max}/10$ ist hier genauso gewählt.

### 9.3 Reiter „Protokoll“

**Was die Tabelle zeigt.** Eine Zeile je Epoche: Trainverlust, Validierungsverlust, Trainquote, Validierungsquote, Zeit. Die Zeile mit dem kleinsten Validierungsverlust ist grün markiert. Dieser Stand geht in die Prüfung.

**Warum ein Checkpoint und nicht das letzte Modell.** Nach Beginn der Überanpassung wird das Modell auf neuen Bildern schlechter, obwohl das Training weiterläuft. Der Checkpoint hält den besten Stand fest. Das Verfahren heißt *Early Stopping*, hier in der Form „weiterrechnen, aber den besten Stand behalten“.

**Was der Checkpoint im Notebook enthält.** Nicht nur Gewichte, sondern alles, was zum Wiederherstellen nötig ist: Konfiguration, Klassen, Vorverarbeitung, Seed, die Listen der Trainings- und Validierungsindizes, Epoche und Versionsnummern. Ein Checkpoint ohne Vorverarbeitung wäre wertlos: Mit anders normierten Pixeln liefert dasselbe Modell andere Ergebnisse.

### 9.4 Reiter „Attention über Epochen“

**Was der Reiter zeigt.** Die App speichert nach jeder Epoche die Gewichte. Für das Probebild zeigt sie für jeden Stand die [CLS]-Zeile der Attention im gewählten Block als 7 × 7-Karte, dazu die Vorhersage dieses Stands.

**Was man sieht.** Vor dem Training ist jede Karte gleichmäßig ($\approx 0{,}02$ je Patch, Kapitel 5.3). Mit dem Training bilden sich Muster. Oft richtet sich die Attention auf den Umriss oder auf typische Teile des Kleidungsstücks: Absatz, Kragen, Henkel.

**Warum das ein Lernnachweis ist.** Die Attention-Gewichte sind keine Parameter. Sie entstehen aus $W_{qkv}$ und dem Bild. Ändern sich die Karten, haben sich die Projektionen so verändert, dass [CLS] gezielter fragt. Das Modell hat gelernt, *wo* es hinschauen muss.

**Wie im Sprachmodell:** Auch dort lassen sich Attention-Muster über das Training verfolgen. Bekannt ist der Übergang zu „Induktionsköpfen“, die frühere Wiederholungen im Text finden.

---

## 10 Prüfen

### Gegenstand

Das Training ist abgeschlossen, ein Stand ist gewählt. Erst jetzt öffnet das Modell die 400 Testbilder. Diese Station misst die endgültige Leistung, zeigt, welche Klassen verwechselt werden, und zeigt, wohin [CLS] im gewählten Stand schaut.

### 10.1 Reiter „Abschlusstest“

**Warum der Test erst jetzt läuft.** Die Validierung hat aus 15 Ständen den besten gewählt. Damit ist sie „verbraucht“: Der gewählte Stand ist auf genau diesen 200 Bildern zufällig etwas besser als im Mittel. Das ist ein Auswahleffekt. Wer aus vielen verrauschten Messungen die beste nimmt, überschätzt systematisch. Nur Bilder, die an keiner Entscheidung beteiligt waren, liefern eine ehrliche Schätzung.

**Die Regel gilt auch für Menschen.** Wer nach dem Test Einstellungen ändert, bis die Testquote steigt, wählt über den Test. Dann ist auch der Test verbraucht. Die App warnt deshalb, wenn der Test vor dem Ende des Trainings gestartet wird.

**Wie genau ist die Testquote?** Eine Quote $q$ auf $n$ Bildern hat den Standardfehler

$$
\operatorname{SE} = \sqrt{\frac{q\,(1-q)}{n}} .
$$

Für $q = 0{,}76$ und $n = 400$ ist $\operatorname{SE} \approx 2{,}1$ Prozentpunkte. Für die Validierung mit $n = 200$ sind es 3,0. Im Beispiellauf lagen Test (75,8 %) und Validierung (76,0 %) dicht beieinander. Der Unterschied liegt weit innerhalb der Messgenauigkeit. Das Notebook testet mit 10.000 Bildern, dort ist der Standardfehler kleiner als 0,5 Prozentpunkte.

**Wie im Sprachmodell:** Die Trennung von Training, Validierung und Test gilt für jedes Modell. Bei Sprachmodellen heißt die Verletzung *Kontamination*: Testaufgaben gelangen in die Trainingsdaten.

### 10.2 Reiter „Konfusionsmatrix“

**Aufbau.** Zeile = wahre Klasse, Spalte = vorhergesagte Klasse. Eintrag $(a, b)$ zählt die Testbilder der Klasse $a$, die als $b$ vorhergesagt wurden. Die Diagonale sind Treffer. Jede Zeile summiert sich zu 40, der Zahl der Testbilder je Klasse.

**Was die Quote verschweigt.** 76 % Treffer können gleichmäßig verteilt sein oder aus sieben perfekten und drei schlechten Klassen bestehen. Die Matrix zeigt den Unterschied.

**Typische Verwechslungen.** Bei Fashion-MNIST häufen sich Fehler in zwei Gruppen:

- **Oberteile:** T-Shirt/Top, Pullover, Mantel, Hemd. Gleicher Umriss; der Unterschied liegt in Details wie Knopfleiste oder Kragen. „Hemd“ ist meist die schwächste Klasse.
- **Schuhe:** Sandale, Sneaker, Stiefelette. Ähnliche Grundform; der Unterschied liegt in Höhe und Löchern.

Hose, Tasche und Kleid haben eigene Umrisse und werden selten verwechselt.

**Warum Patchgröße und Datenmenge hier sichtbar werden.** Eine Knopfleiste ist 1–2 Pixel breit. Sie liegt innerhalb weniger Patches und muss in deren 16 Pixelwerten erkannt werden. Mit 200 Trainingsbildern je Klasse sieht das Modell zu wenige Beispiele für solche Feinheiten.

**Sehr sichere Fehler.** Die App zeigt unter jedem Bild die Wahrscheinlichkeit der vorhergesagten Klasse. Ein Fehler mit 95 % Sicherheit verdient einen Blick: Oft ist das Bild selbst mehrdeutig, oder sein Label ist fragwürdig.

### 10.3 Reiter „Attention-Karten“

**Was gezeigt wird.** Für das Probebild und den gewählten Stand: die [CLS]-Zeile der Attention als 7 × 7-Karte, für jeden der 4 Blöcke und jeden der 4 Köpfe, also 16 Karten.

**Wie man sie liest.** Eine helle Stelle heißt: [CLS] hat in diesem Block und Kopf viel von dieser Position übernommen. Vergleichen Sie Köpfe desselben Blocks: Sie schauen oft auf verschiedene Teile. Das ist der Sinn mehrerer Köpfe (Kapitel 5.1).

**Was die Karten nicht zeigen.** Sie zeigen, *woher* [CLS] Information holt, nicht, *warum* das Modell entscheidet. Drei Gründe:

1. Ab Block 2 ist Position $j$ nicht mehr nur „Patch $j$“. Sie hat in Block 1 selbst schon aus anderen Positionen gelesen.
2. Ein hohes Gewicht auf einen Value mit kleinem Inhalt bewirkt wenig. Die Karte zeigt $A_{0j}$, nicht $A_{0j}\,\mathbf v_j$.
3. Der Residualstrom, das FFN und `out` verändern das Gelesene noch.

Gleichmäßige Karten sind deshalb kein Fehler. Ein Kopf kann auch „überall ein wenig“ einsammeln, etwa um die Gesamthelligkeit zu erfassen.

**Wie im Sprachmodell:** Werkzeuge wie BertViz zeigen Attention-Zeilen von Sprachmodellen über dem Text. Für sie gilt dieselbe Einschränkung. In der Forschung ist das unter dem Stichwort „Attention is not Explanation“ diskutiert. Genauere Verfahren verfolgen den Fluss über alle Blöcke („Attention Rollout“) oder messen den Einfluss eines Patches direkt, indem sie ihn abdecken.

**Anders als im Sprachmodell:** Eine Attention-Zeile im Text liest man als Liste von Wörtern. Im Bild wird sie zur Karte über dem Bild. Das macht ViT-Attention besonders anschaulich und verführt besonders leicht zur Überdeutung.

---

## Anhang A Parameter zählen

Eine lineare Schicht $n_{\text{ein}} \to n_{\text{aus}}$ hat $n_{\text{ein}}\cdot n_{\text{aus}} + n_{\text{aus}}$ Parameter (Gewichte plus Bias). Eine LayerNorm über $d$ Komponenten hat $2d$ ($\gamma$ und $\beta$).

| Baustein | Rechnung | Parameter |
|---|---|---|
| `cls_token` | $128$ | 128 |
| `pos_emb` | $50 \cdot 128$ | 6.400 |
| `proj` (Patch-Embedding) | $16\cdot 128 + 128$ | 2.176 |
| **Eingang gesamt** | | **8.704** |
| `norm1` | $2\cdot 128$ | 256 |
| `qkv` | $128\cdot 384 + 384$ | 49.536 |
| `out` | $128\cdot 128 + 128$ | 16.512 |
| `norm2` | $2\cdot 128$ | 256 |
| `hoch` | $128\cdot 512 + 512$ | 66.048 |
| `runter` | $512\cdot 128 + 128$ | 65.664 |
| **ein Block** | | **198.272** |
| **vier Blöcke** | $4 \cdot 198.272$ | **793.088** |
| `norm` (final) | $2\cdot 128$ | 256 |
| `kopf` | $128\cdot 10 + 10$ | 1.290 |
| **Modell gesamt** | | **803.338** |

**Was die Tabelle zeigt.**

- 98,7 % der Parameter stecken in den Blöcken. Eingang und Kopf sind klein.
- In jedem Block entfallen zwei Drittel auf das FFN, ein Drittel auf die Attention.
- Die Zahl der Positionen (50) taucht nur in `pos_emb` auf. Alle anderen Gewichte sind über die Positionen geteilt. Deshalb kann derselbe Block mit jeder Sequenzlänge rechnen. Nur die Positionstabelle legt die Länge fest.

**Vergleich mit dem Sprachmodell.** In einem Sprachmodell gleicher Breite wäre die Embedding-Tabelle oft der größte Einzelposten. Bei 50.257 Tokens und $d = 128$ wären das 6,4 Millionen Parameter, achtmal so viel wie dieses ganze Modell. Das Patch-Embedding braucht 2.176, denn es bildet 16 Pixelwerte ab und kein Vokabular.

---

## Anhang B Vereinfachungen gegenüber dem Original-ViT

Die Architektur entspricht dem ViT von Dosovitskiy et al. (2020). Das Trainingsrezept folgt dem Sprachmodell aus dem Vorgängerkurs (GuppyLM), damit nur das Neue ins Blickfeld rückt: Patches, [CLS], keine Maske, Klassifikationskopf. Die vollständige Liste steht in `ViT_Unterschiede.md`. Die wichtigsten Punkte:

| Bereich | Hier | Üblicher ViT | Folge hier |
|---|---|---|---|
| Größe | 0,8 Mio. Parameter, 4 Blöcke, $d = 128$ | ViT-Base: 86 Mio., 12 Blöcke, $d = 768$ | in Minuten trainierbar |
| Bild und Patch | 28 × 28, Patch 4 | 224 × 224, Patch 16 | ebenfalls 7 × 7 bzw. 14 × 14 Patches |
| Vortraining | keines | auf Millionen Bildern, dann Feinabstimmung | ViTs ohne Vortraining sind datenhungrig |
| Datenaugmentation | keine | Zuschneiden, Spiegeln, Löschen | früher Überanpassung |
| Regularisierung | Dropout 0,1 | Stochastic Depth, Label Smoothing | |
| Weight Decay | 0,01 auf alle Parameter | 0,05–0,1, ohne Norm-, Bias-, Positions- und [CLS]-Parameter | |
| Patch-Embedding | Zerlegen + `nn.Linear` | `Conv2d` mit Schritt = Patchgröße | mathematisch gleich (Kapitel 3.1) |
| Attention | explizit ausgeschrieben | `F.scaled_dot_product_attention` | gleiches Ergebnis, schneller |

Die App rechnet zusätzlich mit einer Teilmenge (2.000 / 200 / 400 statt 55.000 / 5.000 / 10.000 Bildern) und standardmäßig mit Batchgröße 16 statt 128.

---

## Anhang C Notation und Glossar

### Notation

| Zeichen | Bedeutung | Wert |
|---|---|---|
| $B$ | Batchgröße | 16 (App), 128 (Notebook) |
| $N$ | Zahl der Patches | 49 |
| $T$ | Sequenzlänge | 50 |
| $d$ | `d_model` | 128 |
| $H$ | Zahl der Köpfe | 4 |
| $d_h$ | Dimension je Kopf | 32 |
| $P$ | Positions-Embedding | $50 \times 128$ |
| $A$ | Attention-Gewichte eines Kopfs | $50\times 50$, Zeilensumme 1 |
| $\boldsymbol\ell$ | Logits | 10 Zahlen |
| $p_k$ | Wahrscheinlichkeit der Klasse $k$ | |
| $y$ | wahre Klasse | 0 … 9 |
| $L$ | Verlust | |
| $\eta$ | Lernrate | $3\cdot10^{-5}$ … $3\cdot10^{-4}$ |
| $\lambda$ | Weight Decay | 0,01 |

### Glossar

**[CLS]:** lernbarer Vektor an Position 0. Sammelt per Attention Information aus allen Patches. Nur sein Ausgang wird klassifiziert.

**Attention:** Jede Position bildet einen gewichteten Mittelwert der Values aller Positionen. Die Gewichte kommen aus Query-Key-Skalarprodukten und einer Softmax.

**Batch:** Gruppe von Bildern, die gemeinsam einen Gradienten liefern.

**Checkpoint:** gespeicherter Stand der Gewichte, hier der mit dem kleinsten Validierungsverlust.

**Clipping:** Begrenzen der Gesamtlänge des Gradienten bei gleicher Richtung.

**Dropout:** Im Training werden zufällig 10 % der Werte auf null gesetzt, der Rest wird mit $1/0{,}9$ skaliert. Bei der Auswertung ist Dropout aus.

**Epoche:** ein Durchlauf durch alle Trainingsbilder.

**FFN:** Feed-Forward-Netz. Zwei lineare Schichten mit GELU dazwischen, je Position.

**Gradient:** Vektor der Ableitungen des Verlusts nach allen Parametern. Zeigt in die Richtung des stärksten Anstiegs.

**Kausale Maske:** Im Sprachmodell verhindert sie, dass eine Position nach rechts sieht. Der ViT braucht keine.

**Konfusionsmatrix:** Tabelle wahre Klasse × vorhergesagte Klasse.

**LayerNorm:** Normierung eines Vektors auf Mittelwert 0 und Streuung 1 über seine Komponenten, danach lernbare Streckung und Verschiebung.

**Logit:** ungenormter Klassenwert vor der Softmax.

**Patch:** quadratischer Bildausschnitt, hier 4 × 4 Pixel. Entspricht einem Token.

**Permutations-Äquivarianz:** Vertauschte Eingabezeilen ergeben gleich vertauschte Ausgabezeilen. Gilt für Attention, FFN und LayerNorm.

**Positions-Embedding:** gelernter Vektor je Position, zur Eingabe addiert. Macht die Reihenfolge sichtbar.

**Pre-Norm:** LayerNorm vor dem Teilnetz, nicht nach der Addition. Hält den Residualpfad frei.

**Residualstrom:** der Hauptweg durch alle Blöcke, zu dem jedes Teilnetz seinen Beitrag addiert.

**Softmax:** macht aus beliebigen Zahlen positive Anteile mit Summe 1.

**Überanpassung:** Das Modell lernt Eigenheiten der Trainingsdaten. Trainverlust fällt, Validierungsverlust nicht mehr.

**Weight Decay:** zieht jedes Gewicht in jedem Schritt ein wenig zur Null.
