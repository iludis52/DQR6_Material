# Superposition – wie ein Netz mehr Merkmale speichert, als es Dimensionen hat

*Begleitmaterial zur App „Superposition im 2D-Residualstrom“ · nach Elhage et al. (2022), „Toy Models of Superposition“*

---

## 1 · Das Problem

Ein neuronales Netz soll viele Merkmale erkennen, zum Beispiel 🐶 Hundeohr, 🛞 Autoreifen, ⛵ Segelboot, ☕ Kaffeetasse und 🚦 Ampel. Sein interner Speicher hat aber **weniger Dimensionen als Merkmale**. In der App sind es fünf Merkmale und nur **zwei** Dimensionen.

Eigentlich passen in zwei Dimensionen nur zwei Merkmale sauber getrennt hinein, nämlich auf zwei senkrechten Achsen. Trotzdem schafft es das Netz, alle fünf wiederzuerkennen. Wie geht das?

## 2 · Der Weg durch das Modell

```mermaid
flowchart LR
    X["Eingabe x<br/>5 Merkmale<br/>meist nur eines aktiv"]
    H["h = W · x<br/>2D-Engpass<br/>(Residualstrom)"]
    P["Projektion wᵢ · h<br/>für jedes Merkmal"]
    B["Bias b addieren<br/>(b ist negativ)"]
    R["ReLU<br/>kappt alles unter 0"]
    Y["Ausgabe<br/>5 Merkmale"]
    X -->|einpacken mit W| H
    H -->|auslesen mit Wᵀ| P
    P --> B
    B --> R
    R --> Y
```

1. **Einpacken:** Jedes Merkmal bekommt eine eigene **Richtung** wᵢ in der Ebene. Die aktiven Merkmale werden als Pfeile addiert. Das Ergebnis ist der Zustand **h**.
2. **Auslesen:** Für jedes Merkmal wird gefragt: „Wie weit zeigt h in meine Richtung?“ Das ist das Skalarprodukt **wᵢ · h**.
3. **Filtern:** Ein **negativer Bias b** senkt alle Werte ab, **ReLU** setzt alles Negative auf 0.

## 3 · Was man sieht: das Fünfeck und das Übersprechen

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 300" width="520" font-family="Helvetica, Arial, sans-serif" font-size="13">
  <rect width="520" height="300" fill="#ffffff"/>
  <!-- Kreis & Achsen -->
  <circle cx="150" cy="150" r="100" fill="none" stroke="#94a3b8" stroke-dasharray="5 4"/>
  <line x1="30" y1="150" x2="270" y2="150" stroke="#e2e8f0"/>
  <line x1="150" y1="30" x2="150" y2="270" stroke="#e2e8f0"/>
  <!-- Vektoren -->
  <line x1="150" y1="150" x2="150" y2="50" stroke="#2563eb" stroke-width="4" stroke-linecap="round"/>
  <line x1="150" y1="150" x2="245.1" y2="119.1" stroke="#ea580c" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>
  <line x1="150" y1="150" x2="208.8" y2="230.9" stroke="#16a34a" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>
  <line x1="150" y1="150" x2="91.2" y2="230.9" stroke="#9333ea" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>
  <line x1="150" y1="150" x2="54.9" y2="119.1" stroke="#dc2626" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>
  <circle cx="150" cy="50" r="6" fill="#2563eb"/>
  <circle cx="245.1" cy="119.1" r="5" fill="#ea580c"/>
  <circle cx="208.8" cy="230.9" r="5" fill="#16a34a"/>
  <circle cx="91.2" cy="230.9" r="5" fill="#9333ea"/>
  <circle cx="54.9" cy="119.1" r="5" fill="#dc2626"/>
  <!-- Labels -->
  <text x="150" y="30" text-anchor="middle" font-weight="700" fill="#2563eb">🐶 aktiv</text>
  <text x="268" y="112" text-anchor="start" fill="#ea580c">🛞</text>
  <text x="222" y="256" text-anchor="middle" fill="#16a34a">⛵</text>
  <text x="78" y="256" text-anchor="middle" fill="#9333ea">☕</text>
  <text x="32" y="112" text-anchor="end" fill="#dc2626">🚦</text>
  <text x="182" y="98" text-anchor="middle" fill="#64748b" font-size="12">72°</text>
  <text x="118" y="98" text-anchor="middle" fill="#64748b" font-size="12">72°</text>
  <!-- Tabelle rechts -->
  <text x="300" y="60" font-weight="700" fill="#0f172a">Nur 🐶 aktiv → wᵢ · h =</text>
  <text x="300" y="90" fill="#2563eb">🐶  cos 0°   = </text><text x="470" y="90" text-anchor="end" font-weight="700" fill="#2563eb">+1,00</text>
  <text x="300" y="115" fill="#ea580c">🛞  cos 72°  = </text><text x="470" y="115" text-anchor="end" font-weight="700" fill="#ea580c">+0,31</text>
  <text x="300" y="140" fill="#dc2626">🚦  cos 72°  = </text><text x="470" y="140" text-anchor="end" font-weight="700" fill="#dc2626">+0,31</text>
  <text x="300" y="165" fill="#16a34a">⛵  cos 144° = </text><text x="470" y="165" text-anchor="end" font-weight="700" fill="#16a34a">−0,81</text>
  <text x="300" y="190" fill="#9333ea">☕  cos 144° = </text><text x="470" y="190" text-anchor="end" font-weight="700" fill="#9333ea">−0,81</text>
  <text x="300" y="225" fill="#64748b" font-size="12">Die +0,31 bei den Nachbarn</text>
  <text x="300" y="242" fill="#64748b" font-size="12">sind das Übersprechen.</text>
</svg>

*Abb. 1: Fünf Merkmalsrichtungen im Abstand von 72°. Ist nur 🐶 aktiv, bekommen die beiden Nachbarn trotzdem einen positiven Anteil ab.*

Fünf Richtungen in zwei Dimensionen können nicht alle senkrecht aufeinander stehen. Deshalb „sieht“ jedes Merkmal ein bisschen von seinen Nachbarn. Das Fünfeck ist die Anordnung, bei der dieses **Übersprechen** am kleinsten ist: Alle Abstände sind gleich groß, nämlich 72°.

## 4 · Bias + ReLU: die Schwelle

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 270" width="560" font-family="Helvetica, Arial, sans-serif" font-size="13">
  <rect width="560" height="270" fill="#ffffff"/>
  <!-- Nulllinie -->
  <line x1="40" y1="150" x2="400" y2="150" stroke="#475569" stroke-width="1.5"/>
  <text x="34" y="154" text-anchor="end" fill="#475569">0</text>
  <!-- Schwelle -->
  <line x1="40" y1="110" x2="400" y2="110" stroke="#d97706" stroke-width="2" stroke-dasharray="6 4"/>
  <text x="408" y="106" fill="#b45309" font-weight="700">Schwelle −b = 0,40</text>
  <text x="408" y="124" fill="#b45309" font-size="12">(b = −0,40)</text>
  <!-- Balken -->
  <rect x="60" y="110" width="44" height="40" fill="#cbd5e1"/>
  <rect x="60" y="50" width="44" height="60" fill="#16a34a"/>
  <rect x="130" y="119" width="44" height="31" fill="#cbd5e1"/>
  <rect x="200" y="119" width="44" height="31" fill="#cbd5e1"/>
  <rect x="270" y="150" width="44" height="81" fill="#e2e8f0"/>
  <rect x="340" y="150" width="44" height="81" fill="#e2e8f0"/>
  <!-- Werte -->
  <text x="82" y="44" text-anchor="middle" font-weight="700" fill="#15803d">1,00 → 0,60</text>
  <text x="152" y="100" text-anchor="middle" fill="#475569">0,31 → 0</text>
  <text x="222" y="100" text-anchor="middle" fill="#475569">0,31 → 0</text>
  <text x="292" y="248" text-anchor="middle" fill="#475569">−0,81 → 0</text>
  <text x="362" y="248" text-anchor="middle" fill="#475569">−0,81 → 0</text>
  <!-- Achsenbeschriftung -->
  <text x="82" y="266" text-anchor="middle">🐶</text>
  <text x="152" y="266" text-anchor="middle">🛞</text>
  <text x="222" y="266" text-anchor="middle">🚦</text>
  <text x="292" y="266" text-anchor="middle">⛵</text>
  <text x="362" y="266" text-anchor="middle">☕</text>
  <text x="408" y="170" fill="#15803d" font-size="12">grün = kommt durch</text>
  <text x="408" y="188" fill="#64748b" font-size="12">grau = von ReLU</text>
  <text x="408" y="204" fill="#64748b" font-size="12">auf 0 gekappt</text>
</svg>

*Abb. 2: Nur was über der Schwelle liegt, kommt durch. Das Übersprechen (0,31) bleibt darunter.*

Damit die Trennung sauber ist, muss der Bias in einem **Fenster** liegen:

| Bedingung | Bedeutung | beim Fünfeck |
|---|---|---|
| 1 + b > 0 | das echte Signal kommt durch | b > −1 |
| cos 72° + b ≤ 0 | das Übersprechen wird gekappt | b ≤ −0,31 |

Mit mehr Merkmalen rücken die Richtungen näher zusammen und das Fenster wird schmaler. Beim Sechseck mit 60° Abstand ist das Übersprechen schon 0,50, der Bias muss also unter −0,50 liegen.

> **Warum lernt das Training Vektoren, die länger als 1 sind?** Das echte Signal kommt nur als ‖wᵢ‖² + b heraus. Mit ‖wᵢ‖ = 1 und b = −0,4 wären das 0,6 statt 1. Das Training macht die Vektoren deshalb etwas länger (‖w‖ ≈ 1,2), damit am Ende wieder ungefähr 1 herauskommt.

## 5 · Die Wette auf Sparsity und wo sie verloren geht

Der Trick funktioniert nur, weil Merkmale **selten gleichzeitig** vorkommen. In einem Bildausschnitt ist fast nie Hundeohr *und* Segelboot zu sehen. Das Netz wettet darauf und nimmt Fehler in den seltenen Ausnahmefällen in Kauf.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 280" width="560" font-family="Helvetica, Arial, sans-serif" font-size="13">
  <rect width="560" height="280" fill="#ffffff"/>
  <circle cx="150" cy="150" r="100" fill="none" stroke="#94a3b8" stroke-dasharray="5 4"/>
  <!-- Hexagon-Vektoren -->
  <line x1="150" y1="150" x2="150" y2="50" stroke="#2563eb" stroke-width="4" stroke-linecap="round"/>
  <line x1="150" y1="150" x2="236.6" y2="200" stroke="#16a34a" stroke-width="4" stroke-linecap="round"/>
  <line x1="150" y1="150" x2="236.6" y2="100" stroke="#ea580c" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="4 3"/>
  <!-- Parallelogramm -->
  <line x1="150" y1="50" x2="236.6" y2="100" stroke="#94a3b8" stroke-dasharray="3 3"/>
  <line x1="236.6" y1="200" x2="236.6" y2="100" stroke="#94a3b8" stroke-dasharray="3 3"/>
  <!-- Summe h -->
  <line x1="150" y1="150" x2="230" y2="103.8" stroke="#0f172a" stroke-width="3"/>
  <polygon points="236.6,100 224.5,101.2 230.5,111.6" fill="#0f172a"/>
  <circle cx="150" cy="50" r="6" fill="#2563eb"/>
  <circle cx="236.6" cy="200" r="6" fill="#16a34a"/>
  <text x="150" y="32" text-anchor="middle" font-weight="700" fill="#2563eb">🐶 aktiv</text>
  <text x="250" y="218" font-weight="700" fill="#16a34a">⛵ aktiv</text>
  <text x="244" y="82" font-weight="700" fill="#ea580c">🛞 inaktiv</text>
  <text x="196" y="140" font-weight="800" fill="#0f172a">h</text>
  <text x="335" y="60" font-weight="700" fill="#0f172a">Sechseck, b = −0,40:</text>
  <text x="335" y="90" fill="#ea580c">🛞  wᵢ·h = 0,5 + 0,5 = 1,00</text>
  <text x="335" y="110" fill="#dc2626" font-weight="700">     → 0,60  👻 Geist!</text>
  <text x="335" y="140" fill="#2563eb">🐶  wᵢ·h = 1 − 0,5 = 0,50</text>
  <text x="335" y="160" fill="#475569">     → nur 0,10</text>
  <text x="335" y="185" fill="#16a34a">⛵  ebenso → nur 0,10</text>
  <text x="335" y="225" fill="#64748b" font-size="12">Die Summe zweier Nachbarn zeigt</text>
  <text x="335" y="242" fill="#64748b" font-size="12">genau auf das Merkmal dazwischen.</text>
</svg>

*Abb. 3: Sind zwei Merkmale gleichzeitig aktiv, zeigt ihre Summe h auf das inaktive Merkmal zwischen ihnen. Dieses wird stärker erkannt als die beiden echten.*

Das Training optimiert den **durchschnittlichen** Fehler. Bei einer Sparsity von S = 0,98 ist jedes Merkmal nur in 2 % der Fälle aktiv. Zwei Merkmale gleichzeitig kommen dann in weniger als 0,5 % der Fälle vor. Für diese Ausnahmen lohnt es sich nicht, die häufigen Einzelfälle schlechter zu trennen.

**Merksatz: Das Modell ist nicht für jede Eingabe richtig, sondern für die typische.**

## 6 · Analogie: Fünf Sprecher, ein Stereomikrofon

Fünf Personen stehen im Kreis um ein Stereomikrofon. Stereo hat nur **zwei Kanäle**. Aus der Aufnahme soll später herausgehört werden, *wer* gesprochen hat.

| Im Modell | In der Analogie |
|---|---|
| 2 Dimensionen von h | linker und rechter Kanal |
| Richtung wᵢ eines Merkmals | Standort der Person im Kreis |
| Projektion wᵢ · h | „in eine Richtung hineinhören“ |
| Übersprechen | der Nachbar ist leise mit zu hören |
| Bias + ReLU | **Noise Gate**: Alles unter einer Lautstärke wird stummgeschaltet |
| Fünfeck | alle stellen sich so weit wie möglich auseinander |
| Vektorlänge > 1 | etwas näher ans Mikrofon treten |
| Sparsity | gut moderierte Runde, meist spricht nur eine Person |
| Geister-Merkmal | **Phantomschallquelle**: Sprechen zwei gleichzeitig, klingt es, als käme die Stimme aus der Mitte, also von der Person, die schweigt |

*Wo die Analogie hinkt:* Echte Schallwellen überlagern sich mit Phase und Frequenz. Im Modell werden nur Pfeile addiert.

## 7 · Was das Training zeigt: Phasen

Wie das Training die Merkmale anordnet, hängt davon ab, wie **dünn** die Daten sind und wie **wichtig** die einzelnen Merkmale sind:

```mermaid
flowchart LR
    A["dichte Daten<br/>(S klein)"] --> A2["nur die wichtigsten Merkmale<br/>bekommen eine Richtung,<br/>der Rest wird verworfen"]
    B["mittlere Sparsity<br/>(S ≈ 0,75)"] --> B2["antipodale Paare:<br/>je zwei Merkmale<br/>auf einer Achse"]
    C["sehr dünne Daten<br/>(S ≈ 0,98)"] --> C2["alle 5 Merkmale<br/>im Fünfeck"]
```

Bei **antipodalen Paaren** liegen zwei Merkmale genau gegenüber. Ihr Übersprechen ist −1 und wird von ReLU vollständig entfernt. Sie stören sich nur, wenn beide gleichzeitig aktiv sind: Dann ist h = 0 und beide gehen verloren.

## 8 · Bezug zum Original-Paper

Die App ist das „ReLU Output Model“ aus

> Elhage, N., Hume, T., Olsson, C. et al. (2022): *Toy Models of Superposition.* Transformer Circuits Thread, Anthropic. https://transformer-circuits.pub/2022/toy_model/index.html · arXiv:2209.10652

Das Modell im Paper lautet **h = Wx, x̂ = ReLU(Wᵀh + b)**. Trainiert wird auf den nach Wichtigkeit gewichteten Rekonstruktionsfehler.

Kernaussagen des Papers:

- **Polysemantizität:** Einzelne Neuronen großer Netze reagieren oft auf viele unzusammenhängende Dinge. Superposition erklärt, warum: Das Netz legt mehr Merkmale ab, als es Dimensionen hat, und toleriert dafür etwas Interferenz.
- **Sparsity ist die Voraussetzung:** Ohne dünn besetzte Merkmale gibt es keine Superposition. Ohne die Nichtlinearität (ReLU) ließe sich die Interferenz nicht herausfiltern.
- **Geometrie:** Die gelernten Anordnungen sind regelmäßige Polytope, zum Beispiel Paare und Fünfecke. Zwischen ihnen gibt es scharfe Phasenübergänge, abhängig von Sparsity und Wichtigkeit.

**Warum das wichtig ist:** Wenn große Sprachmodelle ihre Merkmale ebenfalls in Superposition speichern, reicht es nicht, einzelne Neuronen anzusehen, um zu verstehen, was im Modell passiert. Darauf baut die spätere Forschung auf, die Merkmale mit *Sparse Autoencoders* wieder entwirrt.

**Vereinfachungen in der App:** ein gemeinsamer Bias b statt eines Bias bᵢ pro Merkmal; der „Residualstrom“ ist eine Analogie, im Paper ist h ein Engpass in einem Autoencoder; im Standardmodus haben die Merkmale den Wert 1 statt eines Zufallswerts aus [0, 1].

## 9 · Aufträge zum Ausprobieren

1. **Bias-Fenster finden:** Aktiviere nur 🐶. Bei welchem Bias tauchen Geister auf, und ab wann geht das Signal verloren? Vergleiche Fünfeck und Sechseck.
2. **Phantomquelle:** Drücke 👻. Erkläre mit Abb. 3, warum 🛞 stärker erkannt wird als die beiden aktiven Merkmale.
3. **Phasen:** Starte beide Training-Presets. Beschreibe die Anordnungen. Warum verwirft das Netz bei mittlerer Sparsity ein Merkmal?
4. **Transfer:** Was bedeutet Superposition dafür, ob man einem einzelnen Neuron in einem Sprachmodell eine Bedeutung zuschreiben kann?
